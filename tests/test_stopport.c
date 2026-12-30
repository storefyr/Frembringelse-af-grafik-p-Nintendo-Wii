#include "data.h"
#include "fst.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { \
    if (!(condition)) { \
        fprintf(stderr, "stopport-test fejlede ved linje %d\n", __LINE__); \
        return 1; \
    } \
} while (0)

static void put_u32(uint8_t *data, uint32_t value)
{
    data[0] = (uint8_t)(value >> 24);
    data[1] = (uint8_t)(value >> 16);
    data[2] = (uint8_t)(value >> 8);
    data[3] = (uint8_t)value;
}

static void put_entry(uint8_t *data, uint32_t index, uint8_t type, uint32_t name,
    uint32_t value, uint32_t size)
{
    uint8_t *entry = data + index * 12u;

    entry[0] = type;
    entry[1] = (uint8_t)(name >> 16);
    entry[2] = (uint8_t)(name >> 8);
    entry[3] = (uint8_t)name;
    put_u32(entry + 4, value);
    put_u32(entry + 8, size);
}

static size_t add_string(char *strings, size_t offset, const char *value)
{
    size_t length = strlen(value) + 1u;

    memcpy(strings + offset, value, length);
    return offset + length;
}

static size_t make_fst(uint8_t *data)
{
    char strings[256] = {0};
    size_t strings_size = 0;
    uint32_t level_name;
    uint32_t graphics_name;
    uint32_t audio_name;
    uint32_t root_name;

    strings_size = add_string(strings, strings_size, "stopport");
    level_name = (uint32_t)strings_size;
    strings_size = add_string(strings, strings_size, "level.bin");
    graphics_name = (uint32_t)strings_size;
    strings_size = add_string(strings, strings_size, "graphics.bin");
    audio_name = (uint32_t)strings_size;
    strings_size = add_string(strings, strings_size, "audio.bin");
    root_name = (uint32_t)strings_size;
    strings_size = add_string(strings, strings_size, "root.txt");
    memset(data, 0, 512u);
    put_entry(data, 0, 1, 0, 0, 6);
    put_entry(data, 1, 1, 0, 0, 5);
    put_entry(data, 2, 0, level_name, 0x1234, 568);
    put_entry(data, 3, 0, graphics_name, 0x2345, 80);
    put_entry(data, 4, 0, audio_name, 0x3456, 153632);
    put_entry(data, 5, 0, root_name, 0x4567, 1);
    memcpy(data + 72, strings, strings_size);
    return 72u + strings_size;
}

static int test_fst(void)
{
    uint8_t data[512];
    uint8_t malformed[512];
    size_t size = make_fst(data);
    FstView view;
    uint32_t offset = 0;
    uint32_t file_size = 0;

    CHECK(fst_view_init(&view, data, size));
    CHECK(fst_error_line() == 0u);
    CHECK(view.entry_count == 6u && view.strings_offset == 72u);
    CHECK(fst_find(&view, "stopport/level.bin", &offset, &file_size));
    CHECK(offset == 0x1234u && file_size == 568u);
    CHECK(fst_find(&view, "stopport/graphics.bin", &offset, &file_size));
    CHECK(offset == 0x2345u && file_size == 80u);
    CHECK(fst_find(&view, "stopport/audio.bin", &offset, &file_size));
    CHECK(offset == 0x3456u && file_size == 153632u);
    CHECK(fst_find(&view, "root.txt", &offset, &file_size));
    CHECK(offset == 0x4567u && file_size == 1u);
    CHECK(!fst_find(&view, "stopport/mangler.bin", &offset, &file_size));
    CHECK(!fst_find(&view, "stopport", &offset, &file_size));
    CHECK(!fst_find(&view, "stopport/../root.txt", &offset, &file_size));
    CHECK(!fst_find(&view, "/stopport/level.bin", &offset, &file_size));
    CHECK(!fst_find(&view, "stopport//level.bin", &offset, &file_size));
    CHECK(!fst_find(&view, "", &offset, &file_size));
    memset(data, 0, 512u);
    put_entry(data, 0, 1, 0, 0, 2);
    put_entry(data, 1, 0, 0, 0x1234, 1);
    memcpy(data + 24, "root.txt", 9);
    CHECK(fst_view_init(&view, data, 33));
    CHECK(fst_find(&view, "root.txt", &offset, &file_size));
    CHECK(offset == 0x1234u && file_size == 1u);
    size = make_fst(data);
    CHECK(fst_view_init(&view, data, size));
    CHECK(!fst_view_init(&view, data, 12));
    CHECK(fst_error_line() != 0u);
    CHECK(!fst_find(&view, "root.txt", &offset, &file_size));

    memcpy(malformed, data, size);
    put_entry(malformed, 0, 1, 0, 0, 7);
    CHECK(!fst_view_init(&view, malformed, size));
    memcpy(malformed, data, size);
    put_entry(malformed, 1, 1, 1, 1, 5);
    CHECK(!fst_view_init(&view, malformed, size));
    memcpy(malformed, data, size);
    put_entry(malformed, 1, 1, 1, 0, 7);
    CHECK(!fst_view_init(&view, malformed, size));
    memcpy(malformed, data, size);
    put_entry(malformed, 2, 0, 0xffffffu, 0x1234, 568);
    CHECK(!fst_view_init(&view, malformed, size));
    memcpy(malformed, data, size);
    memset(malformed + 72, 'x', size - 72u);
    CHECK(!fst_view_init(&view, malformed, size));
    return 0;
}

