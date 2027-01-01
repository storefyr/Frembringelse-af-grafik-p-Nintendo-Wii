#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <unistd.h>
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
#include "controller_selection.h"
#include "data.h"
#include "fst.h"
#include "game.h"
#include "measurement.h"

#ifdef REAKTORVAGT_DIAGNOSTIC
#include "measurement_export.h"
#include "maaling_build.h"
#include <fat.h>
#include <ogc/usb.h>
#include <ogc/usbstorage.h>
#include <sys/stat.h>
#endif

#define GX_FIFO_SIZE (256u * 1024u)
#define DIO_CHUNK_SIZE (32u * 1024u)
#define DIO_BOUNCE_SIZE (DIO_CHUNK_SIZE + 64u)
#define DI_LOW_READ 0x71
#define BOOT_HEADER_SIZE 0x430u
#define DI_IO_TIMEOUT_MS 5000u
#define MAX_DISC_FILE_SIZE (16u * 1024u * 1024u)
#define PROTOTYPE_EFFECT_FIRST_VOICE 4u
#define PROTOTYPE_EFFECT_VOICE_COUNT 8u
#define PROTOTYPE_VOICE_COUNT (PROTOTYPE_EFFECT_FIRST_VOICE + PROTOTYPE_EFFECT_VOICE_COUNT)
#define PROTOTYPE_EFFECT_VOLUME 255u
#define CONTROLLER_CHANNELS MOTOR_CONTROLLER_CHANNEL_COUNT
#define EFFECT_ATTACK_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 0u)
#define EFFECT_ENEMY_HIT_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 1u)
#define EFFECT_PLAYER_HIT_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 2u)
#define EFFECT_CHECKPOINT_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 3u)
#define EFFECT_WON_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 4u)
#define EFFECT_LOST_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 5u)
#define EFFECT_RESTART_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 6u)
#define EFFECT_ENEMY_ATTACK_VOICE (PROTOTYPE_EFFECT_FIRST_VOICE + 7u)

#ifdef REAKTORVAGT_DIAGNOSTIC
#define REAKTORVAGT_DISC_ID "GRFP04"
#define REAKTORVAGT_USB_CLASS_ALL 0x00u
#define REAKTORVAGT_USB_CLASS_MASS_STORAGE 0x08u
#define REAKTORVAGT_USBV0_GETDEVLIST 12
#define REAKTORVAGT_USB_DIAG_DEVICES 8u
#define REAKTORVAGT_USB_LIST_ATTEMPTS 50u
#define REAKTORVAGT_USB_LIST_DELAY_US 100000u
#else
#define REAKTORVAGT_DISC_ID "GRFP03"
#endif

typedef enum {
    PHASE_ASSIGN,
    PHASE_LOAD,
    PHASE_PLAY,
    PHASE_RECONNECT,
    PHASE_ERROR
} GamePhase;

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
static MotorControllerSelection controller_selection;
static int gx_ready;
static int running = 1;
static GamePhase phase;
static char error_message[192];
static u64 previous_frame;
static u32 last_work_us;
static u32 max_work_us;
static u32 frame_count;
static u32 cold_load_ms;
static u32 warm_reload_ms;
static u32 release_ms;
static u32 reload_count;
static MotorMeasurementSeries warm_reload_series;
static MotorMeasurementSeries release_series;
static u64 load_signal_started;
static int load_is_warm;
static MotorMeasurement measurement;
static MemorySnapshot memory_initial;
static MemorySnapshot memory_min;
static int memory_started;
static u64 measurement_previous_start;
static u64 last_present_time;
static int measurement_have_previous;
#ifdef REAKTORVAGT_DIAGNOSTIC
static int export_attempted;
static char export_status[160];
static char export_status_secondary[160];
static const char usb_oh0_path[] __attribute__((aligned(32))) = "/dev/usb/oh0";
static const char usb_oh1_path[] __attribute__((aligned(32))) = "/dev/usb/oh1";
static const char usb_ven_path[] __attribute__((aligned(32))) = "/dev/usb/ven";
static const char usb_msc_path[] __attribute__((aligned(32))) = "/dev/usb/msc";
#endif

