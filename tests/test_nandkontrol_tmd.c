#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "tmd.h"

#define CHECK(condition) do { if (!(condition)) { \
    printf("Fejl linje %d: %s\n", __LINE__, #condition); return 1; \
} } while (0)

static void write_u16(uint8_t *data, uint16_t value)
{
    data[0] = (uint8_t)(value >> 8);
    data[1] = (uint8_t)value;
}

static void write_u32(uint8_t *data, uint32_t value)
{
    data[0] = (uint8_t)(value >> 24);
    data[1] = (uint8_t)(value >> 16);
    data[2] = (uint8_t)(value >> 8);
    data[3] = (uint8_t)value;
}

static void write_u64(uint8_t *data, uint64_t value)
{
    write_u32(data, (uint32_t)(value >> 32));
    write_u32(data + 4, (uint32_t)value);
}

static size_t signature_block_size(uint32_t signature)
{
    if (signature == 0x10000u) {
        return 4u + 512u + 60u;
    }
    if (signature == 0x10001u) {
        return 4u + 256u + 60u;
    }
    return 4u + 60u + 64u;
}

static size_t make_tmd(uint8_t *data, size_t capacity, uint32_t signature, uint16_t count)
{
    size_t base = signature_block_size(signature);
    size_t contents = base + 0xa4u;
    size_t size = contents + (size_t)count * 36u;
    uint16_t index;

    memset(data, 0, capacity);
    write_u32(data, signature);
    data[base + 0x40u] = 7u;
    write_u64(data + base + 0x44u, 0x10000003au);
    write_u64(data + base + 0x4cu, 0x00010001554e454full);
    write_u32(data + base + 0x54u, 0x12345678u);
    write_u32(data + base + 0x98u, 0x9abcdeF0u);
    write_u16(data + base + 0x9cu, 512u);
    write_u16(data + base + 0x9eu, count);
    write_u16(data + base + 0xa0u, 1u);
    for (index = 0; index < count; ++index) {
        uint8_t *record = data + contents + (size_t)index * 36u;
        uint8_t digit;

        write_u32(record, index);
        write_u16(record + 4, index);
        write_u16(record + 6, 1u);
        write_u64(record + 8, 1000u + index);
        for (digit = 0; digit < 20u; ++digit) {
            record[16u + digit] = (uint8_t)(index * 20u + digit);
        }
    }
    return size;
}

static int test_rsa2048(void)
{
    uint8_t data[2048];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10001u, 3u);

    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.version == 7u);
    CHECK(view.system_version == 0x10000003au);
    CHECK(view.title_id == 0x00010001554e454full);
    CHECK(view.title_type == 0x12345678u);
    CHECK(view.access_rights == 0x9abcdeF0u);
    CHECK(view.title_version == 512u);
    CHECK(view.content_count == 3u);
    CHECK(view.boot_index == 1u);
    CHECK(view.contents[2].id == 2u);
    CHECK(view.contents[2].index == 2u);
    CHECK(view.contents[2].type == 1u);
    CHECK(view.contents[2].size == 1002u);
    CHECK(view.contents[2].sha1[0] == 40u);
    CHECK(view.contents[2].sha1[19] == 59u);
    return 0;
}

static int test_rsa4096(void)
{
    uint8_t data[2048];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10000u, 1u);

    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.title_version == 512u);
    CHECK(view.content_count == 1u);
    CHECK(view.contents[0].size == 1000u);
    return 0;
}

static int test_ecdsa(void)
{
    uint8_t data[1024];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10002u, 3u);
    size_t base = 0x80u;
    uint8_t *first_content = data + base + 0xa4u;

    write_u16(data + base + 0x9cu, 0xff00u);
    write_u16(data + base + 0xa0u, 2u);
    write_u64(first_content + 8u, 64u);
    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.signature == 0x10002u);
    CHECK(view.signature_block_size == 0x80u);
    CHECK(view.title_id == 0x00010001554e454full);
    CHECK(view.title_version == 0xff00u);
    CHECK(view.content_count == 3u);
    CHECK(view.boot_index == 2u);
    CHECK(view.contents[0].size == 64u);
    return 0;
}

static int test_signature_offsets(void)
{
    uint8_t data[2048];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10000u, 1u);

    CHECK(size == 0x240u + 0xa4u + 36u);
    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.signature_block_size == 0x240u);
    size = make_tmd(data, sizeof(data), 0x10001u, 1u);
    CHECK(size == 0x140u + 0xa4u + 36u);
    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.signature_block_size == 0x140u);
    size = make_tmd(data, sizeof(data), 0x10002u, 1u);
    CHECK(size == 0x80u + 0xa4u + 36u);
    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.signature_block_size == 0x80u);
    return 0;
}

static int test_seventeen_contents(void)
{
    uint8_t data[2048];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10001u, 17u);

    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.content_count == 17u);
    CHECK(view.contents[15].id == 15u);
    CHECK(view.contents[15].size == 1015u);
    return 0;
}

static int test_512_contents(void)
{
    uint8_t data[20000];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10001u, 512u);

    CHECK(size == 0x140u + 0xa4u + 512u * 36u);
    CHECK(nand_tmd_parse(data, size, &view) == 0);
    CHECK(view.content_count == 512u);
    CHECK(view.contents[15].id == 15u);
    CHECK(view.contents[15].size == 1015u);
    return 0;
}

static int test_unknown_signature(void)
{
    uint8_t data[2048];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10001u, 1u);

    write_u32(data, 0x12345678u);
    CHECK(nand_tmd_parse(data, size, &view) == NAND_TMD_ERROR_SIGNATURE);
    return 0;
}

static int test_short_header(void)
{
    uint8_t data[2048];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10001u, 1u);

    CHECK(nand_tmd_parse(data, 0x1e3u, &view) == NAND_TMD_ERROR_HEADER);
    CHECK(nand_tmd_parse(data, size, NULL) == NAND_TMD_ERROR_ARGUMENT);
    CHECK(nand_tmd_parse(NULL, size, &view) == NAND_TMD_ERROR_ARGUMENT);
    return 0;
}

static int test_too_many_contents(void)
{
    uint8_t data[4096];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10001u, 1u);
    size_t base = 4u + 256u + 60u;

    write_u16(data + base + 0x9eu, NANDKONTROL_TMD_MAX_CONTENTS + 1u);
    CHECK(nand_tmd_parse(data, size, &view) == NAND_TMD_ERROR_COUNT);
    return 0;
}

static int test_truncated_content(void)
{
    uint8_t data[2048];
    NandTmdView view;
    size_t size = make_tmd(data, sizeof(data), 0x10001u, 1u);

    CHECK(nand_tmd_parse(data, size - 1u, &view) == NAND_TMD_ERROR_CONTENT);
    return 0;
}

int main(void)
{
    CHECK(test_rsa2048() == 0);
    CHECK(test_rsa4096() == 0);
    CHECK(test_ecdsa() == 0);
    CHECK(test_signature_offsets() == 0);
    CHECK(test_seventeen_contents() == 0);
    CHECK(test_512_contents() == 0);
    CHECK(test_unknown_signature() == 0);
    CHECK(test_short_header() == 0);
    CHECK(test_too_many_contents() == 0);
    CHECK(test_truncated_content() == 0);
    puts("NANDTMDtests: 10 tilfaelde OK");
    return 0;
}
