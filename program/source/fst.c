#include "fst.h"

#include <string.h>

typedef struct {
    uint8_t type;
    uint32_t name_offset;
    uint32_t value;
    uint32_t size;
} FstEntry;

static unsigned failure_line;

static int fail(unsigned line)
{
    failure_line = line;
    return 0;
}

unsigned fst_error_line(void)
{
    return failure_line;
}

static uint32_t read_u32(const uint8_t *data)
{
    return ((uint32_t)data[0] << 24) |
        ((uint32_t)data[1] << 16) |
        ((uint32_t)data[2] << 8) |
        (uint32_t)data[3];
}

static int read_entry(const FstView *view, uint32_t index, FstEntry *entry)
{
    const uint8_t *data;

    if (index >= view->entry_count) {
        return fail(__LINE__);
    }
    data = view->data + (size_t)index * 12u;
    entry->type = data[0];
    entry->name_offset = ((uint32_t)data[1] << 16) |
        ((uint32_t)data[2] << 8) |
        (uint32_t)data[3];
    entry->value = read_u32(data + 4);
    entry->size = read_u32(data + 8);
    return entry->type <= 1u;
}

static const char *entry_name(const FstView *view, const FstEntry *entry)
{
    size_t offset = view->strings_offset + entry->name_offset;

    if (offset >= view->size) {
        return NULL;
    }
    return (const char *)view->data + offset;
}

static int validate_directory(const FstView *view, uint32_t index, uint32_t parent, unsigned depth)
{
    FstEntry directory;
    uint32_t cursor;

    if (depth > 64u || !read_entry(view, index, &directory) || directory.type != 1u) {
        return fail(__LINE__);
    }
    if (directory.value != parent || directory.size <= index || directory.size > view->entry_count) {
        return fail(__LINE__);
    }
    cursor = index + 1u;
    while (cursor < directory.size) {
        FstEntry child;

        if (!read_entry(view, cursor, &child)) {
            return fail(__LINE__);
        }
        if (child.type == 1u) {
            if (child.size > directory.size || !validate_directory(view, cursor, index, depth + 1u)) {
                return fail(__LINE__);
            }
            cursor = child.size;
        } else {
            cursor++;
        }
    }
    if (cursor != directory.size) {
        return fail(__LINE__);
    }
    return 1;
}

int fst_view_init(FstView *view, const void *data, size_t size)
{
    FstView parsed;
    FstEntry root;
    uint64_t entries_size;
    uint32_t index;

    failure_line = 0;
    if (view == NULL) {
        return fail(__LINE__);
    }
    memset(view, 0, sizeof(*view));
    if (data == NULL || size < 13u) {
        return fail(__LINE__);
    }
    parsed.data = (const uint8_t *)data;
    parsed.size = size;
    parsed.entry_count = 1;
    parsed.strings_offset = 0;
    if (!read_entry(&parsed, 0, &root)) {
        return fail(__LINE__);
    }
    if (root.type != 1u || root.name_offset != 0u || root.value != 0u || root.size == 0u) {
        return fail(__LINE__);
    }
    entries_size = (uint64_t)root.size * 12u;
    if (entries_size >= size) {
        return fail(__LINE__);
    }
    parsed.entry_count = root.size;
    parsed.strings_offset = (size_t)entries_size;
    for (index = 0; index < parsed.entry_count; index++) {
        FstEntry entry;
        const char *name;
        size_t name_offset;
        size_t remaining;

        if (!read_entry(&parsed, index, &entry)) {
            return fail(__LINE__);
        }
        name_offset = parsed.strings_offset + entry.name_offset;
        if (name_offset >= parsed.size) {
            return fail(__LINE__);
        }
        name = (const char *)parsed.data + name_offset;
        remaining = parsed.size - name_offset;
        if (memchr(name, '\0', remaining) == NULL) {
            return fail(__LINE__);
        }
        if (index != 0u && name[0] == '\0') {
            return fail(__LINE__);
        }
    }
    if (!validate_directory(&parsed, 0, 0, 0)) {
        return fail(__LINE__);
    }
    *view = parsed;
    return 1;
}

static int name_equals(const char *name, const char *component, size_t length)
{
    return strlen(name) == length && memcmp(name, component, length) == 0;
}

int fst_find(const FstView *view, const char *path, uint32_t *offset_shifted, uint32_t *file_size)
{
    const char *component;
    uint32_t directory_index = 0;
    size_t path_length;

    if (view == NULL || view->entry_count == 0u || path == NULL || offset_shifted == NULL || file_size == NULL) {
        return fail(__LINE__);
    }
    path_length = strlen(path);
    if (path_length == 0u || path_length >= 1024u || path[0] == '/' || path[path_length - 1u] == '/') {
        return fail(__LINE__);
    }
    component = path;
    for (;;) {
        const char *slash = strchr(component, '/');
        size_t length = slash == NULL ? strlen(component) : (size_t)(slash - component);
        FstEntry directory;
        uint32_t cursor;
        int matched = 0;

        if (length == 0u || length >= 256u ||
            (length == 1u && component[0] == '.') ||
            (length == 2u && component[0] == '.' && component[1] == '.')) {
            return fail(__LINE__);
        }
        if (!read_entry(view, directory_index, &directory) || directory.type != 1u) {
            return fail(__LINE__);
        }
        cursor = directory_index + 1u;
        while (cursor < directory.size) {
            FstEntry child;
            const char *name;

            if (!read_entry(view, cursor, &child)) {
                return fail(__LINE__);
            }
            name = entry_name(view, &child);
            if (name == NULL) {
                return fail(__LINE__);
            }
            if (name_equals(name, component, length)) {
                if (slash == NULL) {
                    if (child.type != 0u) {
                        return fail(__LINE__);
                    }
                    *offset_shifted = child.value;
                    *file_size = child.size;
                    return 1;
                }
                if (child.type != 1u) {
                    return fail(__LINE__);
                }
                directory_index = cursor;
                matched = 1;
                break;
            }
            cursor = child.type == 1u ? child.size : cursor + 1u;
        }
        if (slash == NULL) {
            return fail(__LINE__);
        }
        if (!matched) {
            return fail(__LINE__);
        }
        component = slash + 1;
    }
}
