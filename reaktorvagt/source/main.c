#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <malloc.h>
#include <math.h>
#include <errno.h>
#include <gccore.h>
#include <ogc/cache.h>
#include <ogc/gx.h>
#include <ogc/gu.h>
#include <ogc/ipc.h>
#include <ogc/lwp_watchdog.h>
#include <asndlib.h>
#include <wiiuse/wpad.h>

#include "camera.h"
#include "content.h"
#include "data.h"
#include "fst.h"
#include "game.h"

#define GX_FIFO_SIZE (256u * 1024u)
#define DIO_CHUNK_SIZE (32u * 1024u)
#define DIO_BOUNCE_SIZE (DIO_CHUNK_SIZE + 64u)
#define DI_LOW_READ 0x71
#define BOOT_HEADER_SIZE 0x430u
#define DI_IO_TIMEOUT_MS 5000u
#define MAX_DISC_FILE_SIZE (16u * 1024u * 1024u)
#define PROTOTYPE_VOICE_COUNT 4u
#define CONTROLLER_CHANNELS 4u

typedef enum {
    PHASE_ASSIGN,
    PHASE_LOAD,
    PHASE_PLAY,
    PHASE_ERROR
} GamePhase;

static void *xfb;
static GXRModeObj *rmode;
static void *gp_fifo;
static void *dio_bounce;
static void *fst_data;
static int disc_fd = -1;
static int disc_ready;
static volatile int disc_io_done;
static volatile s32 disc_io_result;
static int disc_io_pending;
static int disc_timed_out;
static u32 disc_wait_ms;
static const char *disc_step;
static char disc_status[96];
static u32 disc_command[8] __attribute__((aligned(32)));
static const char disc_path[] __attribute__((aligned(32))) = "/dev/di";
static u8 boot_header[BOOT_HEADER_SIZE] __attribute__((aligned(32)));
static int fst_ready;
static FstView fst_view;
static u8 *sound_buffer;
static u32 sound_buffer_size;
static int asnd_ready;
static int scene_loaded;
static ReaktorvagtContent content;
static ReaktorvagtGame game;
static StopGraphics graphics;
static StopAudio sound;
static StopLevel camera_level;
static StopCamera camera;
static int controller_channel = -1;
static int gx_ready;
static int running = 1;
static GamePhase phase;
static char error_message[192];
static u64 previous_frame;
static u32 last_work_us;
static u32 max_work_us;
static u32 frame_count;
static u32 load_ms;
static u32 release_ms;
static u32 reload_count;

static u32 elapsed_us(u64 start, u64 end)
{
    u64 value = ticks_to_microsecs(end - start);

    return value > 0xffffffffu ? 0xffffffffu : (u32)value;
}

static void hud_row(unsigned row, const char *text)
{
    printf("\x1b[%u;1H\x1b[K%s", row, text);
}

static void hud_format(unsigned row, const char *format, ...)
{
    char text[256];
    va_list arguments;

    va_start(arguments, format);
    vsnprintf(text, sizeof(text), format, arguments);
    va_end(arguments);
    hud_row(row, text);
}

static void set_error(const char *format, ...)
{
    va_list arguments;

    va_start(arguments, format);
    vsnprintf(error_message, sizeof(error_message), format, arguments);
    va_end(arguments);
    phase = PHASE_ERROR;
}

static u32 read_be32(const u8 *data)
{
    return ((u32)data[0] << 24) |
        ((u32)data[1] << 16) |
        ((u32)data[2] << 8) |
        (u32)data[3];
}

static void draw_hud(void);
static void present_empty(void);

static s32 disc_io_callback(s32 result, void *usrdata)
{
    (void)usrdata;
    disc_io_result = result;
    disc_io_done = 1;
    return 0;
}

static void begin_disc_io(const char *step)
{
    disc_step = step;
    disc_wait_ms = 0;
    disc_io_done = 0;
    disc_timed_out = 0;
    disc_io_pending = 1;
}

