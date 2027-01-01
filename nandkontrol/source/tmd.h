#ifndef NANDKONTROL_TMD_H
#define NANDKONTROL_TMD_H

#include <stddef.h>
#include <stdint.h>

#define NANDKONTROL_TMD_MAX_CONTENTS 16u

typedef struct {
    uint32_t id;
    uint16_t index;
    uint16_t type;
    uint64_t size;
    uint8_t sha1[20];
} NandTmdContent;

typedef struct {
    uint32_t signature;
    uint32_t signature_block_size;
    uint8_t version;
    uint64_t system_version;
    uint64_t title_id;
    uint32_t title_type;
    uint32_t access_rights;
    uint16_t title_version;
    uint16_t content_count;
    uint16_t boot_index;
    NandTmdContent contents[NANDKONTROL_TMD_MAX_CONTENTS];
} NandTmdView;

int nand_tmd_parse(const uint8_t *data, size_t size, NandTmdView *view);

#endif
