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

#include "data.h"
#include "fst.h"

extern void *SYS_AllocArena2MemLo(u32 size, u32 align);

#define GX_FIFO_SIZE (256u * 1024u)
#define DIO_CHUNK_SIZE (32u * 1024u)
#define DIO_BOUNCE_SIZE (DIO_CHUNK_SIZE + 64u)
#define DI_LOW_READ 0x71
#define BOOT_HEADER_SIZE 0x430u
#define DI_IO_TIMEOUT_MS 5000u
#define S1_FRAME_COUNT 6000u
#define INPUT_CAPACITY (S1_FRAME_COUNT * 3u)
#define LOAD_CYCLE_COUNT 10u
#define CONTROLLER_TEST_COUNT 9u
#define SUMMARY_PAGE_COUNT 7u
#define MAX_DISC_FILE_SIZE (16u * 1024u * 1024u)
#define ONE_MIB (1024u * 1024u)
#define DIRECTION_BUTTONS (WPAD_BUTTON_LEFT | WPAD_BUTTON_RIGHT | WPAD_BUTTON_UP | WPAD_BUTTON_DOWN)

typedef enum {
    PHASE_ASSIGN,
    PHASE_COLD,
    PHASE_READY,
    PHASE_CYCLES,
    PHASE_MISSING,
    PHASE_S1,
    PHASE_CONTROLLERS,
    PHASE_SUMMARY,
    PHASE_ERROR
} TestPhase;

typedef enum {
    CONTROLLER_PROMPT_DISCONNECT,
    CONTROLLER_WAIT_DISCONNECT,
    CONTROLLER_PROMPT_RECONNECT,
    CONTROLLER_WAIT_RECONNECT
} ControllerStep;

typedef struct {
    float x;
    float y;
    float z;
    float base_y;
    float origin_x;
    float origin_z;
    float phase;
    float manual_x;
    float manual_z;
    u64 input_start;
    int input_pending;
    u32 occluded_streak;
    u32 max_occluded_streak;
} PlayerState;

typedef struct {
    float x;
    float y;
    float z;
    float base_y;
    float origin_x;
    float origin_z;
    float phase;
} EnemyState;

typedef struct {
    float x;
    float y;
    float z;
    float vx;
    float vy;
    float vz;
} ProjectileState;

typedef struct {
    float x;
    float y;
    float z;
    float vx;
    float vy;
    float vz;
    u32 life;
} ParticleState;

typedef struct {
    u32 mem1_arena;
    u32 mem2_arena;
    u32 mem1_free;
    u32 mem2_free;
    u32 heap_used;
    u32 heap_free;
} MemorySnapshot;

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
static char load_status[96];
static u32 disc_command[8] __attribute__((aligned(32)));
static const char disc_path[] __attribute__((aligned(32))) = "/dev/di";
static u8 boot_header[BOOT_HEADER_SIZE] __attribute__((aligned(32)));
static int fst_ready;
static FstView fst_view;
static u8 *sound_buffer;
static u32 sound_buffer_size;
static int asnd_ready;
static int scene_loaded;
static StopLevel level;
static StopGraphics graphics;
static StopAudio sound;
static PlayerState players[STOPPORT_PLAYER_COUNT];
static EnemyState enemies[STOPPORT_ENEMY_COUNT];
static ProjectileState projectiles[STOPPORT_PROJECTILE_COUNT];
static ParticleState particles[STOPPORT_PARTICLE_COUNT];
static u32 random_state;
static u32 simulation_frame;
static u32 controller_mask;
static Mtx camera_view;
static guVector camera_position;
static guVector camera_target;
static guVector camera_up = {0.0f, 1.0f, 0.0f};
static float camera_aspect;
static float camera_tan_half_fov = 0.577350269f;
static u32 *work_samples;
static u32 *interval_samples;
static u32 *input_samples;
static u32 work_count;
static u32 interval_count;
static u32 input_count;
static u32 input_counts[STOPPORT_PLAYER_COUNT];
static u64 previous_frame_start;
static int have_previous_frame;
static u64 last_present_time;
static u32 last_work_us;
static u32 last_interval_us;
static u32 work_p95;
static u32 work_p99;
static u32 work_max;
static u32 input_p95;
static u32 interval_long_count;
static float interval_long_percent;
static u32 min_players;
static u32 min_enemies;
static u32 min_projectiles;
static u32 min_particles;
static u32 min_voices;
static u32 full_streak;
static u32 max_full_streak;
static u32 camera_sample_frames;
static u32 camera_all_visible_frames;
static u32 camera_inside_streak;
static u32 camera_max_inside_streak;
static float camera_all_visible_percent;
static u32 camera_max_occlusion_ms;
static u32 camera_max_inside_ms;
static MemorySnapshot memory_boot;
static MemorySnapshot memory_initial;
static MemorySnapshot memory_before;
static MemorySnapshot memory_after;
static MemorySnapshot memory_min;
static MemorySnapshot memory_heap_max;
static int have_initial_memory;
static int have_stability_memory;
static u32 cold_load_ms = 0xffffffffu;
static u32 assignment_ms = 0xffffffffu;
static u32 warm_loads[LOAD_CYCLE_COUNT];
static u32 release_times[LOAD_CYCLE_COUNT];
static u32 cycles_completed;
static u32 disconnect_times[CONTROLLER_TEST_COUNT];
static u32 reconnect_times[CONTROLLER_TEST_COUNT];
static u32 controller_completed;
static u32 controller_test_index;
static ControllerStep controller_step;
static u64 controller_mark;
static int missing_test_done;
static int missing_file_handled;
static int stats_computed;
static int aborted;
static int running = 1;
static TestPhase phase;
static unsigned summary_page;
static char error_message[192];
static u64 boot_start;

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

static const char *ok_text(int condition)
{
    return condition ? "OK" : "FEJL";
}

static void set_error(const char *format, ...)
{
    va_list arguments;

    va_start(arguments, format);
    vsnprintf(error_message, sizeof(error_message), format, arguments);
    va_end(arguments);
    phase = PHASE_ERROR;
}

static void capture_memory(MemorySnapshot *snapshot)
{
    struct mallinfo info = mallinfo();

    snapshot->mem1_arena = SYS_GetArena1Size();
    snapshot->mem2_arena = SYS_GetArena2Size();
    snapshot->heap_used = (u32)info.uordblks;
    snapshot->heap_free = (u32)info.fordblks;
    snapshot->mem1_free = snapshot->mem1_arena + snapshot->heap_free;
    snapshot->mem2_free = snapshot->mem2_arena;
}

static void track_memory(const MemorySnapshot *snapshot)
{
    if (phase == PHASE_SUMMARY || phase == PHASE_ERROR) {
        return;
    }
    if (snapshot->mem1_free < memory_min.mem1_free) {
        memory_min.mem1_free = snapshot->mem1_free;
        memory_min.mem1_arena = snapshot->mem1_arena;
        memory_min.heap_free = snapshot->heap_free;
    }
    if (snapshot->mem2_free < memory_min.mem2_free) {
        memory_min.mem2_free = snapshot->mem2_free;
        memory_min.mem2_arena = snapshot->mem2_arena;
    }
    if (snapshot->heap_used > memory_heap_max.heap_used) {
        memory_heap_max = *snapshot;
    }
}

static void sample_memory(void)
{
    MemorySnapshot snapshot;

    capture_memory(&snapshot);
    track_memory(&snapshot);
}