static s32 wait_disc_io(void)
{
    u64 started = gettime();

    while (!disc_io_done) {
        disc_wait_ms = diff_msec(started, gettime());
        if (!disc_timed_out && disc_wait_ms >= DI_IO_TIMEOUT_MS) {
            disc_timed_out = 1;
            set_error("DI TIMEOUT VED %s: %u MS", disc_step, disc_wait_ms);
        }
        WPAD_ScanPads();
        present_empty();
    }
    return disc_io_result;
}

static void end_disc_io(void)
{
    disc_io_pending = 0;
}

static int disc_read(u32 offset_shifted, u8 *destination, u32 size);

static int ensure_disc(void)
{
    u32 fst_offset;
    u32 fst_size_shifted;
    u32 fst_max_shifted;
    u64 fst_size_wide;
    u64 fst_max_wide;
    u32 fst_size;
    int result;

    if (disc_ready && fst_ready) {
        return 1;
    }
    if (!disc_ready) {
        if (disc_fd < 0) {
            begin_disc_io("DI OPEN");
            result = IOS_OpenAsync(disc_path, 2, disc_io_callback, NULL);
            if (result == 0) {
                result = wait_disc_io();
            }
            end_disc_io();
            disc_fd = result;
            if (disc_timed_out) {
                return 0;
            }
            if (disc_fd < 0) {
                set_error("DI_OPEN FEJLEDE: %d AHB: %08X", disc_fd, *(volatile u32 *)0xcd800064);
                return 0;
            }
        }
        if (dio_bounce == NULL) {
            dio_bounce = memalign(32, DIO_BOUNCE_SIZE);
            if (dio_bounce == NULL) {
                set_error("ALLOKERING AF DI-BUFFER FEJLEDE");
                return 0;
            }
        }
        disc_ready = 1;
    }
    if (!fst_ready) {
        result = disc_read(0, boot_header, BOOT_HEADER_SIZE);
        if (result != 0) {
            if (phase != PHASE_ERROR) set_error("BOOT READ FEJLEDE: %d", result);
            return 0;
        }
        if (memcmp(boot_header, "GRFP03", 6) != 0) {
            set_error("BOOT ID FEJL: %.6s", boot_header);
            return 0;
        }
        fst_offset = read_be32(boot_header + 0x424);
        fst_size_shifted = read_be32(boot_header + 0x428);
        fst_max_shifted = read_be32(boot_header + 0x42c);
        fst_size_wide = (u64)fst_size_shifted << 2;
        fst_max_wide = (u64)fst_max_shifted << 2;
        if (fst_offset == 0u || fst_size_wide < 13u ||
            fst_size_wide > MAX_DISC_FILE_SIZE || fst_size_wide > fst_max_wide) {
            set_error("FST META FEJL: %08X %08X %08X",
                fst_offset, fst_size_shifted, fst_max_shifted);
            return 0;
        }
        fst_size = (u32)fst_size_wide;
        snprintf(disc_status, sizeof(disc_status), "BOOT OK FST %08X %u", fst_offset, fst_size);
        if (fst_data == NULL) {
            fst_data = memalign(32, fst_size);
            if (fst_data == NULL) {
                set_error("ALLOKERING AF FST FEJLEDE: %u", fst_size);
                return 0;
            }
        }
        result = disc_read(fst_offset, fst_data, fst_size);
        if (result != 0) {
            if (phase != PHASE_ERROR) set_error("FST READ FEJLEDE: %d", result);
            return 0;
        }
        if (!fst_view_init(&fst_view, fst_data, fst_size)) {
            set_error("FST PARSING FEJLEDE: %08X %u L%u R%u/%u", fst_offset, fst_size,
                fst_error_line(), ((u8 *)fst_data)[0], read_be32((u8 *)fst_data + 8));
            return 0;
        }
        snprintf(disc_status, sizeof(disc_status), "FST OK");
        fst_ready = 1;
    }
    return 1;
}