static u32 elapsed_us(u64 start, u64 end)
{
    u64 value = ticks_to_microsecs(end - start);

    return value > 0xffffffffu ? 0xffffffffu : (u32)value;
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

static void sample_memory(void)
{
    MemorySnapshot snapshot;

    capture_memory(&snapshot);
    if (!memory_started) {
        memory_initial = snapshot;
        memory_min = snapshot;
        memory_started = 1;
        return;
    }
    if (snapshot.mem1_free < memory_min.mem1_free) {
        memory_min.mem1_free = snapshot.mem1_free;
        memory_min.mem1_arena = snapshot.mem1_arena;
        memory_min.heap_free = snapshot.heap_free;
    }
    if (snapshot.mem2_free < memory_min.mem2_free) {
        memory_min.mem2_free = snapshot.mem2_free;
        memory_min.mem2_arena = snapshot.mem2_arena;
    }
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
            present_empty();
        }
        WPAD_ScanPads();
        VIDEO_WaitVSync();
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
        if (memcmp(boot_header, REAKTORVAGT_DISC_ID, 6) != 0) {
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
    if (sound.voice_count < PROTOTYPE_VOICE_COUNT) {
        set_error("FOR FAA LYDSTEMMER");
        return 0;
    }
    if (!asnd_ready) {
        ASND_Init();
        asnd_ready = 1;
    }
    ASND_Pause(0);
    return 1;
}

static void play_effect(u32 voice)
{
    void *voice_data;
    s32 status;

    if (!asnd_ready || voice < PROTOTYPE_EFFECT_FIRST_VOICE ||
        voice >= PROTOTYPE_VOICE_COUNT || voice >= sound.voice_count) {
        return;
    }
    voice_data = (u8 *)sound.samples + voice * sound.voice_stride;
    status = ASND_SetVoice((s32)voice, VOICE_MONO_16BIT_BE, (s32)sound.sample_rate,
        0, voice_data, (s32)sound.voice_stride,
        PROTOTYPE_EFFECT_VOLUME, PROTOTYPE_EFFECT_VOLUME, NULL);
    if (status == SND_INVALID) {
        set_error("ASND EFFEKT %u FEJLEDE", voice);
    }
}

static void handle_game_events(u32 events)
{
    if (events & REAKTORVAGT_EVENT_ATTACK) play_effect(EFFECT_ATTACK_VOICE);
    if (events & REAKTORVAGT_EVENT_ENEMY_HIT) play_effect(EFFECT_ENEMY_HIT_VOICE);
    if (events & REAKTORVAGT_EVENT_PLAYER_HIT) play_effect(EFFECT_PLAYER_HIT_VOICE);
    if (events & REAKTORVAGT_EVENT_CHECKPOINT) play_effect(EFFECT_CHECKPOINT_VOICE);
    if (events & REAKTORVAGT_EVENT_WON) play_effect(EFFECT_WON_VOICE);
    if (events & REAKTORVAGT_EVENT_LOST) play_effect(EFFECT_LOST_VOICE);
    if (events & REAKTORVAGT_EVENT_RESTART) play_effect(EFFECT_RESTART_VOICE);
    if (events & REAKTORVAGT_EVENT_ENEMY_ATTACK) play_effect(EFFECT_ENEMY_ATTACK_VOICE);
}

static u32 active_sound_voices(void)
{
    u32 index;
    u32 count = 0u;

    if (!asnd_ready) {
        return 0u;
    }
    for (index = 0; index < PROTOTYPE_VOICE_COUNT; index++) {
        if (ASND_StatusVoice((s32)index) == SND_WORKING) {
            count++;
        }
    }
    return count;
}

#ifdef REAKTORVAGT_DIAGNOSTIC
static void export_memory(ReaktorvagtExportMemory *destination, const MemorySnapshot *source)
{
    destination->mem1_arena = source->mem1_arena;
    destination->mem2_arena = source->mem2_arena;
    destination->mem1_free = source->mem1_free;
    destination->mem2_free = source->mem2_free;
    destination->heap_used = source->heap_used;
    destination->heap_free = source->heap_free;
}

static int export_path_state(const char *path)
{
    struct stat info;

    if (stat(path, &info) == 0) {
        return 0;
    }
    return errno == ENOENT ? 1 : -1;
}

static s32 wait_for_usb_list(usb_device_entry *devices, u8 capacity, u8 *count)
{
    u8 attempt;
    s32 result = 0;

    for (attempt = 0u; attempt < REAKTORVAGT_USB_LIST_ATTEMPTS; attempt++) {
        *count = 0u;
        result = USB_GetDeviceList(devices, capacity,
            REAKTORVAGT_USB_CLASS_MASS_STORAGE, count);
        if (result < 0 || *count > 0u) {
            return result;
        }
        usleep(REAKTORVAGT_USB_LIST_DELAY_US);
    }
    return result;
}

typedef struct {
    s32 result;
    u8 count;
    u16 vid;
    u16 pid;
} UsbDirectResult;

static void direct_usb_list(const char *path, u8 interface_class, UsbDirectResult *result)
{
    static u8 number __attribute__((aligned(32)));
    static u8 class __attribute__((aligned(32)));
    static u8 count __attribute__((aligned(32)));
    static u32 raw[16] __attribute__((aligned(32)));
    static ioctlv vectors[4] __attribute__((aligned(32)));
    s32 fd;

    result->result = 0;
    result->count = 0u;
    result->vid = 0u;
    result->pid = 0u;
    fd = IOS_Open(path, IPC_OPEN_NONE);
    if (fd < 0) {
        result->result = fd;
        return;
    }
    number = REAKTORVAGT_USB_DIAG_DEVICES;
    class = interface_class;
    count = 0u;
    memset(raw, 0, sizeof(raw));
    vectors[0].data = &number;
    vectors[0].len = sizeof(number);
    vectors[1].data = &class;
    vectors[1].len = sizeof(class);
    vectors[2].data = &count;
    vectors[2].len = sizeof(count);
    vectors[3].data = raw;
    vectors[3].len = sizeof(raw);
    result->result = IOS_Ioctlv(fd, REAKTORVAGT_USBV0_GETDEVLIST, 2, 2, vectors);
    result->count = count;
    IOS_Close(fd);
    if (result->result >= 0 && result->count > 0u) {
        result->vid = (u16)(raw[1] >> 16);
        result->pid = (u16)raw[1];
    }
}

static s32 probe_usb_path(const char *path)
{
    s32 fd = IOS_Open(path, IPC_OPEN_READ);

    if (fd < 0) {
        return fd;
    }
    IOS_Close(fd);
    return 1;
}

static void diagnose_usb_absent(u8 mass_count)
{
    usb_device_entry devices[REAKTORVAGT_USB_DIAG_DEVICES];
    UsbDirectResult oh0_all;
    UsbDirectResult oh0_mass;
    UsbDirectResult oh1_all;
    UsbDirectResult oh1_mass;
    u8 all_count = 0u;
    u16 all_vid = 0u;
    u16 all_pid = 0u;
    s32 all_result;
    s32 ven_status;
    s32 msc_status;

    direct_usb_list(usb_oh0_path, REAKTORVAGT_USB_CLASS_ALL, &oh0_all);
    direct_usb_list(usb_oh0_path, REAKTORVAGT_USB_CLASS_MASS_STORAGE, &oh0_mass);
    direct_usb_list(usb_oh1_path, REAKTORVAGT_USB_CLASS_ALL, &oh1_all);
    direct_usb_list(usb_oh1_path, REAKTORVAGT_USB_CLASS_MASS_STORAGE, &oh1_mass);
    memset(devices, 0, sizeof(devices));
    all_result = USB_GetDeviceList(devices, REAKTORVAGT_USB_DIAG_DEVICES,
        REAKTORVAGT_USB_CLASS_ALL, &all_count);
    if (all_result >= 0 && all_count > 0u) {
        all_vid = devices[0].vid;
        all_pid = devices[0].pid;
    }
    ven_status = probe_usb_path(usb_ven_path);
    msc_status = probe_usb_path(usb_msc_path);
    snprintf(export_status, sizeof(export_status),
        "USB DIAG INGEN %u OH0 A%d/%u M%d/%u %04X:%04X OH1 A%d/%u M%d/%u %04X:%04X",
        (unsigned)mass_count, (int)oh0_all.result, (unsigned)oh0_all.count,
        (int)oh0_mass.result, (unsigned)oh0_mass.count,
        (unsigned)oh0_all.vid, (unsigned)oh0_all.pid,
        (int)oh1_all.result, (unsigned)oh1_all.count,
        (int)oh1_mass.result, (unsigned)oh1_mass.count,
        (unsigned)oh1_all.vid, (unsigned)oh1_all.pid);
    snprintf(export_status_secondary, sizeof(export_status_secondary),
        "USB DIAG VEN %d MSC %d ALL %d/%u %04X:%04X",
        (int)ven_status, (int)msc_status, (int)all_result, (unsigned)all_count,
        (unsigned)all_vid, (unsigned)all_pid);
}

static void diagnose_usb_device(void)
{
    usb_device_entry devices[REAKTORVAGT_USB_DIAG_DEVICES];
    usbstorage_handle device;
    u8 count = 0;
    u8 index;
    u8 lun;
    s32 result;
    s32 max_lun;
    s32 lun_result;
    int have_error = 0;

    memset(devices, 0, sizeof(devices));
    result = wait_for_usb_list(devices, REAKTORVAGT_USB_DIAG_DEVICES, &count);
    if (result < 0) {
        snprintf(export_status, sizeof(export_status), "USB DIAG LIST %d", (int)result);
        return;
    }
    for (index = 0u; index < count && index < REAKTORVAGT_USB_DIAG_DEVICES; index++) {
        if (devices[index].vid == 0u || devices[index].pid == 0u) {
            continue;
        }
        result = USBStorage_Open(&device, devices[index].device_id,
            devices[index].vid, devices[index].pid);
        if (result < 0) {
            snprintf(export_status, sizeof(export_status), "USB DIAG OPEN %04X:%04X %d",
                (unsigned)devices[index].vid, (unsigned)devices[index].pid, (int)result);
            have_error = 1;
            continue;
        }
        max_lun = USBStorage_GetMaxLUN(&device);
        lun_result = -1;
        for (lun = 0u; lun < max_lun && lun < REAKTORVAGT_USB_DIAG_DEVICES; lun++) {
            lun_result = USBStorage_MountLUN(&device, lun);
            if (lun_result >= 0) {
                snprintf(export_status, sizeof(export_status), "USB DIAG OK %04X:%04X L%u",
                    (unsigned)devices[index].vid, (unsigned)devices[index].pid,
                    (unsigned)lun);
                USBStorage_Close(&device);
                return;
            }
        }
        snprintf(export_status, sizeof(export_status), "USB DIAG LUN %04X:%04X %d",
            (unsigned)devices[index].vid, (unsigned)devices[index].pid, (int)lun_result);
        have_error = 1;
        USBStorage_Close(&device);
    }
    if (!have_error) {
        diagnose_usb_absent(count);
    }
}

static void diagnose_usb(void)
{
    export_attempted = 1;
    if (!__io_usbstorage.startup()) {
        snprintf(export_status, sizeof(export_status), "USB DIAG START");
        return;
    }
    diagnose_usb_device();
    __io_usbstorage.shutdown();
}

static void export_write_data(const u8 *data, size_t size)
{
    char final_path[80];
    char temporary_path[80];
    u32 index;
    int state = 0;
    int failed;
    int mounted = 0;
    FILE *file;
    usb_device_entry device;
    u8 device_count = 0u;
    s32 list_result;

    if (!__io_usbstorage.startup()) {
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: USB START");
        return;
    }
    list_result = wait_for_usb_list(&device, 1u, &device_count);
    if (list_result < 0) {
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: USB LIST %d",
            (int)list_result);
        __io_usbstorage.shutdown();
        return;
    }
    if (device_count == 0u) {
        diagnose_usb_absent(device_count);
        __io_usbstorage.shutdown();
        return;
    }
    if (!__io_usbstorage.isInserted()) {
        diagnose_usb_device();
        __io_usbstorage.shutdown();
        return;
    }
    if (!fatMountSimple("usb", &__io_usbstorage)) {
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: USB FILSYSTEM");
        __io_usbstorage.shutdown();
        return;
    }
    mounted = 1;
    for (index = 1u; index < 10000u; index++) {
        snprintf(final_path, sizeof(final_path), "usb:/reaktorvagt-maaling-%04u.bin",
            (unsigned)index);
        snprintf(temporary_path, sizeof(temporary_path), "usb:/reaktorvagt-maaling-%04u.tmp",
            (unsigned)index);
        state = export_path_state(final_path);
        if (state < 0) {
            break;
        }
        if (state == 0) {
            continue;
        }
        state = export_path_state(temporary_path);
        if (state < 0) {
            break;
        }
        if (state != 0) {
            break;
        }
    }
    if (index >= 10000u || state < 0) {
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: INGEN LEDIG FIL");
        goto cleanup;
    }
    file = fopen(temporary_path, "wb");
    if (file == NULL) {
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: FIL AABNING");
        goto cleanup;
    }
    failed = fwrite(data, 1u, size, file) != size;
    if (fclose(file) != 0) {
        failed = 1;
    }
    if (failed) {
        remove(temporary_path);
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: FILSKRIVNING");
        goto cleanup;
    }
    if (rename(temporary_path, final_path) != 0) {
        remove(temporary_path);
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: NYT FILNAVN");
        goto cleanup;
    }
    snprintf(export_status, sizeof(export_status), "EKSPORT OK %s", final_path);

cleanup:
    if (mounted) {
        fatUnmount("usb");
        __io_usbstorage.shutdown();
    }
}