static u32 memory_reduction(u32 before, u32 after)
{
    return before > after ? before - after : 0;
}

static void update_controller_activity(void)
{
    u32 index;

    controller_mask = 0;
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        u32 type = 0;

        if (WPAD_Probe((s32)index, &type) == WPAD_ERR_NONE) {
            controller_mask |= 1u << index;
        }
    }
}

static u32 controller_count(void)
{
    u32 index;
    u32 count = 0;

    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (controller_mask & (1u << index)) {
            count++;
        }
    }
    return count;
}

static u32 any_button_down(u32 buttons)
{
    u32 index;

    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (WPAD_ButtonsDown((int)index) & buttons) {
            return 1;
        }
    }
    return 0;
}

static u32 read_be32(const u8 *data)
{
    return ((u32)data[0] << 24) |
        ((u32)data[1] << 16) |
        ((u32)data[2] << 8) |
        (u32)data[3];
}

static void present_empty(void);

static void present_load_status(const char *format, ...)
{
    va_list arguments;

    va_start(arguments, format);
    vsnprintf(load_status, sizeof(load_status), format, arguments);
    va_end(arguments);
    present_empty();
}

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
    present_empty();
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
            if (phase != PHASE_ERROR) {
                set_error("BOOT READ FEJLEDE: %d", result);
            }
            return 0;
        }
        if (memcmp(boot_header, "GRFP02", 6) != 0) {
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
            if (phase != PHASE_ERROR) {
                set_error("FST READ FEJLEDE: %d", result);
            }
            return 0;
        }
        snprintf(disc_status, sizeof(disc_status), "FST READ OK");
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

        if (chunk > DIO_CHUNK_SIZE) {
            chunk = DIO_CHUNK_SIZE;
        }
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
        present_load_status("DI SUBMIT %d", result);
        if (result == 0) {
            result = wait_disc_io();
            present_load_status("DI CALLBACK %d", result);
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
        if (phase != PHASE_ERROR) {
            set_error("DI_READ FEJLEDE: %s %d", path, result);
        }
        return 0;
    }
    snprintf(disc_status, sizeof(disc_status), "FIL OK %s", path);
    present_load_status("FIL OK %s", path);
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
    for (index = 0; index < STOPPORT_VOICE_COUNT; index++) {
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

static u32 next_random(void)
{
    random_state = random_state * 1664525u + 1013904223u;
    return random_state;
}

static float random_range(float minimum, float maximum)
{
    float fraction = (float)(next_random() >> 8) * (1.0f / 16777216.0f);

    return minimum + (maximum - minimum) * fraction;
}

static void respawn_particle(ParticleState *particle)
{
    particle->x = random_range(level.min_x + 0.5f, level.max_x - 0.5f);
    particle->y = random_range(0.2f, 4.0f);
    particle->z = random_range(level.min_z + 0.5f, level.max_z - 0.5f);
    particle->vx = random_range(-0.025f, 0.025f);
    particle->vy = random_range(0.005f, 0.035f);
    particle->vz = random_range(-0.025f, 0.025f);
    particle->life = 40u + next_random() % 80u;
}

static void initialize_scene(void)
{
    u32 index;

    memset(players, 0, sizeof(players));
    memset(enemies, 0, sizeof(enemies));
    memset(projectiles, 0, sizeof(projectiles));
    memset(particles, 0, sizeof(particles));
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        players[index].x = level.players[index].x;
        players[index].y = level.players[index].y;
        players[index].z = level.players[index].z;
        players[index].base_y = level.players[index].y;
        players[index].origin_x = level.players[index].x;
        players[index].origin_z = level.players[index].z;
        players[index].phase = level.players[index].phase;
    }
    for (index = 0; index < STOPPORT_ENEMY_COUNT; index++) {
        enemies[index].x = level.enemies[index].x;
        enemies[index].y = level.enemies[index].y;
        enemies[index].z = level.enemies[index].z;
        enemies[index].base_y = level.enemies[index].y;
        enemies[index].origin_x = level.enemies[index].x;
        enemies[index].origin_z = level.enemies[index].z;
        enemies[index].phase = level.enemies[index].phase;
    }
    for (index = 0; index < STOPPORT_PROJECTILE_COUNT; index++) {
        float angle = (float)index * 0.19634954f;

        projectiles[index].x = cosf(angle) * 2.0f;
        projectiles[index].y = 1.0f + (float)(index % 4u) * 0.4f;
        projectiles[index].z = sinf(angle) * 2.0f;
        projectiles[index].vx = cosf(angle * 1.7f) * 0.035f;
        projectiles[index].vy = index % 2u == 0u ? 0.021f : -0.017f;
        projectiles[index].vz = sinf(angle * 1.3f) * 0.035f;
    }
    random_state = 0x6d2b79f5u;
    for (index = 0; index < STOPPORT_PARTICLE_COUNT; index++) {
        respawn_particle(&particles[index]);
    }
    simulation_frame = 0;
}

static int start_sound(void)
{
    u32 index;

    if (!asnd_ready) {
        present_load_status("ASND INIT START");
        ASND_Init();
        asnd_ready = 1;
        present_load_status("ASND INIT OK");
    }
    present_load_status("ASND FLUSH START");
    DCFlushRange((void *)sound.samples, sound.samples_size);
    present_load_status("ASND FLUSH OK");
    for (index = 0; index < sound.voice_count; index++) {
        void *voice_data = (u8 *)sound.samples + index * sound.voice_stride;
        s32 status;

        present_load_status("ASND STEMME %u START", index);
        status = ASND_SetInfiniteVoice((s32)index, VOICE_MONO_16BIT_BE, (s32)sound.sample_rate,
            0, voice_data, (s32)sound.voice_stride, 24, 24);
        if (status == SND_INVALID) {
            stop_sound();
            set_error("ASND STEMME %u FEJLEDE", index);
            return 0;
        }
    }
    present_load_status("ASND STEMMER OK");
    present_load_status("ASND PAUSE START");
    ASND_Pause(0);
    present_load_status("ASND PAUSE OK");
    return 1;
}

static int load_scene(void)
{
    u8 *data = NULL;
    u32 size = 0;

    if (scene_loaded) {
        return 1;
    }
    if (!read_disc_file("stopport/level.bin", &data, &size)) {
        return 0;
    }
    if (!stop_level_parse(&level, data, size)) {
        free(data);
        set_error("UGYLDIG LEVEL.BIN");
        return 0;
    }
    free(data);
    data = NULL;
    if (!read_disc_file("stopport/graphics.bin", &data, &size)) {
        return 0;
    }
    if (!stop_graphics_parse(&graphics, data, size)) {
        free(data);
        set_error("UGYLDIG GRAPHICS.BIN");
        return 0;
    }
    free(data);
    data = NULL;
    if (!read_disc_file("stopport/audio.bin", &sound_buffer, &sound_buffer_size)) {
        return 0;
    }
    present_load_status("AUDIO PARSE START");
    if (!stop_audio_parse(&sound, sound_buffer, sound_buffer_size)) {
        unload_scene();
        set_error("UGYLDIG AUDIO.BIN");
        return 0;
    }
    present_load_status("AUDIO PARSE OK");
    scene_loaded = 1;
    present_load_status("SCENE INIT START");
    initialize_scene();
    present_load_status("SCENE INIT OK");
    if (!start_sound()) {
        unload_scene();
        return 0;
    }
    present_load_status("SCENE KLAR");
    return 1;
}