static int disc_read(u32 offset_shifted, u8 *destination, u32 size)
{
    u32 done = 0;

    while (done < size) {
        u32 chunk = size - done;
        u64 actual;
        u64 aligned;
        u32 prefix;
        u32 request;
        int result;
        char step[64];

        if (chunk > DIO_CHUNK_SIZE) chunk = DIO_CHUNK_SIZE;
        actual = ((u64)offset_shifted << 2) + done;
        aligned = actual & ~(u64)31u;
        prefix = (u32)(actual - aligned);
        request = (prefix + chunk + 31u) & ~31u;
        if (request > DIO_BOUNCE_SIZE || (aligned >> 2) > 0xffffffffu) {
            return -1;
        }
        disc_command[0] = DI_LOW_READ << 24;
        disc_command[1] = request;
        disc_command[2] = (u32)(aligned >> 2);
        snprintf(step, sizeof(step), "DI READ %08X %u", (u32)(aligned >> 2), request);
        begin_disc_io(step);
        DCInvalidateRange(dio_bounce, request);
        result = IOS_IoctlAsync(disc_fd, DI_LOW_READ, disc_command, 0x20,
            dio_bounce, request, disc_io_callback, NULL);
        if (result == 0) {
            result = wait_disc_io();
        }
        end_disc_io();
        if (disc_timed_out) {
            return -ETIMEDOUT;
        }
        DCInvalidateRange(dio_bounce, request);
        if (result == 2) {
            result = EIO;
        }
        if (result != 1) {
            return -result;
        }
        memcpy(destination + done, (u8 *)dio_bounce + prefix, chunk);
        done += chunk;
    }
    return 0;
}

static int read_disc_file(const char *path, u8 **data, u32 *size)
{
    u32 offset_shifted;
    u32 file_size;
    u8 *buffer;
    int result;

    if (!ensure_disc()) {
        return 0;
    }
    if (!fst_find(&fst_view, path, &offset_shifted, &file_size)) {
        set_error("FIL MANGLER: %s", path);
        return 0;
    }
    if (file_size == 0u || file_size > MAX_DISC_FILE_SIZE) {
        set_error("UGYLDIG FILSTORRELSE: %s %u", path, file_size);
        return 0;
    }
    buffer = (u8 *)memalign(32, file_size);
    if (buffer == NULL) {
        set_error("ALLOKERING FEJLEDE: %s %u", path, file_size);
        return 0;
    }
    snprintf(disc_status, sizeof(disc_status), "FIL READ %s", path);
    result = disc_read(offset_shifted, buffer, file_size);
    if (result != 0) {
        free(buffer);
        if (phase != PHASE_ERROR) set_error("DI_READ FEJLEDE: %s %d", path, result);
        return 0;
    }
    snprintf(disc_status, sizeof(disc_status), "FIL OK %s", path);
    *data = buffer;
    *size = file_size;
    return 1;
}

static void stop_sound(void)
{
    u32 index;

    if (!asnd_ready) {
        return;
    }
    for (index = 0; index < PROTOTYPE_VOICE_COUNT; index++) {
        ASND_StopVoice((s32)index);
    }
    ASND_Pause(1);
}

static void unload_scene(void)
{
    stop_sound();
    if (sound_buffer != NULL) {
        free(sound_buffer);
        sound_buffer = NULL;
    }
    sound_buffer_size = 0;
    memset(&sound, 0, sizeof(sound));
    scene_loaded = 0;
}

static int start_sound(void)
{
    u32 index;

    if (sound.voice_count < PROTOTYPE_VOICE_COUNT) {
        set_error("FOR FAA LYDSTEMMER");
        return 0;
    }
    if (!asnd_ready) {
        ASND_Init();
        asnd_ready = 1;
    }
    DCFlushRange((void *)sound.samples, sound.samples_size);
    for (index = 0; index < PROTOTYPE_VOICE_COUNT; index++) {
        void *voice_data = (u8 *)sound.samples + index * sound.voice_stride;
        s32 status = ASND_SetInfiniteVoice((s32)index, VOICE_MONO_16BIT_BE,
            (s32)sound.sample_rate, 0, voice_data, (s32)sound.voice_stride, 12, 12);

        if (status == SND_INVALID) {
            stop_sound();
            set_error("ASND STEMME %u FEJLEDE", index);
            return 0;
        }
    }
    ASND_Pause(0);
    return 1;
}