static void export_measurements(void)
{
    ReaktorvagtExportMetadata metadata;
    size_t size;
    u8 *data;

    if (export_attempted) {
        return;
    }
    export_attempted = 1;
    if (!measurement.complete) {
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: MAALING IKKE FAERDIG");
        return;
    }
    memset(&metadata, 0, sizeof(metadata));
    metadata.build_id = REAKTORVAGT_MAALING_BUILD_ID;
    memcpy(metadata.disc_id, REAKTORVAGT_DISC_ID, sizeof(metadata.disc_id));
    metadata.frame_count = frame_count;
    metadata.cold_load_ms = cold_load_ms;
    metadata.warm_reload_ms = warm_reload_ms;
    metadata.release_ms = release_ms;
    metadata.reload_count = reload_count;
    metadata.controller_channel = controller_channel;
    export_memory(&metadata.memory_initial, &memory_initial);
    export_memory(&metadata.memory_min, &memory_min);
    metadata.warm_reload_series = warm_reload_series;
    metadata.release_series = release_series;
    size = reaktorvagt_export_size(&measurement);
    data = (u8 *)malloc(size);
    if (data == NULL) {
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: HUKOMMELSE");
        return;
    }
    if (!reaktorvagt_export_write(data, size, &measurement, &metadata)) {
        free(data);
        snprintf(export_status, sizeof(export_status), "EKSPORT FEJL: FORMAT");
        return;
    }
    export_write_data(data, size);
    free(data);
}
#endif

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
    int enemy_visible = view->enemy_health > 0u;
    u32 vertices = 4u + content.level.obstacle_count * 24u + 2u * 24u +
        (enemy_visible ? 24u : 0u);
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
    if (enemy_visible) {
        emit_cube(view->enemy_position.x, view->enemy_position.y + 0.75f - bob,
            view->enemy_position.z, graphics.enemy.size, &graphics.enemy);
    }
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
#ifdef REAKTORVAGT_DIAGNOSTIC
    hud_row(12, "");