static u32 active_voice_count(void)
{
    u32 index;
    u32 count = 0;

    if (!asnd_ready) {
        return 0;
    }
    for (index = 0; index < STOPPORT_VOICE_COUNT; index++) {
        s32 status = ASND_StatusVoice((s32)index);

        if (status == SND_WORKING || status == SND_WAITING) {
            count++;
        }
    }
    return count;
}

static float ground_height(float x, float z)
{
    float height = 0.0f;
    u32 index;

    for (index = 0; index < level.obstacle_count; index++) {
        const StopObstacle *obstacle = &level.obstacles[index];

        if (obstacle->kind == 2u && x >= obstacle->min_x && x <= obstacle->max_x &&
            z >= obstacle->min_z && z <= obstacle->max_z && obstacle->max_y > height) {
            height = obstacle->max_y;
        }
    }
    return height;
}

static int horizontal_blocked(float x, float z, float radius)
{
    u32 index;

    for (index = 0; index < level.obstacle_count; index++) {
        const StopObstacle *obstacle = &level.obstacles[index];

        if (obstacle->kind != 2u && x + radius > obstacle->min_x && x - radius < obstacle->max_x &&
            z + radius > obstacle->min_z && z - radius < obstacle->max_z) {
            return 1;
        }
    }
    return 0;
}

static void move_with_collision(float *x, float *z, float desired_x, float desired_z, float radius)
{
    if (!horizontal_blocked(desired_x, desired_z, radius)) {
        *x = desired_x;
        *z = desired_z;
    } else if (!horizontal_blocked(desired_x, *z, radius)) {
        *x = desired_x;
    } else if (!horizontal_blocked(*x, desired_z, radius)) {
        *z = desired_z;
    }
}

static int point_inside_geometry(const guVector *point)
{
    u32 index;

    for (index = 0; index < level.obstacle_count; index++) {
        const StopObstacle *obstacle = &level.obstacles[index];

        if (point->x > obstacle->min_x && point->x < obstacle->max_x &&
            point->y > obstacle->min_y && point->y < obstacle->max_y &&
            point->z > obstacle->min_z && point->z < obstacle->max_z) {
            return 1;
        }
    }
    return 0;
}

static int ray_obstacle(const guVector *origin, const guVector *direction,
    const StopObstacle *obstacle, float *enter)
{
    float minimum = 0.0f;
    float maximum = 1.0f;
    float origins[3] = {origin->x, origin->y, origin->z};
    float directions[3] = {direction->x, direction->y, direction->z};
    float minima[3] = {obstacle->min_x, obstacle->min_y, obstacle->min_z};
    float maxima[3] = {obstacle->max_x, obstacle->max_y, obstacle->max_z};
    u32 axis;

    for (axis = 0; axis < 3u; axis++) {
        float first;
        float second;

        if (fabsf(directions[axis]) < 0.000001f) {
            if (origins[axis] < minima[axis] || origins[axis] > maxima[axis]) {
                return 0;
            }
            continue;
        }
        first = (minima[axis] - origins[axis]) / directions[axis];
        second = (maxima[axis] - origins[axis]) / directions[axis];
        if (first > second) {
            float temporary = first;
            first = second;
            second = temporary;
        }
        if (first > minimum) {
            minimum = first;
        }
        if (second < maximum) {
            maximum = second;
        }
        if (minimum > maximum) {
            return 0;
        }
    }
    *enter = minimum;
    return maximum >= 0.0f && minimum <= 1.0f;
}

static int ray_geometry_hit(const guVector *origin, const guVector *target,
    int occlusion_only, float *nearest)
{
    guVector direction = {
        target->x - origin->x,
        target->y - origin->y,
        target->z - origin->z
    };
    float best = 2.0f;
    u32 index;

    for (index = 0; index < level.obstacle_count; index++) {
        const StopObstacle *obstacle = &level.obstacles[index];
        float enter;

        if (occlusion_only && obstacle->kind == 2u) {
            continue;
        }
        if (ray_obstacle(origin, &direction, obstacle, &enter) && enter < best) {
            best = enter;
        }
    }
    *nearest = best;
    return best <= 1.0f;
}

static int center_in_frustum(float x, float y, float z)
{
    float view_x = camera_view[0][0] * x + camera_view[0][1] * y + camera_view[0][2] * z + camera_view[0][3];
    float view_y = camera_view[1][0] * x + camera_view[1][1] * y + camera_view[1][2] * z + camera_view[1][3];
    float view_z = camera_view[2][0] * x + camera_view[2][1] * y + camera_view[2][2] * z + camera_view[2][3];
    float depth = -view_z;
    float x_limit;
    float y_limit;

    if (depth <= 0.1f || depth >= 100.0f) {
        return 0;
    }
    y_limit = depth * camera_tan_half_fov;
    x_limit = y_limit * camera_aspect;
    return fabsf(view_x) <= x_limit && fabsf(view_y) <= y_limit;
}

static void update_camera(int measure)
{
    guVector desired;
    guVector candidate = {0.0f, 0.0f, 0.0f};
    float angle = (float)simulation_frame * level.camera_speed * 0.02f;
    u32 active = 0;
    u32 index;
    int all_visible = 1;
    int any_active = 0;

    camera_target.x = 0.0f;
    camera_target.y = 0.0f;
    camera_target.z = 0.0f;
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (controller_mask & (1u << index)) {
            camera_target.x += players[index].x;
            camera_target.y += players[index].y;
            camera_target.z += players[index].z;
            active++;
        }
    }
    if (active != 0u) {
        camera_target.x /= (float)active;
        camera_target.y /= (float)active;
        camera_target.z /= (float)active;
    } else {
        camera_target.x = (level.min_x + level.max_x) * 0.5f;
        camera_target.y = 1.0f;
        camera_target.z = (level.min_z + level.max_z) * 0.5f;
    }
    desired.x = camera_target.x + sinf(angle) * level.camera_radius;
    desired.y = camera_target.y + level.camera_height;
    desired.z = camera_target.z + cosf(angle) * level.camera_distance;
    for (index = 0; index < 9u; index++) {
        float factor = 1.0f - (float)index * 0.1f;
        float nearest;

        candidate.x = camera_target.x + (desired.x - camera_target.x) * factor;
        candidate.y = camera_target.y + (desired.y - camera_target.y) * factor;
        candidate.z = camera_target.z + (desired.z - camera_target.z) * factor;
        if (!point_inside_geometry(&candidate) &&
            !ray_geometry_hit(&camera_target, &candidate, 0, &nearest)) {
            break;
        }
    }
    camera_position = candidate;
    guLookAt(camera_view, &camera_position, &camera_up, &camera_target);
    GX_LoadPosMtxImm(camera_view, GX_PNMTX0);
    GX_SetCurrentMtx(GX_PNMTX0);
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        guVector position;
        float nearest;
        int occluded = 0;
        int visible = 0;

        if (!(controller_mask & (1u << index))) {
            players[index].occluded_streak = 0;
            continue;
        }
        any_active = 1;
        position.x = players[index].x;
        position.y = players[index].y;
        position.z = players[index].z;
        if (ray_geometry_hit(&camera_position, &position, 1, &nearest) &&
            nearest > 0.001f && nearest < 0.999f) {
            occluded = 1;
        }
        visible = center_in_frustum(position.x, position.y, position.z) && !occluded;
        if (!visible) {
            all_visible = 0;
        }
        if (measure) {
            if (occluded) {
                players[index].occluded_streak++;
                if (players[index].occluded_streak > players[index].max_occluded_streak) {
                    players[index].max_occluded_streak = players[index].occluded_streak;
                }
            } else {
                players[index].occluded_streak = 0;
            }
        }
    }
    if (measure && any_active) {
        camera_sample_frames++;
        if (all_visible) {
            camera_all_visible_frames++;
        }
    }
    if (measure) {
        if (point_inside_geometry(&camera_position)) {
            camera_inside_streak++;
            if (camera_inside_streak > camera_max_inside_streak) {
                camera_max_inside_streak = camera_inside_streak;
            }
        } else {
            camera_inside_streak = 0;
        }
    }
}