static void build_camera_level(void)
{
    u32 index;

    memset(&camera_level, 0, sizeof(camera_level));
    camera_level.obstacle_count = content.level.obstacle_count;
    camera_level.min_x = content.level.min_x;
    camera_level.max_x = content.level.max_x;
    camera_level.min_z = content.level.min_z;
    camera_level.max_z = content.level.max_z;
    camera_level.camera_offset_x = content.level.camera_offset_x;
    camera_level.camera_offset_y = content.level.camera_offset_y;
    camera_level.camera_offset_z = content.level.camera_offset_z;
    camera_level.camera_fit_radius = content.level.camera_fit_radius;
    for (index = 0; index < content.level.obstacle_count; index++) {
        const MotorObstacle *source = &content.level.obstacles[index];
        StopObstacle *destination = &camera_level.obstacles[index];

        destination->min_x = source->min_x;
        destination->min_y = source->min_y;
        destination->min_z = source->min_z;
        destination->max_x = source->max_x;
        destination->max_y = source->max_y;
        destination->max_z = source->max_z;
        destination->kind = source->kind;
    }
}

static int load_scene(void)
{
    u8 *data = NULL;
    u32 size = 0;

    if (scene_loaded) {
        return 1;
    }
    if (!read_disc_file("reaktorvagt/level.bin", &data, &size)) {
        return 0;
    }
    if (!reaktorvagt_content_parse(&content, data, size)) {
        free(data);
        set_error("UGYLDIG REAKTORVAGT LEVEL.BIN");
        return 0;
    }
    free(data);
    data = NULL;
    if (!read_disc_file("reaktorvagt/graphics.bin", &data, &size)) {
        return 0;
    }
    if (!stop_graphics_parse(&graphics, data, size)) {
        free(data);
        set_error("UGYLDIG REAKTORVAGT GRAPHICS.BIN");
        return 0;
    }
    free(data);
    data = NULL;
    if (!read_disc_file("reaktorvagt/audio.bin", &sound_buffer, &sound_buffer_size)) {
        return 0;
    }
    if (!stop_audio_parse(&sound, sound_buffer, sound_buffer_size)) {
        unload_scene();
        set_error("UGYLDIG REAKTORVAGT AUDIO.BIN");
        return 0;
    }
    reaktorvagt_game_init(&game, &content);
    build_camera_level();
    scene_loaded = 1;
    if (!start_sound()) {
        unload_scene();
        return 0;
    }
    return 1;
}