static uint8_t *read_file(const char *path, size_t *size)
{
    FILE *file = fopen(path, "rb");
    uint8_t *data;
    long length;

    if (file == NULL) {
        return NULL;
    }
    if (fseek(file, 0, SEEK_END) != 0 || (length = ftell(file)) < 0 || fseek(file, 0, SEEK_SET) != 0) {
        fclose(file);
        return NULL;
    }
    data = (uint8_t *)malloc((size_t)length);
    if (data == NULL || fread(data, 1, (size_t)length, file) != (size_t)length) {
        free(data);
        fclose(file);
        return NULL;
    }
    fclose(file);
    *size = (size_t)length;
    return data;
}

static int test_data(const char *level_path, const char *graphics_path, const char *audio_path)
{
    uint8_t *level_data;
    uint8_t *graphics_data;
    uint8_t *audio_data;
    size_t level_size;
    size_t graphics_size;
    size_t audio_size;
    StopLevel level;
    StopGraphics graphics;
    StopAudio audio;

    level_data = read_file(level_path, &level_size);
    graphics_data = read_file(graphics_path, &graphics_size);
    audio_data = read_file(audio_path, &audio_size);
    CHECK(level_data != NULL && graphics_data != NULL && audio_data != NULL);
    CHECK(stop_level_parse(&level, level_data, level_size));
    CHECK(level.obstacle_count == 8u);
    CHECK(level.players[0].x == -3.0f && level.players[2].x == 3.0f);
    CHECK(level.enemies[11].z == 5.0f);
    CHECK(!stop_level_parse(&level, level_data, level_size - 1u));
    level_data[0] = 'X';
    CHECK(!stop_level_parse(&level, level_data, level_size));
    level_data[0] = 'S';

    CHECK(graphics_size == 80u);
    CHECK(stop_graphics_parse(&graphics, graphics_data, graphics_size));
    CHECK(graphics.players[0].b == 250u && graphics.enemy.r == 220u);
    CHECK(graphics.particle.size == 0.05f);
    CHECK(!stop_graphics_parse(&graphics, graphics_data, graphics_size - 1u));

    CHECK(audio_size == 153632u && audio_size % 32u == 0u);
    CHECK(stop_audio_parse(&audio, audio_data, audio_size));
    CHECK(audio.voice_count == 16u && audio.sample_rate == 48000u);
    CHECK(audio.samples_per_voice == 4800u && audio.voice_stride == 9600u);
    CHECK(audio.samples_size == 153600u && audio.samples == audio_data + 32);
    CHECK(audio.samples[0] == 0x02u && audio.samples[1] == 0xbcu);
    CHECK(!stop_audio_parse(&audio, audio_data, audio_size - 1u));
    put_u32(audio_data + 8, 15);
    CHECK(!stop_audio_parse(&audio, audio_data, audio_size));
    put_u32(audio_data + 8, 16);
    put_u32(audio_data + 16, 0xffffffffu);
    CHECK(!stop_audio_parse(&audio, audio_data, audio_size));

    free(level_data);
    free(graphics_data);
    free(audio_data);
    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 4) {
        fprintf(stderr, "Brug: test_stopport <level.bin> <graphics.bin> <audio.bin>\n");
        return 2;
    }
    if (test_fst() != 0 || test_data(argv[1], argv[2], argv[3]) != 0) {
        return 1;
    }
    puts("Stopporttests: FST og data OK");
    return 0;
}