static void record_input(u32 index)
{
    u32 response;

    if (!players[index].input_pending) {
        return;
    }
    response = elapsed_us(players[index].input_start, gettime());
    if (input_count < INPUT_CAPACITY) {
        input_samples[input_count++] = response;
        input_counts[index]++;
    }
    players[index].input_pending = 0;
}

static void update_simulation(int measure)
{
    u32 index;

    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        PlayerState *player = &players[index];
        float desired_x;
        float desired_z;
        float radius = 1.5f + (float)index * 0.8f;
        u32 held;
        u32 down;

        if (!(controller_mask & (1u << index))) {
            continue;
        }
        held = WPAD_ButtonsHeld((int)index);
        down = WPAD_ButtonsDown((int)index);
        if (measure && (down & DIRECTION_BUTTONS)) {
            player->input_pending = 1;
            player->input_start = gettime();
        }
        if (held & WPAD_BUTTON_LEFT) {
            player->manual_x -= 0.05f;
        }
        if (held & WPAD_BUTTON_RIGHT) {
            player->manual_x += 0.05f;
        }
        if (held & WPAD_BUTTON_UP) {
            player->manual_z -= 0.05f;
        }
        if (held & WPAD_BUTTON_DOWN) {
            player->manual_z += 0.05f;
        }
        if (player->manual_x > 2.0f) player->manual_x = 2.0f;
        if (player->manual_x < -2.0f) player->manual_x = -2.0f;
        if (player->manual_z > 2.0f) player->manual_z = 2.0f;
        if (player->manual_z < -2.0f) player->manual_z = -2.0f;
        player->phase += 0.006f * (float)(index + 1u);
        desired_x = player->origin_x + cosf(player->phase) * radius + player->manual_x;
        desired_z = player->origin_z + sinf(player->phase) * radius * 0.7f + player->manual_z;
        if (desired_x < level.min_x + 0.5f) desired_x = level.min_x + 0.5f;
        if (desired_x > level.max_x - 0.5f) desired_x = level.max_x - 0.5f;
        if (desired_z < level.min_z + 0.5f) desired_z = level.min_z + 0.5f;
        if (desired_z > level.max_z - 0.5f) desired_z = level.max_z - 0.5f;
        move_with_collision(&player->x, &player->z, desired_x, desired_z, 0.35f);
        player->y = ground_height(player->x, player->z) + player->base_y;
        if (measure) {
            record_input(index);
        }
    }
    for (index = 0; index < STOPPORT_ENEMY_COUNT; index++) {
        EnemyState *enemy = &enemies[index];
        float desired_x;
        float desired_z;

        enemy->phase += 0.008f * (1.0f + (float)(index % 3u) * 0.2f);
        desired_x = enemy->origin_x + cosf(enemy->phase) * 0.8f;
        desired_z = enemy->origin_z + sinf(enemy->phase) * 0.6f;
        move_with_collision(&enemy->x, &enemy->z, desired_x, desired_z, 0.4f);
        enemy->y = ground_height(enemy->x, enemy->z) + enemy->base_y;
    }
    for (index = 0; index < STOPPORT_PROJECTILE_COUNT; index++) {
        ProjectileState *projectile = &projectiles[index];
        float old_x = projectile->x;
        float old_y = projectile->y;
        float old_z = projectile->z;
        guVector point;
        u32 obstacle_index;
        int hit = 0;

        projectile->x += projectile->vx;
        projectile->y += projectile->vy;
        projectile->z += projectile->vz;
        if (projectile->x < level.min_x + 0.2f || projectile->x > level.max_x - 0.2f) {
            projectile->vx = -projectile->vx;
            projectile->x = old_x;
        }
        if (projectile->z < level.min_z + 0.2f || projectile->z > level.max_z - 0.2f) {
            projectile->vz = -projectile->vz;
            projectile->z = old_z;
        }
        if (projectile->y < 0.2f || projectile->y > 4.5f) {
            projectile->vy = -projectile->vy;
            projectile->y = old_y;
        }
        point.x = projectile->x;
        point.y = projectile->y;
        point.z = projectile->z;
        for (obstacle_index = 0; obstacle_index < level.obstacle_count; obstacle_index++) {
            const StopObstacle *obstacle = &level.obstacles[obstacle_index];

            if (point.x > obstacle->min_x && point.x < obstacle->max_x &&
                point.y > obstacle->min_y && point.y < obstacle->max_y &&
                point.z > obstacle->min_z && point.z < obstacle->max_z) {
                hit = 1;
                break;
            }
        }
        if (hit) {
            projectile->x = old_x;
            projectile->y = old_y;
            projectile->z = old_z;
            projectile->vx = -projectile->vx;
            projectile->vy = -projectile->vy;
            projectile->vz = -projectile->vz;
        }
    }
    for (index = 0; index < STOPPORT_PARTICLE_COUNT; index++) {
        ParticleState *particle = &particles[index];

        particle->x += particle->vx;
        particle->y += particle->vy;
        particle->z += particle->vz;
        particle->vy -= 0.0008f;
        if (particle->life > 0u) {
            particle->life--;
        }
        if (particle->life == 0u || particle->y < 0.0f ||
            particle->x < level.min_x || particle->x > level.max_x ||
            particle->z < level.min_z || particle->z > level.max_z) {
            respawn_particle(particle);
        }
    }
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

static void render_geometry(void)
{
    u32 vertices = 4u + level.obstacle_count * 24u + STOPPORT_ENEMY_COUNT * 24u +
        STOPPORT_PROJECTILE_COUNT * 24u + STOPPORT_PARTICLE_COUNT * 24u;
    u32 index;

    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (controller_mask & (1u << index)) {
            vertices += 24u;
        }
    }
    GX_Begin(GX_QUADS, GX_VTXFMT0, (u16)vertices);
    emit_vertex(level.min_x, 0.0f, level.max_z, &graphics.floor);
    emit_vertex(level.max_x, 0.0f, level.max_z, &graphics.floor);
    emit_vertex(level.max_x, 0.0f, level.min_z, &graphics.floor);
    emit_vertex(level.min_x, 0.0f, level.min_z, &graphics.floor);
    for (index = 0; index < level.obstacle_count; index++) {
        const StopObstacle *obstacle = &level.obstacles[index];

        emit_cube_bounds(obstacle->min_x, obstacle->min_y, obstacle->min_z,
            obstacle->max_x, obstacle->max_y, obstacle->max_z, &graphics.wall);
    }
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (controller_mask & (1u << index)) {
            emit_cube(players[index].x, players[index].y, players[index].z,
                graphics.players[index].size, &graphics.players[index]);
        }
    }
    for (index = 0; index < STOPPORT_ENEMY_COUNT; index++) {
        emit_cube(enemies[index].x, enemies[index].y, enemies[index].z,
            graphics.enemy.size, &graphics.enemy);
    }
    for (index = 0; index < STOPPORT_PROJECTILE_COUNT; index++) {
        emit_cube(projectiles[index].x, projectiles[index].y, projectiles[index].z,
            graphics.projectile.size, &graphics.projectile);
    }
    for (index = 0; index < STOPPORT_PARTICLE_COUNT; index++) {
        emit_cube(particles[index].x, particles[index].y, particles[index].z,
            graphics.particle.size, &graphics.particle);
    }
    GX_End();
}