static int initialize_gx(void)
{
    Mtx44 projection;
    GXColor background = {12, 16, 24, 255};
    float yscale;
    float aspect;

    gp_fifo = memalign(32, GX_FIFO_SIZE);
    if (gp_fifo == NULL) {
        return 0;
    }
    memset(gp_fifo, 0, GX_FIFO_SIZE);
    GX_Init(gp_fifo, GX_FIFO_SIZE);
    GX_SetPixelFmt(rmode->aa ? GX_PF_RGB565_Z16 : GX_PF_RGB8_Z24, GX_ZC_LINEAR);
    GX_SetFieldMode(rmode->field_rendering,
        rmode->viHeight == 2u * rmode->xfbHeight ? GX_TRUE : GX_FALSE);
    GX_SetViewport(0.0f, 0.0f, rmode->fbWidth, rmode->efbHeight, 0.0f, 1.0f);
    GX_SetScissor(0, 0, rmode->fbWidth, rmode->efbHeight);
    GX_SetDispCopySrc(0, 0, rmode->fbWidth, rmode->efbHeight);
    GX_SetDispCopyDst(rmode->fbWidth, rmode->xfbHeight);
    yscale = GX_GetYScaleFactor(rmode->efbHeight, rmode->xfbHeight);
    GX_SetDispCopyYScale(yscale);
    GX_SetCopyFilter(rmode->aa, rmode->sample_pattern, GX_TRUE, rmode->vfilter);
    GX_SetCopyClamp(GX_CLAMP_TOP | GX_CLAMP_BOTTOM);
    GX_SetDispCopyGamma(GX_GM_1_0);
    GX_SetCopyClear(background, GX_MAX_Z24);
    GX_SetZMode(GX_TRUE, GX_LEQUAL, GX_TRUE);
    GX_SetZCompLoc(GX_TRUE);
    GX_SetCullMode(GX_CULL_NONE);
    GX_SetColorUpdate(GX_TRUE);
    GX_SetAlphaUpdate(GX_TRUE);
    GX_SetBlendMode(GX_BM_NONE, GX_BL_ONE, GX_BL_ZERO, GX_LO_CLEAR);
    GX_ClearVtxDesc();
    GX_SetVtxDesc(GX_VA_POS, GX_DIRECT);
    GX_SetVtxDesc(GX_VA_CLR0, GX_DIRECT);
    GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_POS, GX_POS_XYZ, GX_F32, 0);
    GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_CLR0, GX_CLR_RGB, GX_RGB8, 0);
    GX_SetNumChans(1);
    GX_SetChanCtrl(GX_COLOR0A0, GX_DISABLE, GX_SRC_REG, GX_SRC_VTX,
        GX_LIGHTNULL, GX_DF_NONE, GX_AF_NONE);
    GX_SetNumTevStages(1);
    GX_SetTevOrder(GX_TEVSTAGE0, GX_TEXCOORDNULL, GX_TEXMAPNULL, GX_COLOR0A0);
    GX_SetTevOp(GX_TEVSTAGE0, GX_PASSCLR);
    aspect = (float)rmode->fbWidth / (float)rmode->efbHeight;
    stop_camera_init(&camera, aspect);
    guPerspective(projection, 60.0f, aspect, 0.1f, 100.0f);
    GX_LoadProjectionMtx(projection, GX_PERSPECTIVE);
    GX_CopyDisp(xfb, GX_TRUE);
    GX_DrawDone();
    GX_Flush();
    return 1;
}

static void emit_vertex(float x, float y, float z, const StopStyle *style)
{
    GX_Position3f32(x, y, z);
    GX_Color3u8(style->r, style->g, style->b);
}

static void emit_cube_bounds(float x0, float y0, float z0,
    float x1, float y1, float z1, const StopStyle *style)
{
    emit_vertex(x0, y0, z1, style); emit_vertex(x1, y0, z1, style);
    emit_vertex(x1, y1, z1, style); emit_vertex(x0, y1, z1, style);
    emit_vertex(x1, y0, z0, style); emit_vertex(x0, y0, z0, style);
    emit_vertex(x0, y1, z0, style); emit_vertex(x1, y1, z0, style);
    emit_vertex(x0, y1, z1, style); emit_vertex(x1, y1, z1, style);
    emit_vertex(x1, y1, z0, style); emit_vertex(x0, y1, z0, style);
    emit_vertex(x0, y0, z0, style); emit_vertex(x1, y0, z0, style);
    emit_vertex(x1, y0, z1, style); emit_vertex(x0, y0, z1, style);
    emit_vertex(x1, y0, z1, style); emit_vertex(x1, y0, z0, style);
    emit_vertex(x1, y1, z0, style); emit_vertex(x1, y1, z1, style);
    emit_vertex(x0, y0, z0, style); emit_vertex(x0, y0, z1, style);
    emit_vertex(x0, y1, z1, style); emit_vertex(x0, y1, z0, style);
}

