#include <gccore.h>
#include <ogc/ios.h>
#include <ogc/ipc.h>
#include <ogc/lwp_watchdog.h>
#include <ogc/usb.h>

#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "reload.h"

#define USB_DIAG_DEVICES 8u
#define USBV0_GETDEVLIST 12
#define USB_CLASS_ALL 0x00u
#define USB_CLASS_MASS_STORAGE 0x08u
#define START_DELAY_SECONDS 10u
#define RESULT_SECONDS 60u
#define RESTORE_SECONDS 10u
#define FATAL_DELAY_SECONDS 30u

typedef struct {
    s32 result;
    u8 count;
    u16 vid;
    u16 pid;
} UsbDirectResult;

static const char usb_oh0_path[] __attribute__((aligned(32))) = "/dev/usb/oh0";
static const char usb_oh1_path[] __attribute__((aligned(32))) = "/dev/usb/oh1";
static const char usb_ven_path[] __attribute__((aligned(32))) = "/dev/usb/ven";
static const char usb_msc_path[] __attribute__((aligned(32))) = "/dev/usb/msc";
static void *xfb;
static GXRModeObj *rmode;
static int original_version;
static int original_revision;
static int test_version;
static int test_revision;
static int restored_version;
static int restored_revision;
static int reload_result;
static int restore_result;
static int diagnostic_run;
static UsbDirectResult oh0_all;
static UsbDirectResult oh0_mass;
static UsbDirectResult oh1_all;
static UsbDirectResult oh1_mass;
static s32 ven_status;
static s32 msc_status;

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

static void reinitialize_video(void)
{
    VIDEO_Init();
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
}

static int initialize_video(void)
{
    rmode = &TVPal576IntDfScale;
    xfb = MEM_K0_TO_K1(SYS_AllocateFramebuffer(rmode));
    if (xfb == NULL) {
        return 0;
    }
    reinitialize_video();
    return 1;
}

static void wait_seconds(unsigned seconds, unsigned row, const char *label)
{
    u64 started = gettime();
    u64 duration = (u64)seconds * 1000000u;
    unsigned previous = seconds + 1u;

    for (;;) {
        u64 elapsed = diff_usec(started, gettime());
        unsigned remaining = 0u;

        if (elapsed < duration) {
            remaining = (unsigned)((duration - elapsed + 999999u) / 1000000u);
        }
        if (remaining != previous) {
            hud_format(row, "%s %u S", label, remaining);
            previous = remaining;
        }
        if (elapsed >= duration) {
            return;
        }
        VIDEO_WaitVSync();
    }
}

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
    number = USB_DIAG_DEVICES;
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
    result->result = IOS_Ioctlv(fd, USBV0_GETDEVLIST, 2, 2, vectors);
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

static void run_usb_diagnostic(void)
{
    direct_usb_list(usb_oh0_path, USB_CLASS_ALL, &oh0_all);
    direct_usb_list(usb_oh0_path, USB_CLASS_MASS_STORAGE, &oh0_mass);
    direct_usb_list(usb_oh1_path, USB_CLASS_ALL, &oh1_all);
    direct_usb_list(usb_oh1_path, USB_CLASS_MASS_STORAGE, &oh1_mass);
    ven_status = probe_usb_path(usb_ven_path);
    msc_status = probe_usb_path(usb_msc_path);
    diagnostic_run = 1;
}

static int reload_to(int version)
{
    s32 call_result;
    int actual_version;

    VIDEO_SetBlack(TRUE);
    VIDEO_Flush();
    call_result = IOS_ReloadIOS(version);
    reinitialize_video();
    actual_version = IOS_GetVersion();
    return ios249kontrol_reload_result((int)call_result, actual_version, version);
}

static void draw_start(void)
{
    printf("\x1b[2J");
    hud_row(1, "IOS249KONTROL - KUN USB-LAESNING");
    hud_format(2, "START IOS %d REV %d", original_version, original_revision);
    hud_row(3, "INGEN WPAD ELLER CONF");
    hud_row(4, "INGEN NAND- ELLER C IOS-INSTALLATION");
    hud_row(5, "MIDLERTIDIGT IOS-SKIFT STARTER AUTOMATISK");
    hud_row(7, "START OM 10 S");
    hud_row(9, "RESULTAT VISES 60 S");
    hud_row(10, "OPRINDELIG IOS GENDANNES DEREFTER");
    hud_row(12, "INGEN KNAPPER OG INGEN LUN-MONTERING");
}

