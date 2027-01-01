#include <gccore.h>
#include <ogc/es.h>
#include <ogc/ios.h>
#include <sdcard/wiisd_io.h>
#include <fat.h>
#include <wiiuse/wpad.h>

#include <errno.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#define TMD_CAPACITY 65536u
#define TITLE_COUNT 6u
#define MANIFEST_CAPACITY 4096u
#define PATH_CAPACITY 128u
#define DIRECTORY_NAME_CAPACITY 24u
#define DIRECTORY_PATH_CAPACITY 32u
#define TMD_SIZE_ERROR (-1001)
#define SD_START_ERROR (-2000)
#define SD_MOUNT_ERROR (-2001)
#define SD_DIRECTORY_ERROR (-2002)
#define SD_WRITE_ERROR (-3000)

typedef struct {
    const char *name;
    const char *label;
    u64 title_id;
    s32 result;
    u32 size;
} ExportTitle;

static ExportTitle titles[TITLE_COUNT] = {
    { "uneo-00010001554e454f", "UNEO", 0x00010001554e454full, 0, 0u },
    { "ios-0000003a", "IOS58", 0x000000010000003aull, 0, 0u },
    { "ios-000000de", "IOS222", 0x00000001000000deull, 0, 0u },
    { "ios-000000df", "IOS223", 0x00000001000000dfull, 0, 0u },
    { "ios-000000f9", "IOS249", 0x00000001000000f9ull, 0, 0u },
    { "ios-000000fa", "IOS250", 0x00000001000000faull, 0, 0u }
};
static u8 tmd_data[TMD_CAPACITY] __attribute__((aligned(32)));
static char directory_name[DIRECTORY_NAME_CAPACITY];
static char directory_path[DIRECTORY_PATH_CAPACITY];
static char manifest[MANIFEST_CAPACITY];
static size_t manifest_used;
static int active_ios;
static int active_revision;
static int sd_error;
static int manifest_error = SD_WRITE_ERROR;
static void *xfb;
static GXRModeObj *rmode;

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

static int append_manifest(const char *format, ...)
{
    va_list arguments;
    int written;

    if (manifest_used >= sizeof(manifest)) {
        return 0;
    }
    va_start(arguments, format);
    written = vsnprintf(manifest + manifest_used, sizeof(manifest) - manifest_used,
        format, arguments);
    va_end(arguments);
    if (written < 0 || (size_t)written >= sizeof(manifest) - manifest_used) {
        return 0;
    }
    manifest_used += (size_t)written;
    return 1;
}

static int create_export_directory(void)
{
    u32 index;

    for (index = 1u; index < 10000u; ++index) {
        snprintf(directory_name, sizeof(directory_name), "tmdeksport-%04u", (unsigned)index);
        snprintf(directory_path, sizeof(directory_path), "sd:/%s", directory_name);
        if (mkdir(directory_path, 0777) == 0) {
            return 1;
        }
        if (errno != EEXIST) {
            return 0;
        }
    }
    return 0;
}

static int write_new_file(const char *path, const u8 *data, size_t size)
{
    size_t offset = 0u;
    int fd = open(path, O_WRONLY | O_CREAT | O_EXCL, 0666);

    if (fd < 0) {
        return 0;
    }
    while (offset < size) {
        ssize_t written = write(fd, data + offset, size - offset);

        if (written < 0 && errno == EINTR) {
            continue;
        }
        if (written <= 0) {
            close(fd);
            unlink(path);
            return 0;
        }
        offset += (size_t)written;
    }
    if (close(fd) != 0) {
        unlink(path);
        return 0;
    }
    return 1;
}

static void export_title(u32 index)
{
    ExportTitle *title = &titles[index];
    char path[PATH_CAPACITY];
    u32 size = 0u;
    s32 result = ES_GetStoredTMDSize(title->title_id, &size);

    if (result < 0) {
        title->result = result;
        return;
    }
    if (size == 0u || size > sizeof(tmd_data)) {
        title->result = TMD_SIZE_ERROR;
        return;
    }
    memset(tmd_data, 0, sizeof(tmd_data));
    result = ES_GetStoredTMD(title->title_id, (signed_blob *)tmd_data, size);
    if (result < 0) {
        title->result = result;
        return;
    }
    snprintf(path, sizeof(path), "%s/%s.tmd", directory_path, title->name);
    if (!write_new_file(path, tmd_data, size)) {
        title->result = SD_WRITE_ERROR;
        return;
    }
    title->result = 0;
    title->size = size;
}