#endif
    hud_row(13, "");
    hud_row(15, "");
    hud_row(17, "");
    hud_row(18, "");
    hud_row(19, "");
    hud_row(20, "");
    hud_row(21, "");
    hud_row(22, "");
    hud_row(23, "");
    if (phase == PHASE_ASSIGN) {
        hud_row(3, "TRYK A PA EN CONTROLLER");
        if (controller_selection.pending_channel >= 0) {
            hud_format(5, "A REGISTRERET PA KANAL %u - VENTER PA KANAL",
                (unsigned)controller_selection.pending_channel + 1u);
        } else {
            hud_row(5, "INGEN KANAL VALGT UDEN A TRYKK");
        }
        hud_row(19, "HOME: AFSLUT");
    } else if (phase == PHASE_RECONNECT) {
        hud_row(3, "CONTROLLER AFBRUDT - SPILLET ER PAUSET");
        hud_row(5, "TRYK A PA EN CONTROLLER FOR AT GENOPTAGE");
        if (controller_selection.pending_channel >= 0) {
            hud_format(7, "A REGISTRERET PA KANAL %u - VENTER PA KANAL",
                (unsigned)controller_selection.pending_channel + 1u);
        }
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
        u32 active_voices = active_sound_voices();
        const char *sound_status;

        if (!asnd_ready) {
            sound_status = "IKKE STARTET";
        } else if (ASND_Is_Paused()) {
            sound_status = "PAUSET";
        } else if (active_voices > PROTOTYPE_EFFECT_VOICE_COUNT) {
            sound_status = "FEJL";
        } else {
            sound_status = "KLAR";
        }
        reaktorvagt_game_view(&game, &view);
        hud_format(3, "HELBRED %u  FJENDE %u  TICK %u",
            view.player_health, view.enemy_health, (unsigned)game.clock.tick);
        hud_format(5, "FJENDE: %s  KONTROLPUNKT: %s",
            view.enemy_health == 0u ? "BESEJRET" : enemy_mode_text(view.enemy_mode),
            view.checkpoint_active ? "AKTIV" : "IKKE AKTIV");
        hud_format(7, "ARBEJDE %u US  MAX %u US  BILLEDER %u",
            last_work_us, max_work_us, frame_count);
        hud_format(9, "KOLD %u MS  VARM %u MS  REL %u MS  GEN %u",
            cold_load_ms, warm_reload_ms, release_ms, reload_count);
        hud_row(11, "RETNING: BEVAEG  A: ANGREB");
#ifdef REAKTORVAGT_DIAGNOSTIC
        if (export_attempted) {
            hud_row(12, export_status);
        } else if (!measurement.complete) {
            hud_row(12, "2: USB DIAG  MAALING PAAGAAR");
        } else {
            hud_row(12, "2: EKSPORT TIL USB");
        }
#endif
#ifdef REAKTORVAGT_DIAGNOSTIC
        if (export_attempted && export_status_secondary[0] != '\0') {
            hud_row(13, export_status_secondary);
        } else
#endif
        {
            hud_row(13, "PLUS: GENSTART  MINUS: GENINDLAES  HOME: AFSLUT");
        }
        if (view.phase == REAKTORVAGT_PHASE_WON) {
            hud_row(15, "REAKTOREN ER SIKRET - PLUS: GENSTART");
        } else if (view.phase == REAKTORVAGT_PHASE_LOST) {
            hud_row(15, "SPILLEREN ER NEDTAGET - PLUS: GENSTART");
        } else if (view.checkpoint_active) {
            hud_row(15, "FORLAD OG GA IND I KONTROLPUNKTET IGEN FOR AT FYLD HELBRED");
        } else {
            hud_row(15, "GA TIL KONTROLPUNKTET FOR AT AKTIVERE DET");
        }
        hud_format(17, "MEM1 MIN %u B  MEM2 MIN %u B",
            memory_min.mem1_free, memory_min.mem2_free);
        hud_format(18, "LYD: %s  AKTIVE %u/%u  EFFEKTER %u",
            sound_status, active_voices, PROTOTYPE_VOICE_COUNT,
            PROTOTYPE_EFFECT_VOICE_COUNT);
        hud_format(19, "MEM1 START %u B  MEM2 START %u B",
            memory_initial.mem1_free, memory_initial.mem2_free);
        hud_format(20, "FNV W %08X  I %08X",
            (unsigned)measurement.work_fnv1a, (unsigned)measurement.interval_fnv1a);
        if (measurement.complete) {
            u32 interval_whole = measurement.interval_long_ppm / 10000u;
            u32 interval_fraction = measurement.interval_long_ppm % 10000u;

            hud_format(21, "P95 %u US  P99 %u US  >=40MS %u/%u %u.%04u%%",
                measurement.work_p95_us, measurement.work_p99_us,
                measurement.interval_long_count, measurement.interval_count,
                interval_whole, interval_fraction);
        } else {
            hud_format(21, "MAALING %u/%u BILLEDER",
                measurement.work_count, (unsigned)MOTOR_MEASUREMENT_CAPACITY);
        }
        hud_format(22, "VARM %u/%u/%u MS  MAX %u  %u/3",
            warm_reload_series.values[0], warm_reload_series.values[1],
            warm_reload_series.values[2], warm_reload_series.maximum, warm_reload_series.count);
        hud_format(23, "REL %u/%u/%u MS  MAX %u  %u/3",
            release_series.values[0], release_series.values[1],
            release_series.values[2], release_series.maximum, release_series.count);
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
    last_present_time = gettime();
}