static void emit_cube(float x, float y, float z, float size, const StopStyle *style)
{
    emit_cube_bounds(x - size, y - size, z - size, x + size, y + size, z + size, style);
}

static void render_geometry(const ReaktorvagtView *view)
{
    u32 vertices = 4u + content.level.obstacle_count * 24u + 3u * 24u;
    u32 index;
    float bob = sinf((float)game.clock.tick * 0.20f) * 0.08f;

    if (view->attack_strength > 0.0f) {
        vertices += 24u;
    }
    GX_Begin(GX_QUADS, GX_VTXFMT0, (u16)vertices);
    emit_vertex(content.level.min_x, 0.0f, content.level.max_z, &graphics.floor);
    emit_vertex(content.level.max_x, 0.0f, content.level.max_z, &graphics.floor);
    emit_vertex(content.level.max_x, 0.0f, content.level.min_z, &graphics.floor);
    emit_vertex(content.level.min_x, 0.0f, content.level.min_z, &graphics.floor);
    for (index = 0; index < content.level.obstacle_count; index++) {
        const MotorObstacle *obstacle = &content.level.obstacles[index];

        emit_cube_bounds(obstacle->min_x, obstacle->min_y, obstacle->min_z,
            obstacle->max_x, obstacle->max_y, obstacle->max_z, &graphics.wall);
    }
    emit_cube(view->player_position.x, view->player_position.y + 0.75f + bob,
        view->player_position.z, graphics.players[0].size, &graphics.players[0]);
    emit_cube(view->enemy_position.x, view->enemy_position.y + 0.75f - bob,
        view->enemy_position.z, graphics.enemy.size, &graphics.enemy);
    emit_cube(content.checkpoint_spawn.x,
        motor_ground_height(&content.level, content.checkpoint_spawn.x, content.checkpoint_spawn.z) + 0.25f,
        content.checkpoint_spawn.z, graphics.particle.size,
        view->checkpoint_active ? &graphics.players[1] : &graphics.particle);
    if (view->attack_strength > 0.0f) {
        float x = view->player_position.x + sinf(view->player_facing) * 1.1f;
        float z = view->player_position.z + cosf(view->player_facing) * 1.1f;

        emit_cube(x, view->player_position.y + 0.8f, z,
            graphics.projectile.size * (1.0f + view->attack_strength), &graphics.projectile);
    }
    GX_End();
}

static void update_camera_and_render(void)
{
    ReaktorvagtView view;
    StopCameraVector positions[STOPPORT_PLAYER_COUNT];

    memset(positions, 0, sizeof(positions));
    reaktorvagt_game_view(&game, &view);
    positions[0].x = view.player_position.x;
    positions[0].y = view.player_position.y + 0.8f;
    positions[0].z = view.player_position.z;
    stop_camera_update(&camera, &camera_level, positions, 1u);
    GX_LoadPosMtxImm(camera.view, GX_PNMTX0);
    GX_SetCurrentMtx(GX_PNMTX0);
    render_geometry(&view);
}

static const char *enemy_mode_text(u32 mode)
{
    if (mode == REAKTORVAGT_ENEMY_CHASE) return "FORFOELGER";
    if (mode == REAKTORVAGT_ENEMY_ATTACK) return "ANGREB";
    return "PATRULJE";
}

