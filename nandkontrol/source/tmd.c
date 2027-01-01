#include "tmd.h"

#include <string.h>

static uint16_t read_u16(const uint8_t *data)
{
    return (uint16_t)((uint16_t)data[0] << 8 | data[1]);
}

static uint32_t read_u32(const uint8_t *data)
{
    return (uint32_t)data[0] << 24 | (uint32_t)data[1] << 16 |
        (uint32_t)data[2] << 8 | data[3];
}

static uint64_t read_u64(const uint8_t *data)
{
    return (uint64_t)read_u32(data) << 32 | read_u32(data + 4);
}

int nand_tmd_parse(const uint8_t *data, size_t size, NandTmdView *view)
{
    size_t base;
    size_t contents;
    uint32_t signature;
    size_t signature_block_size;
    uint16_t count;
    uint16_t index;

    if (view == NULL) {
        return NAND_TMD_ERROR_ARGUMENT;
    }
    memset(view, 0, sizeof(*view));
    if (data == NULL) {
        return NAND_TMD_ERROR_ARGUMENT;
    }
    if (size < 4u) {
        return NAND_TMD_ERROR_HEADER;
    }
    signature = read_u32(data);
    view->signature = signature;
    if (signature == 0x10000u) {
        signature_block_size = 4u + 512u + 60u;
    } else if (signature == 0x10001u) {
        signature_block_size = 4u + 256u + 60u;
    } else if (signature == 0x10002u) {
        signature_block_size = 4u + 60u + 64u;
    } else {
        return NAND_TMD_ERROR_SIGNATURE;
    }
    base = signature_block_size;
    view->signature_block_size = (uint32_t)base;
    if (base > size || size - base < 0xa4u) {
        return NAND_TMD_ERROR_HEADER;
    }
    contents = base + 0xa4u;
    count = read_u16(data + base + 0x9eu);
    view->content_count = count;
    if (count > NANDKONTROL_TMD_MAX_CONTENTS) {
        return NAND_TMD_ERROR_COUNT;
    }
    if ((size_t)count > (size - contents) / 36u) {
        return NAND_TMD_ERROR_CONTENT;
    }
    view->version = data[base + 0x40u];
    view->system_version = read_u64(data + base + 0x44u);
    view->title_id = read_u64(data + base + 0x4cu);
    view->title_type = read_u32(data + base + 0x54u);
    view->access_rights = read_u32(data + base + 0x98u);
    view->title_version = read_u16(data + base + 0x9cu);
    view->boot_index = read_u16(data + base + 0xa0u);
    for (index = 0; index < count; ++index) {
        const uint8_t *record = data + contents + (size_t)index * 36u;
        NandTmdContent *content;

        if (index >= NANDKONTROL_TMD_STORED_CONTENTS) {
            continue;
        }
        content = &view->contents[index];
        content->id = read_u32(record);
        content->index = read_u16(record + 4);
        content->type = read_u16(record + 6);
        content->size = read_u64(record + 8);
        memcpy(content->sha1, record + 16, sizeof(content->sha1));
    }
    return 0;
}
