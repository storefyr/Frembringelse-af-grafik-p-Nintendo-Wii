#include <gccore.h>
#include <ogc/isfs.h>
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
#define TMD_PARSE_ERROR (-1000)

static const u32 ios_numbers[IOS_COUNT] = {
    58u, 222u, 223u, 224u, 245u, 246u, 247u, 248u, 249u, 250u, 258u
};
static u8 tmd_data[TMD_CAPACITY] __attribute__((aligned(32)));
static NandTmdView channel_view;
static NandTmdView ios_views[IOS_COUNT];
static int channel_result;
static int ios_results[IOS_COUNT];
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

static int read_title(const char *path, NandTmdView *view)
{
    s32 fd = ISFS_Open(path, ISFS_OPEN_READ);
    s32 result;
    s32 close_result;

    if (fd < 0) {
        return fd;
    }
    memset(tmd_data, 0, sizeof(tmd_data));
    result = ISFS_Read(fd, tmd_data, sizeof(tmd_data));
    close_result = ISFS_Close(fd);
    if (result < 0) {
        return result;
    }
    if (close_result < 0) {
        return close_result;
    }
    if (nand_tmd_parse(tmd_data, (size_t)result, view) != 0) {
        return TMD_PARSE_ERROR;
    }
    return 0;
}

static void read_all_titles(void)
{
    char path[128];
    u32 index;

    channel_result = read_title("/title/00010001/554e454f/content/title.tmd", &channel_view);
    for (index = 0; index < IOS_COUNT; ++index) {
        snprintf(path, sizeof(path), "/title/00000001/%08x/content/title.tmd",
            (unsigned)ios_numbers[index]);
        ios_results[index] = read_title(path, &ios_views[index]);
    }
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
        hud_format(3, "KAN IKKE LAESES: %d", channel_result);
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
            hud_format(3u + index, "IOS %3u FEJL %d", (unsigned)ios_numbers[index],
                ios_results[index]);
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
        hud_format(3, "KAN IKKE LAESES: %d", ios_results[index]);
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
    int isfs_result;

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
    isfs_result = ISFS_Initialize();
    if (isfs_result < 0) {
        hud_format(1, "ISFS INITIALISERING FEJL: %d", isfs_result);
    } else {
        hud_row(1, "LAESER NAND - KUN LAESNING");
        VIDEO_WaitVSync();
        read_all_titles();
    }
    while (running && SYS_MainLoop()) {
        u32 down;

        WPAD_ScanPads();
        down = WPAD_ButtonsDown(0);
        if (down & WPAD_BUTTON_HOME) {
            running = 0;
        } else if ((down & WPAD_BUTTON_A) && isfs_result >= 0) {
            page = (page + 1u) % PAGE_COUNT;
            dirty = 1;
        }
        if (dirty) {
            if (isfs_result < 0) {
                printf("\x1b[2J");
                hud_format(1, "ISFS INITIALISERING FEJL: %d", isfs_result);
                hud_row(22, "HOME: AFSLUT");
            } else {
                draw_page(page);
            }
            dirty = 0;
        }
        VIDEO_WaitVSync();
    }
    if (isfs_result >= 0) {
        ISFS_Deinitialize();
    }
    WPAD_Shutdown();
    VIDEO_SetBlack(TRUE);
    VIDEO_Flush();
    return isfs_result < 0 ? 1 : 0;
}