static void draw_hud(void)
{
    hud_row(1, "REAKTORVAGT GRFP03 - ENKELTSPILLER");
    hud_row(3, "");
    hud_row(5, "");
    hud_row(7, "");
    hud_row(9, "");
    hud_row(11, "");
    hud_row(13, "");
    hud_row(15, "");
    hud_row(17, "");
    hud_row(19, "");
    if (phase == PHASE_ASSIGN) {
        hud_row(3, "TRYK A PA EN CONTROLLER");
        hud_row(5, "VENTER PA SYNLIG CONTROLLERTILDELING");
        hud_row(19, "HOME: AFSLUT");
    } else if (phase == PHASE_LOAD) {
        hud_row(3, "INDLAESER BANE, GRAFIK OG LYD");
        hud_row(5, disc_status);
        hud_format(7, "GENINDLAESNINGER: %u", reload_count);
        if (disc_io_pending) {
            hud_format(9, "%s: %u MS", disc_step, disc_wait_ms);
        }
    } else if (phase == PHASE_ERROR) {
        hud_row(3, "FEJL - PROGRAMMET ER IKKE FROSSET");
        hud_row(5, error_message);
        hud_row(7, disc_status);
        hud_row(19, disc_io_pending ? "IOS KALD AKTIV" : "HOME: AFSLUT");
    } else if (scene_loaded) {
        ReaktorvagtView view;

        reaktorvagt_game_view(&game, &view);
        hud_format(3, "HELBRED %u  FJENDE %u  TICK %u",
            view.player_health, view.enemy_health, (unsigned)game.clock.tick);
        hud_format(5, "FJENDE: %s  KONTROLPUNKT: %s",
            enemy_mode_text(view.enemy_mode), view.checkpoint_active ? "AKTIV" : "IKKE AKTIV");
        hud_format(7, "ARBEJDE %u US  MAX %u US  BILLEDER %u",
            last_work_us, max_work_us, frame_count);
        hud_format(9, "KOLD/LOAD %u MS  RELEASE %u MS  GENINDLAES %u",
            load_ms, release_ms, reload_count);
        hud_row(11, "RETNING: BEVAEG  A: ANGREB");
        hud_row(13, "PLUS: GENSTART  MINUS: GENINDLAES  HOME: AFSLUT");
        if (view.phase == REAKTORVAGT_PHASE_WON) {
            hud_row(15, "REAKTOREN ER SIKRET - PLUS: GENSTART");
        } else if (view.phase == REAKTORVAGT_PHASE_LOST) {
            hud_row(15, "SPILLEREN ER NEDTAGET - PLUS: GENSTART");
        }
    }
}

static void present_empty(void)
{
    if (gx_ready) {
        GX_DrawDone();
        GX_CopyDisp(xfb, GX_TRUE);
        GX_DrawDone();
        GX_Flush();
    }
    draw_hud();
    VIDEO_WaitVSync();
}

static void run_frame(void)
{
    u64 start = gettime();
    u64 work_end;

    if (scene_loaded) {
        update_camera_and_render();
    }
    GX_DrawDone();
    GX_CopyDisp(xfb, GX_TRUE);
    GX_DrawDone();
    GX_Flush();
    work_end = gettime();
    last_work_us = elapsed_us(start, work_end);
    if (last_work_us > max_work_us) {
        max_work_us = last_work_us;
    }
    frame_count++;
    draw_hud();
    VIDEO_WaitVSync();
}

static int any_button_down(u32 button)
{
    u32 channel;

    for (channel = 0; channel < CONTROLLER_CHANNELS; channel++) {
        if (WPAD_ButtonsDown((int)channel) & button) {
            return 1;
        }
    }
    return 0;
}

static int select_controller(void)
{
    u32 channel;

    for (channel = 0; channel < CONTROLLER_CHANNELS; channel++) {
        u32 type = 0;

        if (WPAD_Probe((int)channel, &type) == WPAD_ERR_NONE) {
            controller_channel = (int)channel;
            return 1;
        }
    }
    return 0;
}

static u32 map_buttons(u32 buttons)
{
    u32 mapped = 0;

    if (buttons & WPAD_BUTTON_LEFT) mapped |= MOTOR_INPUT_LEFT;
    if (buttons & WPAD_BUTTON_RIGHT) mapped |= MOTOR_INPUT_RIGHT;
    if (buttons & WPAD_BUTTON_UP) mapped |= MOTOR_INPUT_UP;
    if (buttons & WPAD_BUTTON_DOWN) mapped |= MOTOR_INPUT_DOWN;
    if (buttons & WPAD_BUTTON_A) mapped |= MOTOR_INPUT_ATTACK;
    if (buttons & WPAD_BUTTON_PLUS) mapped |= MOTOR_INPUT_RESTART;
    return mapped;
}