static void draw_test(void)
{
    printf("\x1b[2J");
    hud_row(1, "IOS249KONTROL - IOS-SKIFT");
    hud_format(2, "START IOS %d REV %d", original_version, original_revision);
    hud_row(4, "IOS_RELOADIOS 249 UDFOERES");
    hud_row(6, "USB KALDES FOERST EFTER VERSIONSKONTROL");
}

static void draw_usb_result(const UsbDirectResult *result, unsigned row, const char *label)
{
    hud_format(row, "%s %d/%u %04X:%04X", label, (int)result->result,
        (unsigned)result->count, (unsigned)result->vid, (unsigned)result->pid);
}

static void draw_result(void)
{
    printf("\x1b[2J");
    hud_row(1, "IOS249KONTROL - RESULTAT");
    hud_format(2, "START IOS %d REV %d", original_version, original_revision);
    hud_format(3, "TEST IOS %d REV %d RELOAD %d", test_version, test_revision,
        reload_result);
    if (diagnostic_run) {
        draw_usb_result(&oh0_all, 4, "OH0 ALL");
        draw_usb_result(&oh0_mass, 5, "OH0 MSC");
        draw_usb_result(&oh1_all, 6, "OH1 ALL");
        draw_usb_result(&oh1_mass, 7, "OH1 MSC");
        hud_format(8, "VEN %d MSC %d", (int)ven_status, (int)msc_status);
    } else {
        hud_row(4, "USB TEST IKKE KOERT");
    }
    hud_row(9, "KUN DIREKTE IOS-LAESNING");
    hud_row(10, "INGEN LUN-MONTERING ELLER FILSKRIVNING");
    hud_row(12, "RESULTAT VISES 60 S");
    hud_row(13, "DETTE ER IKKE ET FUNKTIONSBEVIS");
    hud_row(15, "OPRINDELIG IOS GENDANNES AUTOMATISK");
}

static void draw_restored(void)
{
    printf("\x1b[2J");
    hud_row(1, "IOS249KONTROL - GENDANNET");
    hud_format(2, "AKTIV IOS %d REV %d", restored_version, restored_revision);
    hud_format(3, "FORVENTET IOS %d REV %d", original_version, original_revision);
    hud_format(4, "GENOPRETTELSE %d", restore_result);
    hud_row(6, "VENDT TIL UDGANGSPUNKTET");
    hud_row(8, "GENOPRETTER OM 10 S");
}

static void draw_fatal(void)
{
    printf("\x1b[2J");
    hud_row(1, "KRITISK GENOPRETTELSESFEJL");
    hud_format(2, "FORVENTET IOS %d REV %d", original_version, original_revision);
    hud_format(3, "AKTIV IOS %d REV %d", restored_version, restored_revision);
    hud_format(4, "FEJL %d", restore_result);
    hud_row(6, "GENSTART WII MANUELT");
    hud_row(7, "RETURNER IKKE UNDER FORKERT IOS");
}

int main(void)
{
    if (!initialize_video()) {
        return 1;
    }
    original_version = IOS_GetVersion();
    original_revision = IOS_GetRevision();
    if (original_version < 3 || original_version > 255) {
        hud_row(1, "UKENDT UDGANGSPUNKT FOR IOS");
        wait_seconds(FATAL_DELAY_SECONDS, 3, "AFSLUTTER OM");
        return 1;
    }
    draw_start();
    wait_seconds(START_DELAY_SECONDS, 7, "START OM");
    draw_test();
    reload_result = reload_to(249);
    test_version = IOS_GetVersion();
    test_revision = IOS_GetRevision();
    if (reload_result == 0) {
        run_usb_diagnostic();
    }
    draw_result();
    wait_seconds(RESULT_SECONDS, 12, "RESULTAT VISES");
    restored_version = IOS_GetVersion();
    if (ios249kontrol_restore_needed(original_version, restored_version)) {
        restore_result = reload_to(original_version);
    } else {
        restore_result = 0;
    }
    restored_version = IOS_GetVersion();
    restored_revision = IOS_GetRevision();
    if (restore_result != 0 || restored_version != original_version) {
        draw_fatal();
        for (;;) {
            VIDEO_WaitVSync();
        }
    }
    draw_restored();
    wait_seconds(RESTORE_SECONDS, 8, "GENOPRETTER OM");
    VIDEO_SetBlack(TRUE);
    VIDEO_Flush();
    return reload_result == 0 ? 0 : 1;
}