static void update_s1_load_stats(void)
{
    u32 player_count = controller_count();
    u32 voices = active_voice_count();

    if (player_count < min_players) min_players = player_count;
    if (STOPPORT_ENEMY_COUNT < min_enemies) min_enemies = STOPPORT_ENEMY_COUNT;
    if (STOPPORT_PROJECTILE_COUNT < min_projectiles) min_projectiles = STOPPORT_PROJECTILE_COUNT;
    if (STOPPORT_PARTICLE_COUNT < min_particles) min_particles = STOPPORT_PARTICLE_COUNT;
    if (voices < min_voices) min_voices = voices;
    if (player_count == STOPPORT_PLAYER_COUNT && voices == STOPPORT_VOICE_COUNT) {
        full_streak++;
        if (full_streak > max_full_streak) {
            max_full_streak = full_streak;
        }
    } else {
        full_streak = 0;
    }
}

static void reset_s1_stats(void)
{
    u32 index;

    work_count = 0;
    interval_count = 0;
    input_count = 0;
    memset(input_counts, 0, sizeof(input_counts));
    have_previous_frame = 0;
    last_work_us = 0;
    last_interval_us = 0;
    min_players = 0xffffffffu;
    min_enemies = 0xffffffffu;
    min_projectiles = 0xffffffffu;
    min_particles = 0xffffffffu;
    min_voices = 0xffffffffu;
    full_streak = 0;
    max_full_streak = 0;
    camera_sample_frames = 0;
    camera_all_visible_frames = 0;
    camera_inside_streak = 0;
    camera_max_inside_streak = 0;
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        players[index].occluded_streak = 0;
        players[index].max_occluded_streak = 0;
        players[index].input_pending = 0;
    }
    stats_computed = 0;
}

static void draw_summary(void);

static void draw_hud(void)
{
    u32 index;

    if (phase == PHASE_SUMMARY) {
        draw_summary();
        return;
    }
    hud_row(1, "STOPPORT GRFP02 - PAL 50 HZ");
    hud_row(17, "");
    switch (phase) {
        case PHASE_ASSIGN:
            hud_format(3, "CONTROLLERE KLAR: %u/3  MASKE: %u  TID: %u MS",
                controller_count(), controller_mask, diff_msec(boot_start, gettime()));
            hud_row(5, "TILSLUT OG TAEND TRE WII-CONTROLLERE");
            hud_row(6, "KANAL 1/2/3 = SPILLER 1/2/3");
            hud_row(8, "GRAENSE FOR TILDELING: 2000 MS");
            break;
        case PHASE_COLD:
            hud_row(3, "KOLD INDLAESNING OG FOERSTE INTERAKTIVE BILLEDE");
            break;
        case PHASE_READY:
            hud_format(3, "KOLD INDLAESNING: %u MS (GRAENSE 10000)", cold_load_ms);
            hud_row(5, "TRYK PLUS PAA EN CONTROLLER FOR 10 CYKLER");
            hud_row(6, "LYD ER AKTIV - JUSTER TV'ETS LYDSTYRKE");
            break;
        case PHASE_CYCLES:
            hud_format(3, "CYKLER: %u/10 MED INDLAESNING OG FRIGIVELSE", cycles_completed);
            hud_row(5, "DISC, BANE, GRAFIK OG 16 LYDSTEMMER");
            break;
        case PHASE_MISSING:
            hud_row(3, "TEST AF MANGLENDE FIL: stopport/mangler.bin");
            hud_format(5, "RESULTAT: %s", missing_file_handled ? "KORREKT AFVIST" : "FEJL");
            break;
        case PHASE_S1:
            hud_format(3, "S1 BILLEDE %u/6000  ARBEJDE %u US", work_count, last_work_us);
            hud_format(4, "KANALMASK%u E%u PR%u PA%u LYD%u  S1 SERIE %u",
                controller_mask, min_enemies, min_projectiles, min_particles, active_voice_count(), full_streak);
            hud_format(5, "INTERVAL %u US  INDDATA %u/%u/%u", last_interval_us,
                input_counts[0], input_counts[1], input_counts[2]);
            hud_row(7, "TRYK MINDST 3 RETNINGSTASTER PAA HVER CONTROLLER");
            hud_row(8, "ALLE OBJEKTER SKAL VAERE AKTIVE I 60 BILLEDER");
            break;
        case PHASE_CONTROLLERS: {
            u32 channel = controller_test_index % 3u;
            u32 other = (channel + 1u) % 3u;
            u32 cycle = controller_test_index / 3u + 1u;

            hud_format(3, "CONTROLLERTEST %u/9: KANAL %u CYKLUS %u",
                controller_test_index + 1u, channel + 1u, cycle);
            if (controller_step == CONTROLLER_PROMPT_DISCONNECT) {
                hud_format(5, "TRYK A PAA C%u SOM MARKERING - AFBRYD DEREFTER C%u", other + 1u, channel + 1u);
            } else if (controller_step == CONTROLLER_WAIT_DISCONNECT) {
                hud_format(5, "VENTER PAA AT C%u MELDER AFBRUDT", channel + 1u);
            } else if (controller_step == CONTROLLER_PROMPT_RECONNECT) {
                hud_format(5, "TRYK A PAA C%u SOM MARKERING - TAEND DEREFTER C%u", other + 1u, channel + 1u);
            } else {
                hud_format(5, "VENTER PAA AT C%u ER KLAR", channel + 1u);
            }
            hud_row(7, "MARKERING FOER HANDLING - OPERATORFORSINKELSE ER INKLUDERET");
            break;
        }
        case PHASE_ERROR:
            hud_row(3, "FEJL - PROGRAMMET ER IKKE FROSSET");
            hud_row(5, error_message);
            hud_row(11, disc_status);
            hud_row(12, load_status);
            if (disc_io_pending) {
                hud_row(7, "IOS KALD AKTIV - SLUK OG TAEND WII");
                hud_format(9, "VENTETID: %u MS", disc_wait_ms);
            } else {
                hud_row(7, "TRYK HOME FOR AT AFSLUTTE");
                hud_row(9, "");
            }
            break;
        default:
            break;
    }
    if (phase != PHASE_ERROR) {
        hud_row(15, disc_status);
        hud_row(16, load_status);
        if (disc_io_pending) {
            hud_format(17, "%s: %u MS", disc_step, disc_wait_ms);
            hud_row(19, "HOME BLOKERET UNDER IOS-KALD");
        } else {
            hud_row(19, "HOME: AFSLUT OG VIS RESULTATER");
        }
    }
    for (index = 20; index < 24; index++) {
        hud_row(index, "");
    }
}

static void present_empty(void)
{
    GX_DrawDone();
    GX_CopyDisp(xfb, GX_TRUE);
    GX_DrawDone();
    GX_Flush();
    draw_hud();
    VIDEO_WaitVSync();
    last_present_time = gettime();
    sample_memory();
}