int main(void)
{
    u32 index;
    s32 wpad_status;

    wpad_status = WPAD_Init();
    VIDEO_Init();
    rmode = &TVPal576IntDfScale;
    xfb = MEM_K0_TO_K1(SYS_AllocateFramebuffer(rmode));
    console_init(xfb, 0, 0, rmode->fbWidth, rmode->xfbHeight, rmode->fbWidth * VI_DISPLAY_PIX_SZ);
    VIDEO_Configure(rmode);
    VIDEO_SetNextFramebuffer(xfb);
    VIDEO_SetBlack(FALSE);
    VIDEO_Flush();
    VIDEO_WaitVSync();
    if (rmode->viTVMode & VI_NON_INTERLACE) {
        VIDEO_WaitVSync();
    }
    if (wpad_status != 0) {
        hud_row(1, "WPAD-INITIALISERING FEJLEDE");
        hud_format(3, "FEJLKODE: %d", wpad_status);
        for (index = 0; index < 300u; index++) VIDEO_WaitVSync();
        return 1;
    }
    for (index = 0; index < CONTROLLER_CHANNELS; index++) {
        WPAD_SetDataFormat((s32)index, WPAD_FMT_BTNS);
    }
    phase = PHASE_ASSIGN;
    if (!initialize_gx()) {
        set_error("GX-INITIALISERING FEJLEDE");
    } else {
        gx_ready = 1;
    }
    previous_frame = gettime();
    while (running && SYS_MainLoop()) {
        WPAD_ScanPads();
        if (!disc_io_pending && any_button_down(WPAD_BUTTON_HOME)) {
            running = 0;
            continue;
        }
        switch (phase) {
            case PHASE_ASSIGN:
                if (select_controller()) {
                    phase = PHASE_LOAD;
                    present_empty();
                } else {
                    present_empty();
                }
                break;
            case PHASE_LOAD: {
                u64 started = gettime();

                if (load_scene()) {
                    run_frame();
                    load_ms = diff_msec(started, gettime());
                    previous_frame = gettime();
                    phase = PHASE_PLAY;
                } else if (phase != PHASE_ERROR) {
                    set_error("INDLAESNING FEJLEDE");
                    present_empty();
                }
                break;
            }
            case PHASE_PLAY: {
                u32 down = WPAD_ButtonsDown(controller_channel);
                u64 now;
                u32 elapsed;
                u32 held;
                u32 pressed;

                if ((down & WPAD_BUTTON_MINUS) && !disc_io_pending) {
                    u64 started = gettime();

                    unload_scene();
                    release_ms = diff_msec(started, gettime());
                    reload_count++;
                    phase = PHASE_LOAD;
                    present_empty();
                    break;
                }
                now = gettime();
                elapsed = diff_msec(previous_frame, now);
                previous_frame = now;
                held = map_buttons(WPAD_ButtonsHeld(controller_channel));
                pressed = map_buttons(down);
                reaktorvagt_game_advance(&game, held, pressed, elapsed);
                (void)reaktorvagt_game_take_events(&game);
                run_frame();
                break;
            }
            case PHASE_ERROR:
                present_empty();
                break;
        }
    }
    unload_scene();
    if (asnd_ready) {
        ASND_End();
    }
    if (disc_fd >= 0) {
        s32 result;

        begin_disc_io("DI CLOSE");
        result = IOS_CloseAsync(disc_fd, disc_io_callback, NULL);
        if (result == 0) {
            result = wait_disc_io();
        }
        end_disc_io();
        disc_fd = -1;
    }
    WPAD_Shutdown();
    VIDEO_SetBlack(TRUE);
    VIDEO_Flush();
    free(fst_data);
    free(dio_bounce);
    free(gp_fifo);
    return phase == PHASE_ERROR ? 1 : 0;
}