static void write_manifest(void)
{
    char path[PATH_CAPACITY];
    u32 index;
    u32 complete = 0u;

    manifest_used = 0u;
    if (!append_manifest("format\ttmdeksport-2\n") ||
            !append_manifest("directory\t%s\n", directory_name) ||
            !append_manifest("active_ios\t%d\n", active_ios) ||
            !append_manifest("active_revision\t%d\n", active_revision)) {
        manifest_error = SD_WRITE_ERROR;
        return;
    }
    for (index = 0; index < TITLE_COUNT; ++index) {
        const ExportTitle *title = &titles[index];

        if (title->result == 0) {
            ++complete;
            if (!append_manifest("title\t%s\t%016llX\tOK\t0\t%u\t%s.tmd\n",
                    title->name, (unsigned long long)title->title_id,
                    (unsigned)title->size, title->name)) {
                manifest_error = SD_WRITE_ERROR;
                return;
            }
        } else if (!append_manifest("title\t%s\t%016llX\tFEJL\t%d\t0\t-\n",
                title->name, (unsigned long long)title->title_id,
                (int)title->result)) {
            manifest_error = SD_WRITE_ERROR;
            return;
        }
    }
    if (!append_manifest("complete\t%u/%u\n", (unsigned)complete, TITLE_COUNT)) {
        manifest_error = SD_WRITE_ERROR;
        return;
    }
    snprintf(path, sizeof(path), "%s/RESULTAT.tsv", directory_path);
    manifest_error = write_new_file(path, (const u8 *)manifest, manifest_used) ? 0 : SD_WRITE_ERROR;
}

static void run_export(void)
{
    u32 index;
    int es_result;
    int started = __io_wiisd.startup();

    if (!started) {
        sd_error = SD_START_ERROR;
        return;
    }
    if (!fatMountSimple("sd", &__io_wiisd)) {
        sd_error = SD_MOUNT_ERROR;
        __io_wiisd.shutdown();
        return;
    }
    if (!create_export_directory()) {
        sd_error = SD_DIRECTORY_ERROR;
        fatUnmount("sd");
        __io_wiisd.shutdown();
        return;
    }
    es_result = __ES_Init();
    active_ios = IOS_GetVersion();
    active_revision = IOS_GetRevision();
    if (es_result < 0) {
        for (index = 0; index < TITLE_COUNT; ++index) {
            titles[index].result = es_result;
        }
    } else {
        for (index = 0; index < TITLE_COUNT; ++index) {
            export_title(index);
        }
        __ES_Close();
    }
    write_manifest();
    fatUnmount("sd");
    __io_wiisd.shutdown();
}

static void draw_summary(void)
{
    u32 index;
    u32 complete = 0u;

    printf("\x1b[2J");
    hud_row(1, "TMDEKSPORT - NY SD-MAPPE");
    hud_format(2, "AKTIV IOS %d REV %d", active_ios, active_revision);
    if (sd_error < 0) {
        hud_format(3, "SD FEJL %d", sd_error);
    } else {
        hud_format(3, "MAPPE sd:/%s", directory_name);
    }
    for (index = 0; index < TITLE_COUNT; ++index) {
        if (titles[index].result == 0) {
            ++complete;
            hud_format(4u + index, "%s OK %u B", titles[index].label,
                (unsigned)titles[index].size);
        } else {
            hud_format(4u + index, "%s FEJL %d", titles[index].label,
                (int)titles[index].result);
        }
    }
    hud_format(10, "RESULTAT %u/%u", (unsigned)complete, TITLE_COUNT);
    if (manifest_error == 0) {
        hud_row(11, "MANIFEST OK");
    } else {
        hud_format(11, "MANIFEST FEJL %d", manifest_error);
    }
    hud_row(13, "SD SKRIVES - NAND UENDRET");
    hud_row(22, "HOME: AFSLUT");
    hud_row(23, "INGEN IOS-SKIFT");
}

static int initialize_video(void)
{
    VIDEO_Init();
    rmode = &TVPal576IntDfScale;
    xfb = MEM_K0_TO_K1(SYS_AllocateFramebuffer(rmode));
    if (xfb == NULL) {
        return 0;
    }
    console_init(xfb, 0, 0, rmode->fbWidth, rmode->xfbHeight,
        rmode->fbWidth * VI_DISPLAY_PIX_SZ);
    VIDEO_Configure(rmode);
    VIDEO_SetNextFramebuffer(xfb);
    VIDEO_SetBlack(FALSE);
    VIDEO_Flush();
    VIDEO_WaitVSync();
    if (rmode->viTVMode & VI_NON_INTERLACE) {
        VIDEO_WaitVSync();
    }
    return 1;
}

static int export_failed(void)
{
    u32 index;

    for (index = 0; index < TITLE_COUNT; ++index) {
        if (titles[index].result < 0) {
            return 1;
        }
    }
    return 0;
}

int main(void)
{
    int running = 1;
    int wpad_result;

    if (!initialize_video()) {
        return 1;
    }
    wpad_result = WPAD_Init();
    if (wpad_result != 0) {
        hud_format(1, "WPAD FEJL: %d", wpad_result);
        VIDEO_WaitVSync();
        return 1;
    }
    WPAD_SetDataFormat(0, WPAD_FMT_BTNS);
    active_ios = IOS_GetVersion();
    active_revision = IOS_GetRevision();
    run_export();
    draw_summary();
    while (running && SYS_MainLoop()) {
        WPAD_ScanPads();
        if (WPAD_ButtonsDown(0) & WPAD_BUTTON_HOME) {
            running = 0;
        }
        VIDEO_WaitVSync();
    }
    WPAD_Shutdown();
    VIDEO_SetBlack(TRUE);
    VIDEO_Flush();
    return sd_error < 0 || manifest_error < 0 || export_failed() ? 1 : 0;
}
