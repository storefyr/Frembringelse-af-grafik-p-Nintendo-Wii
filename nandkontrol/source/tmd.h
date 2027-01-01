#ifndef NANDKONTROL_TMD_H
#define NANDKONTROL_TMD_H

#include <stddef.h>
#include <stdint.h>

#define NANDKONTROL_TMD_MAX_CONTENTS 512u
#define NANDKONTROL_TMD_STORED_CONTENTS 16u
#define NAND_TMD_ERROR_ARGUMENT (-2001)
#define NAND_TMD_ERROR_SIGNATURE (-2002)
#define NAND_TMD_ERROR_HEADER (-2003)
#define NAND_TMD_ERROR_COUNT (-2004)
#define NAND_TMD_ERROR_CONTENT (-2005)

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
    NandTmdContent contents[NANDKONTROL_TMD_STORED_CONTENTS];
} NandTmdView;

int nand_tmd_parse(const uint8_t *data, size_t size, NandTmdView *view);

#endif
