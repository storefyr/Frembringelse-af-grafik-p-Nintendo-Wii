#include <gccore.h>
#include <ogc/es.h>
#include <wiiuse/wpad.h>

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "tmd.h"

#define TMD_CAPACITY 65536u
#define PAGE_COUNT 4u
#define IOS_COUNT 11u
#define IOS_58_INDEX 0u
#define IOS_249_INDEX 8u
#define TMD_SIZE_ERROR (-1001)
#define TMD_PARSE_ERROR (-1000)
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
static u64 active_title_id;
static int active_title_result;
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
    if (nand_tmd_parse(tmd_data, (size_t)size, view) != 0) {
        return TMD_PARSE_ERROR;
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

static void print_contents(const NandTmdView *view)
{
    u32 index;
    u32 count = view->content_count;

    if (count > 8u) {
        count = 8u;
    }
    for (index = 0; index < count; ++index) {
        const NandTmdContent *content = &view->contents[index];

        hud_format(5u + index, "%u ID%08X I%u T%04X S%llu", (unsigned)index,
            (unsigned)content->id, (unsigned)content->index, (unsigned)content->type,
            (unsigned long long)content->size);
    }
    if (view->content_count > count) {
        hud_format(5u + count, "... %u FLERE", (unsigned)(view->content_count - count));
    }
}

static void print_channel(void)
{
    hud_row(1, "NANDKONTROL - UNEO KANAL");
    if (channel_result != 0) {
        hud_format(3, "FEJL VED %s: %d", stage_name(channel_stage), channel_result);
    } else {
        hud_format(2, "TITLE %016llX", (unsigned long long)channel_view.title_id);
        hud_format(3, "V%04X N%u B%u",
            (unsigned)channel_view.title_version, (unsigned)channel_view.content_count,
            (unsigned)channel_view.boot_index);
        print_contents(&channel_view);
    }
}

static void print_ios_summary(void)
{
    u32 index;

    hud_row(1, "NANDKONTROL - IOS OVERSIGT");
    hud_row(2, "V=VERSION N=INDHOLD B=BOOT S=FOERSTE STOERRELSE");
    for (index = 0; index < IOS_COUNT; ++index) {
        if (ios_results[index] != 0) {
            hud_format(3u + index, "IOS %3u %s %d", (unsigned)ios_numbers[index],
                stage_name(ios_stages[index]), ios_results[index]);
        } else {
            const NandTmdView *view = &ios_views[index];
            unsigned long long first_size = view->content_count > 0u ?
                (unsigned long long)view->contents[0].size : 0ULL;

            hud_format(3u + index, "IOS %3u V%04X N%02u B%02u S%llu",
                (unsigned)ios_numbers[index], (unsigned)view->title_version,
                (unsigned)view->content_count, (unsigned)view->boot_index, first_size);
        }
    }
}

static void print_ios_detail(u32 index)
{
    const NandTmdView *view = &ios_views[index];

    hud_format(1, "NANDKONTROL - IOS %u DETALJER", (unsigned)ios_numbers[index]);
    if (ios_results[index] != 0) {
        hud_format(3, "FEJL VED %s: %d", stage_name(ios_stages[index]), ios_results[index]);
    } else {
        hud_format(2, "TITLE %016llX", (unsigned long long)view->title_id);
        hud_format(3, "V%04X N%u B%u", (unsigned)view->title_version,
            (unsigned)view->content_count, (unsigned)view->boot_index);
        print_contents(view);
    }
}

static void draw_page(u32 page)
{
    printf("\x1b[2J");
    if (page == 0u) {
        print_channel();
    } else if (page == 1u) {
        print_ios_summary();
    } else if (page == 2u) {
        print_ios_detail(IOS_249_INDEX);
    } else {
        print_ios_detail(IOS_58_INDEX);
    }
    if (active_title_result < 0) {
        hud_format(19, "AKTIV TITLE FEJL: %d", active_title_result);
    } else {
        hud_format(19, "AKTIV TITLE %016llX", (unsigned long long)active_title_id);
    }
    hud_format(20, "SIDE %u/%u", (unsigned)page + 1u, PAGE_COUNT);
    hud_row(22, "A: NAESTE SIDE  HOME: AFSLUT");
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
    u32 page = 0u;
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
        active_title_result = ES_GetTitleID(&active_title_id);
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
        } else if ((down & WPAD_BUTTON_A) && es_result >= 0) {
            page = (page + 1u) % PAGE_COUNT;
            dirty = 1;
        }
        if (dirty) {
            if (es_result < 0) {
                printf("\x1b[2J");
                hud_format(1, "ES INITIALISERING FEJL: %d", es_result);
                hud_row(22, "HOME: AFSLUT");
            } else {
                draw_page(page);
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