static void run_frame(int measure)
{
    u64 start = gettime();
    u64 work_end;

    if (measure) {
        if (have_previous_frame && interval_count < S1_FRAME_COUNT) {
            last_interval_us = elapsed_us(previous_frame_start, start);
            interval_samples[interval_count++] = last_interval_us;
        }
        previous_frame_start = start;
        have_previous_frame = 1;
    }
    update_controller_activity();
    if (scene_loaded) {
        if (phase == PHASE_COLD) {
            present_load_status("SIMULATION START");
        }
        update_simulation(measure);
        if (phase == PHASE_COLD) {
            present_load_status("KAMERA START");
        }
        update_camera(measure);
        if (phase == PHASE_COLD) {
            present_load_status("GRAFIK START");
        }
        render_geometry();
        if (phase == PHASE_COLD) {
            present_load_status("GRAFIK OK");
        }
    }
    GX_DrawDone();
    GX_CopyDisp(xfb, GX_TRUE);
    GX_DrawDone();
    GX_Flush();
    if (phase == PHASE_COLD) {
        present_load_status("BILLEDKOPI OK");
    }
    work_end = gettime();
    if (measure && work_count < S1_FRAME_COUNT) {
        last_work_us = elapsed_us(start, work_end);
        work_samples[work_count++] = last_work_us;
    }
    draw_hud();
    VIDEO_WaitVSync();
    last_present_time = gettime();
    simulation_frame++;
    if (measure) {
        update_s1_load_stats();
    }
    sample_memory();
}

static void sift_down(u32 *values, size_t root, size_t count)
{
    while (root * 2u + 1u < count) {
        size_t child = root * 2u + 1u;
        u32 temporary;

        if (child + 1u < count && values[child] < values[child + 1u]) {
            child++;
        }
        if (values[root] >= values[child]) {
            return;
        }
        temporary = values[root];
        values[root] = values[child];
        values[child] = temporary;
        root = child;
    }
}

static void sort_u32(u32 *values, size_t count)
{
    size_t start;
    size_t end;

    if (count < 2u) {
        return;
    }
    for (start = count / 2u; start > 0u; start--) {
        sift_down(values, start - 1u, count);
    }
    for (end = count; end > 1u; end--) {
        u32 temporary = values[0];
        values[0] = values[end - 1u];
        values[end - 1u] = temporary;
        sift_down(values, 0, end - 1u);
    }
}

static u32 percentile(const u32 *values, size_t count, u32 percent)
{
    size_t rank;

    if (count == 0u) {
        return 0;
    }
    rank = (count * percent + 99u) / 100u;
    if (rank == 0u) {
        rank = 1;
    }
    return values[rank - 1u];
}

static u32 maximum(const u32 *values, size_t count)
{
    u32 result = 0;
    size_t index;

    for (index = 0; index < count; index++) {
        if (values[index] > result) {
            result = values[index];
        }
    }
    return result;
}

static u32 maximum_first_three(const u32 *values)
{
    u32 result = values[0];
    u32 index;

    for (index = 1; index < 3u; index++) {
        if (values[index] > result) {
            result = values[index];
        }
    }
    return result;
}

static void compute_statistics(void)
{
    u32 index;
    u32 maximum_occlusion = 0;

    if (stats_computed) {
        return;
    }
    sort_u32(work_samples, work_count);
    sort_u32(interval_samples, interval_count);
    sort_u32(input_samples, input_count);
    work_p95 = percentile(work_samples, work_count, 95);
    work_p99 = percentile(work_samples, work_count, 99);
    work_max = maximum(work_samples, work_count);
    input_p95 = percentile(input_samples, input_count, 95);
    interval_long_count = 0;
    for (index = 0; index < interval_count; index++) {
        if (interval_samples[index] >= 40000u) {
            interval_long_count++;
        }
    }
    interval_long_percent = interval_count == 0u ? 100.0f :
        100.0f * (float)interval_long_count / (float)interval_count;
    camera_all_visible_percent = camera_sample_frames == 0u ? 0.0f :
        100.0f * (float)camera_all_visible_frames / (float)camera_sample_frames;
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (players[index].max_occluded_streak > maximum_occlusion) {
            maximum_occlusion = players[index].max_occluded_streak;
        }
    }
    camera_max_occlusion_ms = maximum_occlusion * 20u;
    camera_max_inside_ms = camera_max_inside_streak * 20u;
    stats_computed = 1;
}

static int frame_ok(void)
{
    return work_count == S1_FRAME_COUNT && interval_count != 0u &&
        work_p95 <= 16000u && work_p99 <= 20000u && work_max <= 40000u &&
        interval_long_percent <= 1.0f;
}

static int memory_ok(void)
{
    return have_initial_memory && have_stability_memory &&
        memory_min.mem1_free >= 4u * ONE_MIB && memory_min.mem2_free >= 8u * ONE_MIB &&
        memory_reduction(memory_before.mem1_free, memory_after.mem1_free) <= 65536u &&
        memory_reduction(memory_before.mem2_free, memory_after.mem2_free) <= 65536u;
}

static int load_ok(void)
{
    return cycles_completed == LOAD_CYCLE_COUNT && cold_load_ms <= 10000u &&
        maximum_first_three(warm_loads) <= 5000u && maximum_first_three(release_times) <= 1000u;
}

static int objects_ok(void)
{
    return max_full_streak >= 60u && min_players == STOPPORT_PLAYER_COUNT &&
        min_enemies == STOPPORT_ENEMY_COUNT && min_projectiles == STOPPORT_PROJECTILE_COUNT &&
        min_particles == STOPPORT_PARTICLE_COUNT && min_voices == STOPPORT_VOICE_COUNT;
}

static int controllers_ok(void)
{
    u32 index;

    if (assignment_ms > 2000u || controller_completed != CONTROLLER_TEST_COUNT ||
        input_p95 > 60000u || input_counts[0] < 3u || input_counts[1] < 3u || input_counts[2] < 3u) {
        return 0;
    }
    for (index = 0; index < CONTROLLER_TEST_COUNT; index++) {
        if (disconnect_times[index] > 500u || reconnect_times[index] > 2000u) {
            return 0;
        }
    }
    return 1;
}

static int camera_ok(void)
{
    return camera_sample_frames != 0u && camera_all_visible_percent >= 95.0f &&
        camera_max_occlusion_ms <= 1000u && camera_max_inside_ms <= 100u;
}

static int completion_ok(void)
{
    return !aborted && work_count == S1_FRAME_COUNT && cycles_completed == LOAD_CYCLE_COUNT &&
        controller_completed == CONTROLLER_TEST_COUNT && missing_test_done;
}