static void run_frame(u64 start)
{
    u64 work_end;
    u32 interval_us = 0u;
    int has_interval = measurement_have_previous;

    if (has_interval) {
        interval_us = elapsed_us(measurement_previous_start, start);
    }
    measurement_previous_start = start;
    measurement_have_previous = 1;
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
    motor_measurement_add(&measurement, last_work_us, has_interval, interval_us);
    if (measurement.work_count >= MOTOR_MEASUREMENT_CAPACITY && !measurement.complete) {
        motor_measurement_summarize(&measurement);
    }
#ifdef REAKTORVAGT_DIAGNOSTIC
    if (!export_attempted) {
        sample_memory();
    }
#else
    sample_memory();
#endif
    frame_count++;
    draw_hud();
    VIDEO_WaitVSync();
    last_present_time = gettime();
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

static int poll_controller_selection(void)
{
    uint8_t a_pressed[CONTROLLER_CHANNELS] = {0};
    uint8_t ready[CONTROLLER_CHANNELS] = {0};
    u32 channel;

    for (channel = 0; channel < CONTROLLER_CHANNELS; channel++) {
        u32 type = 0;

        a_pressed[channel] = (WPAD_ButtonsDown((int)channel) & WPAD_BUTTON_A) != 0u;
        ready[channel] = WPAD_Probe((int)channel, &type) == WPAD_ERR_NONE;
    }
    return motor_controller_selection_advance(&controller_selection,
        a_pressed, ready, CONTROLLER_CHANNELS);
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
    motor_controller_selection_init(&controller_selection);
    motor_measurement_init(&measurement);
    motor_measurement_series_init(&warm_reload_series);
    motor_measurement_series_init(&release_series);
    previous_frame = gettime();
    while (running && SYS_MainLoop()) {
        WPAD_ScanPads();
        if (!disc_io_pending && any_button_down(WPAD_BUTTON_HOME)) {
            running = 0;
            continue;
        }
        switch (phase) {
            case PHASE_ASSIGN:
                if (poll_controller_selection()) {
                    controller_channel = controller_selection.selected_channel;
                    load_signal_started = gettime();
                    load_is_warm = 0;
                    phase = PHASE_LOAD;
                }
                present_empty();
                break;
            case PHASE_RECONNECT:
                if (poll_controller_selection()) {
                    controller_channel = controller_selection.selected_channel;
                    reaktorvagt_game_cancel_pending_input(&game);
                    measurement_have_previous = 0;
                    previous_frame = gettime();
                    phase = PHASE_PLAY;
                }
                present_empty();
                break;
            case PHASE_LOAD: {
                u32 completed_load_ms;

                if (load_scene()) {
                    measurement_have_previous = 0;
                    sample_memory();
                    run_frame(gettime());
                    completed_load_ms = diff_msec(load_signal_started, last_present_time);
                    if (load_is_warm) {
                        warm_reload_ms = completed_load_ms;
                        motor_measurement_series_add(&warm_reload_series, completed_load_ms);
                    } else {
                        cold_load_ms = completed_load_ms;
                    }
                    previous_frame = gettime();
                    phase = PHASE_PLAY;
                } else if (phase != PHASE_ERROR) {
                    set_error("INDLAESNING FEJLEDE");
                    present_empty();
                }
                break;
            }
            case PHASE_PLAY: {
                u64 frame_start = gettime();
                u32 type = 0;
                u32 down;
                u64 now;
                u32 elapsed;
                u32 held;
                u32 pressed;

                if (controller_channel < 0 ||
                    WPAD_Probe(controller_channel, &type) != WPAD_ERR_NONE) {
                    controller_channel = -1;
                    reaktorvagt_game_cancel_pending_input(&game);
                    motor_controller_selection_init(&controller_selection);
                    measurement_have_previous = 0;
                    phase = PHASE_RECONNECT;
                    present_empty();
                    break;
                }
                down = WPAD_ButtonsDown(controller_channel);
                if ((down & WPAD_BUTTON_MINUS) && !disc_io_pending) {
                    u64 started = gettime();

                    load_signal_started = started;
                    load_is_warm = 1;
                    unload_scene();
                    release_ms = diff_msec(started, gettime());
                    motor_measurement_series_add(&release_series, release_ms);
                    reload_count++;
                    phase = PHASE_LOAD;
                    present_empty();
                    break;
                }
#ifdef REAKTORVAGT_DIAGNOSTIC
                if ((down & WPAD_BUTTON_2) && !export_attempted) {
                    if (measurement.complete) {
                        export_measurements();
                    } else {
                        diagnose_usb();
                    }
                    present_empty();
                    break;
                }
#endif
                now = frame_start;
                elapsed = diff_msec(previous_frame, now);
                previous_frame = now;
                held = map_buttons(WPAD_ButtonsHeld(controller_channel));
                pressed = map_buttons(down);
                reaktorvagt_game_advance(&game, held, pressed, elapsed);
                handle_game_events(reaktorvagt_game_take_events(&game));
                run_frame(frame_start);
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
