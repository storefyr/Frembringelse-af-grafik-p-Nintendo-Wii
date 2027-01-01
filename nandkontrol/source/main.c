#include <gccore.h>
#include <ogc/es.h>
#include <ogc/ios.h>
#include <wiiuse/wpad.h>

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "tmd.h"

#define TMD_CAPACITY 65536u
#define IOS_COUNT 11u
#define TMD_SIZE_ERROR (-1001)
#define STAGE_NONE 0
#define STAGE_SIZE 1
#define STAGE_READ 2
#define STAGE_PARSE 3

static const u32 ios_numbers[IOS_COUNT] = {
    58u, 222u, 223u, 224u, 245u, 246u, 247u, 248u, 249u, 250u, 258u
};
static u8 tmd_data[TMD_CAPACITY] __attribute__((aligned(32)));
static NandTmdView channel_view;
static NandTmdView ios_views[IOS_COUNT];
static int channel_result;
static int channel_stage;
static int ios_results[IOS_COUNT];
static int ios_stages[IOS_COUNT];
static int active_ios_version;
static int active_ios_revision;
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

static int read_title(u64 title_id, NandTmdView *view, int *stage)
{
    u32 size = 0;
    s32 result;

    *stage = STAGE_SIZE;
    result = ES_GetStoredTMDSize(title_id, &size);
    if (result < 0) {
        return result;
    }
    if (size == 0u || size > sizeof(tmd_data)) {
        return TMD_SIZE_ERROR;
    }
    *stage = STAGE_READ;
    memset(tmd_data, 0, sizeof(tmd_data));
    result = ES_GetStoredTMD(title_id, (signed_blob *)tmd_data, size);
    if (result < 0) {
        return result;
    }
    *stage = STAGE_PARSE;
    result = nand_tmd_parse(tmd_data, (size_t)size, view);
    if (result != 0) {
        return result;
    }
    *stage = STAGE_NONE;
    return 0;
}

static void read_all_titles(void)
{
    u32 index;

    channel_result = read_title(0x00010001554e454full, &channel_view, &channel_stage);
    for (index = 0; index < IOS_COUNT; ++index) {
        u64 title_id = 0x0000000100000000ull | ios_numbers[index];

        ios_results[index] = read_title(title_id, &ios_views[index], &ios_stages[index]);
    }
}

static const char *stage_name(int stage)
{
    if (stage == STAGE_SIZE) {
        return "SIZE";
    }
    if (stage == STAGE_READ) {
        return "LAES";
    }
    if (stage == STAGE_PARSE) {
        return "PARSE";
    }
    return "UKENDT";
}

static void print_channel_contents(const NandTmdView *view)
{
    u32 index;
    u32 count = view->content_count;

    if (count > 3u) {
        count = 3u;
    }
    for (index = 0; index < count; ++index) {
        const NandTmdContent *content = &view->contents[index];

        hud_format(5u + index, "%u ID%08X I%u T%04X S%llu", (unsigned)index,
            (unsigned)content->id, (unsigned)content->index, (unsigned)content->type,
            (unsigned long long)content->size);
    }
    if (view->content_count > count) {
        hud_format(8, "... %u FLERE", (unsigned)(view->content_count - count));
    }
}

static void print_summary(void)
{
    u32 index;

    hud_row(1, "NANDKONTROL - SAMLET OVERSIGT");
    hud_format(2, "AKTIV IOS %d REV %d", active_ios_version, active_ios_revision);
    if (channel_result != 0) {
        if (channel_stage == STAGE_PARSE) {
            hud_format(3, "UNEO PARSE %d SIG%08X H%u N%u", channel_result,
                (unsigned)channel_view.signature, (unsigned)channel_view.signature_block_size,
                (unsigned)channel_view.content_count);
        } else {
            hud_format(3, "UNEO FEJL VED %s: %d", stage_name(channel_stage), channel_result);
        }
    } else {
        hud_format(3, "UNEO TITLE %016llX", (unsigned long long)channel_view.title_id);
        hud_format(4, "V%04X N%u B%u",
            (unsigned)channel_view.title_version, (unsigned)channel_view.content_count,
            (unsigned)channel_view.boot_index);
        print_channel_contents(&channel_view);
    }
    hud_row(9, "IOS V=VERSION N=INDHOLD B=BOOT S=FOERSTE STOERRELSE");
    for (index = 0; index < IOS_COUNT; ++index) {
        if (ios_results[index] != 0) {
            if (ios_stages[index] == STAGE_PARSE) {
                hud_format(10u + index, "IOS %3u PARSE %d SIG%08X H%u N%u",
                    (unsigned)ios_numbers[index], ios_results[index],
                    (unsigned)ios_views[index].signature,
                    (unsigned)ios_views[index].signature_block_size,
                    (unsigned)ios_views[index].content_count);
            } else {
                hud_format(10u + index, "IOS %3u %s %d", (unsigned)ios_numbers[index],
                    stage_name(ios_stages[index]), ios_results[index]);
            }
        } else {
            const NandTmdView *view = &ios_views[index];
            unsigned long long first_size = view->content_count > 0u ?
                (unsigned long long)view->contents[0].size : 0ULL;

            hud_format(10u + index, "IOS %3u V%04X N%02u B%02u S%llu",
                (unsigned)ios_numbers[index], (unsigned)view->title_version,
                (unsigned)view->content_count, (unsigned)view->boot_index, first_size);
        }
    }
}

static void draw_page(void)
{
    printf("\x1b[2J");
    print_summary();
    hud_row(22, "HOME: AFSLUT");
    hud_row(23, "KUN LAESNING - INGEN IOS-SKIFT");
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

int main(void)
{
    int running = 1;
    int dirty = 1;
    int wpad_result;
    int es_result;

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
    es_result = __ES_Init();
    if (es_result < 0) {
        hud_format(1, "ES INITIALISERING FEJL: %d", es_result);
    } else {
        active_ios_version = IOS_GetVersion();
        active_ios_revision = IOS_GetRevision();
        hud_row(1, "LAESER TMD VIA ES - KUN LAESNING");
        VIDEO_WaitVSync();
        read_all_titles();
    }
    while (running && SYS_MainLoop()) {
        u32 down;

        WPAD_ScanPads();
        down = WPAD_ButtonsDown(0);
        if (down & WPAD_BUTTON_HOME) {
            running = 0;
        }
        if (dirty) {
            if (es_result < 0) {
                printf("\x1b[2J");
                hud_format(1, "ES INITIALISERING FEJL: %d", es_result);
                hud_row(22, "HOME: AFSLUT");
            } else {
                draw_page();
            }
            dirty = 0;
        }
        VIDEO_WaitVSync();
    }
    if (es_result >= 0) {
        __ES_Close();
    }
    WPAD_Shutdown();
    VIDEO_SetBlack(TRUE);
    VIDEO_Flush();
    return es_result < 0 ? 1 : 0;
}