static void draw_summary(void)
{
    u32 index;
    u32 warm_max = cycles_completed == LOAD_CYCLE_COUNT ? maximum_first_three(warm_loads) : 0xffffffffu;
    u32 release_max = cycles_completed == LOAD_CYCLE_COUNT ? maximum_first_three(release_times) : 0xffffffffu;
    u32 stability1 = have_stability_memory ? memory_reduction(memory_before.mem1_free, memory_after.mem1_free) : 0xffffffffu;
    u32 stability2 = have_stability_memory ? memory_reduction(memory_before.mem2_free, memory_after.mem2_free) : 0xffffffffu;
    u32 highwater1 = memory_reduction(memory_boot.mem1_free, memory_min.mem1_free);
    u32 highwater2 = memory_reduction(memory_boot.mem2_free, memory_min.mem2_free);
    int technical = frame_ok() && memory_ok() && load_ok() && objects_ok() &&
        controllers_ok() && camera_ok() && missing_file_handled && completion_ok();

    hud_format(1, "STOPPORT RESULTAT - SIDE %u/%u", summary_page + 1u, SUMMARY_PAGE_COUNT);
    switch (summary_page) {
        case 0:
            hud_format(3, "KOMPLET: %s  BILLEDER: %s  HUK: %s", ok_text(completion_ok()), ok_text(frame_ok()), ok_text(memory_ok()));
            hud_format(4, "INDLAESNING: %s  OBJEKTER: %s", ok_text(load_ok()), ok_text(objects_ok()));
            hud_format(5, "CONTROLLERE: %s  KAMERA: %s", ok_text(controllers_ok()), ok_text(camera_ok()));
            hud_format(6, "MANGLENDE FIL: %s  TEKNISK SAMLET: %s", ok_text(missing_file_handled), ok_text(technical));
            hud_row(8, "STOPPORT AFVENTER DESTINATIONSVURDERING");
            hud_row(9, "SE SIDE 7 FOR MANUELLE RESTPUNKTER");
            break;
        case 1:
            hud_format(3, "BILLEDER: %u/6000  INTERVALLER: %u", work_count, interval_count);
            hud_format(4, "ARBEJDE P95: %u US / 16000  %s", work_p95, ok_text(work_p95 <= 16000u));
            hud_format(5, "ARBEJDE P99: %u US / 20000  %s", work_p99, ok_text(work_p99 <= 20000u));
            hud_format(6, "ARBEJDE MAX: %u US / 40000  %s", work_max, ok_text(work_max <= 40000u));
            hud_format(7, "INTERVAL >=40MS: %u  %.2f%% / 1%%", interval_long_count, interval_long_percent);
            hud_row(9, "ARBEJDE SLUTTER EFTER GX KOPI OG DRAWDONE");
            hud_row(10, "HUD OG VSYNC ER KUN MED I INTERVAL");
            break;
        case 2:
            hud_format(3, "MEM1 MIN FRI: %u B / 4194304  %s", memory_min.mem1_free, ok_text(memory_min.mem1_free >= 4u * ONE_MIB));
            hud_format(4, "MEM2 MIN FRI: %u B / 8388608  %s", memory_min.mem2_free, ok_text(memory_min.mem2_free >= 8u * ONE_MIB));
            hud_format(5, "10 CYKLER MEM1 TAB: %u B / 65536", stability1);
            hud_format(6, "10 CYKLER MEM2 TAB: %u B / 65536", stability2);
            hud_format(7, "TOPFORBRUG MEM1: %u B  MEM2: %u B", highwater1, highwater2);
            hud_format(8, "NEWLIB HUKOMMELSE MAX: %u B  FRI VED MIN: %u B", memory_heap_max.heap_used, memory_min.heap_free);
            hud_row(10, "FRI MEM1 = ARENA + NEWLIB FREE");
            break;
        case 3:
            hud_format(3, "KOLD DENNE START: %u MS / 10000  %s", cold_load_ms, ok_text(cold_load_ms <= 10000u));
            hud_format(4, "VARM MAX 3: %u MS / 5000", warm_max);
            hud_format(5, "RELEASE MAX 3: %u MS / 1000", release_max);
            hud_format(6, "CYKLER: %u/10", cycles_completed);
            hud_row(8, "KOLD MAX: TRE SEPARATE STARTER");
            hud_row(9, "NOTER DENNE VERDI OG GENSTART TO GANGE");
            break;
        case 4:
            hud_format(3, "TILDELING: %u MS / 2000", assignment_ms);
            hud_format(4, "AFBRYD/GENFORBIND GENNEMFOERT: %u/9", controller_completed);
            hud_format(5, "INDDATA P95: %u US / 60000  PROEVER %u", input_p95, input_count);
            hud_format(6, "INDDATA C1/C2/C3: %u/%u/%u - MINST 3", input_counts[0], input_counts[1], input_counts[2]);
            for (index = 0; index < controller_completed && index < 9u; index++) {
                hud_format(8u + index, "C%u #%u: AFBRYD %u MS  GEN %u MS",
                    index % 3u + 1u, index / 3u + 1u, disconnect_times[index], reconnect_times[index]);
            }
            hud_row(18, "INDDATA: REGISTRERET TAST TIL SIMULERINGSSVAR");
            hud_row(19, "KANALBASERET TILDELING - IKKE CONTROLLER ID");
            break;
        case 5:
            hud_format(3, "KAMERA ALLE SYNLIGE: %.2f%% / 95%%", camera_all_visible_percent);
            hud_format(4, "FULD OKKLUSION MAX: %u MS / 1000", camera_max_occlusion_ms);
            hud_format(5, "KAMERA I GEOMETRI MAX: %u MS / 100", camera_max_inside_ms);
            hud_format(6, "SAMMENHAENGENDE S1: %u / 60 BILLEDER", max_full_streak);
            hud_format(7, "MIN P/E/PR/PA/LYD: %u/%u/%u/%u/%u", min_players, min_enemies,
                min_projectiles, min_particles, min_voices);
            hud_format(8, "MANGLENDE FIL KORREKT AFVIST: %s", ok_text(missing_file_handled));
            hud_row(10, "CENTRUM I FRUSTUM OG AABB-STRAALE ER OBJEKTIVE DELTEST");
            hud_row(11, "SPILBARHED SKAL STADIG VURDERES MANUELT");
            break;
        default:
            hud_row(3, "1. NOTER KOLD TID PAA SIDE 4");
            hud_row(4, "2. GENSTART HELE PROGRAMMET TO GANGE");
            hud_row(5, "3. SAMMENLIGN TRE KOLDE TIDER MED 10000 MS");
            hud_row(6, "4. VURDER OM FAELLESKAMERAET ER SPILBART");
            hud_row(7, "5. ARKIVER ALLE SIDER I VALIDERING.MD");
            hud_row(9, "VENSTRE/HOJRE: SKIFT SIDE");
            hud_row(10, "HOME: AFSLUT");
            hud_row(12, "SE STOPPORT.MD FOR METODER");
            break;
    }
}

static void test_missing_file(void)
{
    u32 offset;
    u32 size;

    missing_test_done = 1;
    if (!ensure_disc()) {
        missing_file_handled = 0;
        return;
    }
    missing_file_handled = !fst_find(&fst_view, "stopport/mangler.bin", &offset, &size);
}

static void start_controller_tests(void)
{
    controller_test_index = 0;
    controller_completed = 0;
    controller_step = CONTROLLER_PROMPT_DISCONNECT;
    phase = PHASE_CONTROLLERS;
}

static void update_controller_test(void)
{
    u32 channel = controller_test_index % 3u;
    u32 other = (channel + 1u) % 3u;
    u32 type = 0;
    s32 probe = WPAD_Probe((s32)channel, &type);

    switch (controller_step) {
        case CONTROLLER_PROMPT_DISCONNECT:
            if (WPAD_ButtonsDown((int)other) & WPAD_BUTTON_A) {
                controller_mark = gettime();
                controller_step = CONTROLLER_WAIT_DISCONNECT;
            }
            break;
        case CONTROLLER_WAIT_DISCONNECT:
            if (probe == WPAD_ERR_NO_CONTROLLER) {
                disconnect_times[controller_test_index] = diff_msec(controller_mark, gettime());
                controller_step = CONTROLLER_PROMPT_RECONNECT;
            }
            break;
        case CONTROLLER_PROMPT_RECONNECT:
            if (WPAD_ButtonsDown((int)other) & WPAD_BUTTON_A) {
                controller_mark = gettime();
                controller_step = CONTROLLER_WAIT_RECONNECT;
            }
            break;
        case CONTROLLER_WAIT_RECONNECT:
            if (probe == WPAD_ERR_NONE) {
                reconnect_times[controller_test_index] = diff_msec(controller_mark, gettime());
                controller_test_index++;
                controller_completed++;
                if (controller_test_index == CONTROLLER_TEST_COUNT) {
                    stop_sound();
                    phase = PHASE_SUMMARY;
                    summary_page = 0;
                } else {
                    controller_step = CONTROLLER_PROMPT_DISCONNECT;
                }
            }
            break;
    }
}

