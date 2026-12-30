#ifndef STOPPORT_FST_H
#define STOPPORT_FST_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    const uint8_t *data;
    size_t size;
    uint32_t entry_count;
    size_t strings_offset;
} FstView;

int fst_view_init(FstView *view, const void *data, size_t size);
unsigned fst_error_line(void);
int fst_find(const FstView *view, const char *path, uint32_t *offset_shifted, uint32_t *file_size);

#endif