static int initialize_gx(void)
{
    Mtx44 projection;
    GXColor background = {12, 16, 24, 255};
    float yscale;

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
    GX_SetVtxAttrFmt(GX_VTXFMT0, GX_VA_CLR0, GX_CLR_RGB, GX_RGBA8, 0);
    GX_SetNumChans(1);
    GX_SetChanCtrl(GX_COLOR0A0, GX_DISABLE, GX_SRC_REG, GX_SRC_VTX,
        GX_LIGHTNULL, GX_DF_NONE, GX_AF_NONE);
    GX_SetNumTevStages(1);
    GX_SetTevOrder(GX_TEVSTAGE0, GX_TEXCOORDNULL, GX_TEXMAPNULL, GX_COLOR0A0);
    GX_SetTevOp(GX_TEVSTAGE0, GX_PASSCLR);
    camera_aspect = (float)rmode->fbWidth / (float)rmode->efbHeight;
    guPerspective(projection, 60.0f, camera_aspect, 0.1f, 100.0f);
    GX_LoadProjectionMtx(projection, GX_PERSPECTIVE);
    GX_CopyDisp(xfb, GX_TRUE);
    GX_DrawDone();
    GX_Flush();
    return 1;
}

static int allocate_samples(void)
{
    size_t bytes = (S1_FRAME_COUNT * 2u + INPUT_CAPACITY) * sizeof(u32);
    u32 *block = (u32 *)SYS_AllocArena2MemLo((u32)bytes, 32);

    if (block == NULL) {
        return 0;
    }
    work_samples = block;
    interval_samples = block + S1_FRAME_COUNT;
    input_samples = interval_samples + S1_FRAME_COUNT;
    return 1;
}

int main(void)
{
    u32 index;
    s32 wpad_status;

    boot_start = gettime();
    capture_memory(&memory_boot);
    memory_min = memory_boot;
    memory_heap_max = memory_boot;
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
    if (!initialize_gx() || !allocate_samples()) {
        hud_row(1, "INITIALISERING FEJLEDE");
        hud_row(3, "FIFO ELLER MEM2-SAMPLES KUNNE IKKE ALLOKERES");
        for (index = 0; index < 300u; index++) {
            VIDEO_WaitVSync();
        }
        return 1;
    }
    wpad_status = WPAD_Init();
    if (wpad_status != 0) {
        hud_row(1, "WPAD-INITIALISERING FEJLEDE");
        hud_format(3, "FEJLKODE: %d", wpad_status);
        for (index = 0; index < 300u; index++) {
            VIDEO_WaitVSync();
        }
        return 1;
    }
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        WPAD_SetDataFormat((s32)index, WPAD_FMT_BTNS);
    }
    memset(warm_loads, 0xff, sizeof(warm_loads));
    memset(release_times, 0xff, sizeof(release_times));
    memset(disconnect_times, 0xff, sizeof(disconnect_times));
    memset(reconnect_times, 0xff, sizeof(reconnect_times));
    phase = PHASE_ASSIGN;
    while (running && SYS_MainLoop()) {
        WPAD_ScanPads();
        update_controller_activity();
        if (!disc_io_pending && any_button_down(WPAD_BUTTON_HOME)) {
            if (phase == PHASE_SUMMARY || phase == PHASE_ERROR) {
                running = 0;
                continue;
            }
            aborted = 1;
            stop_sound();
            phase = PHASE_SUMMARY;
            summary_page = 0;
        }
        switch (phase) {
            case PHASE_ASSIGN:
                if (controller_mask == 0x7u) {
                    assignment_ms = diff_msec(boot_start, gettime());
                    phase = PHASE_COLD;
                } else {
                    present_empty();
                }
                break;
            case PHASE_COLD: {
                u64 start = gettime();

                if (!load_scene()) {
                    break;
                }
                run_frame(0);
                present_load_status("FOERSTE BILLEDE OK");
                cold_load_ms = diff_msec(start, last_present_time);
                capture_memory(&memory_initial);
                track_memory(&memory_initial);
                have_initial_memory = 1;
                phase = PHASE_READY;
                break;
            }
            case PHASE_READY:
                run_frame(0);
                if (any_button_down(WPAD_BUTTON_PLUS)) {
                    unload_scene();
                    capture_memory(&memory_before);
                    track_memory(&memory_before);
                    cycles_completed = 0;
                    phase = PHASE_CYCLES;
                }
                break;
            case PHASE_CYCLES: {
                u64 start = gettime();

                if (!load_scene()) {
                    break;
                }
                run_frame(0);
                warm_loads[cycles_completed] = diff_msec(start, last_present_time);
                start = gettime();
                unload_scene();
                release_times[cycles_completed] = diff_msec(start, gettime());
                cycles_completed++;
                sample_memory();
                if (cycles_completed == LOAD_CYCLE_COUNT) {
                    capture_memory(&memory_after);
                    track_memory(&memory_after);
                    have_stability_memory = 1;
                    test_missing_file();
                    if (phase != PHASE_ERROR) {
                        phase = PHASE_MISSING;
                    }
                }
                present_empty();
                break;
            }
            case PHASE_MISSING:
                present_empty();
                if (missing_test_done && missing_file_handled) {
                    static u32 missing_frames;

                    missing_frames++;
                    if (missing_frames >= 60u) {
                        missing_frames = 0;
                        if (load_scene()) {
                            reset_s1_stats();
                            phase = PHASE_S1;
                        }
                    }
                } else if (missing_test_done) {
                    phase = PHASE_SUMMARY;
                    stop_sound();
                }
                break;
            case PHASE_S1:
                run_frame(1);
                if (work_count == S1_FRAME_COUNT) {
                    start_controller_tests();
                }
                break;
            case PHASE_CONTROLLERS:
                run_frame(0);
                if (phase == PHASE_CONTROLLERS) {
                    update_controller_test();
                }
                break;
            case PHASE_SUMMARY:
                compute_statistics();
                if (any_button_down(WPAD_BUTTON_LEFT)) {
                    summary_page = (summary_page + SUMMARY_PAGE_COUNT - 1u) % SUMMARY_PAGE_COUNT;
                }
                if (any_button_down(WPAD_BUTTON_RIGHT)) {
                    summary_page = (summary_page + 1u) % SUMMARY_PAGE_COUNT;
                }
                if (scene_loaded) {
                    run_frame(0);
                } else {
                    present_empty();
                }
                break;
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
        if (result < 0 && phase != PHASE_ERROR) {
            set_error("DI CLOSE FEJLEDE: %d", result);
        }
        disc_fd = -1;
    }
    WPAD_Shutdown();
    VIDEO_SetBlack(TRUE);
    VIDEO_Flush();
    free(fst_data);
    free(dio_bounce);
    free(gp_fifo);
    return 0;
}
