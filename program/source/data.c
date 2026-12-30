#include "data.h"

#include <string.h>

static uint32_t read_u32(const uint8_t *data)
{
    return ((uint32_t)data[0] << 24) |
        ((uint32_t)data[1] << 16) |
        ((uint32_t)data[2] << 8) |
        (uint32_t)data[3];
}

static float read_f32(const uint8_t *data)
{
    uint32_t bits = read_u32(data);
    float value;

    memcpy(&value, &bits, sizeof(value));
    return value;
}

static int magic_is(const uint8_t *data, size_t size, const char magic[4])
{
    return data != NULL && size >= 4u && memcmp(data, magic, 4u) == 0;
}

static int finite_float(float value)
{
    uint32_t bits;

    memcpy(&bits, &value, sizeof(bits));
    return (bits & 0x7f800000u) != 0x7f800000u;
}

static int valid_style(const StopStyle *style)
{
    return finite_float(style->size) && style->size > 0.0f && style->size <= 100.0f;
}

int stop_level_parse(StopLevel *level, const uint8_t *data, size_t size)
{
    uint32_t obstacle_count;
    size_t expected;
    size_t offset;
    uint32_t index;

    if (level == NULL || !magic_is(data, size, "SPL1") || size < 48u || read_u32(data + 4) != 1u) {
        return 0;
    }
    obstacle_count = read_u32(data + 8);
    if (obstacle_count == 0u || obstacle_count > STOPPORT_MAX_OBSTACLES || read_u32(data + 12) != 0u) {
        return 0;
    }
    expected = 48u + (size_t)obstacle_count * 28u +
        (size_t)STOPPORT_PLAYER_COUNT * 16u + (size_t)STOPPORT_ENEMY_COUNT * 16u;
    if (size != expected) {
        return 0;
    }
    memset(level, 0, sizeof(*level));
    level->obstacle_count = obstacle_count;
    level->min_x = read_f32(data + 16);
    level->max_x = read_f32(data + 20);
    level->min_z = read_f32(data + 24);
    level->max_z = read_f32(data + 28);
    level->camera_radius = read_f32(data + 32);
    level->camera_height = read_f32(data + 36);
    level->camera_distance = read_f32(data + 40);
    level->camera_speed = read_f32(data + 44);
    if (!finite_float(level->min_x) || !finite_float(level->max_x) ||
        !finite_float(level->min_z) || !finite_float(level->max_z) ||
        level->min_x >= level->max_x || level->min_z >= level->max_z ||
        !finite_float(level->camera_radius) || level->camera_radius <= 0.0f ||
        !finite_float(level->camera_height) || level->camera_height <= 0.0f ||
        !finite_float(level->camera_distance) || level->camera_distance <= 0.0f ||
        !finite_float(level->camera_speed) || level->camera_speed <= 0.0f) {
        return 0;
    }
    offset = 48u;
    for (index = 0; index < obstacle_count; index++) {
        StopObstacle *obstacle = &level->obstacles[index];

        obstacle->min_x = read_f32(data + offset);
        obstacle->min_y = read_f32(data + offset + 4u);
        obstacle->min_z = read_f32(data + offset + 8u);
        obstacle->max_x = read_f32(data + offset + 12u);
        obstacle->max_y = read_f32(data + offset + 16u);
        obstacle->max_z = read_f32(data + offset + 20u);
        obstacle->kind = read_u32(data + offset + 24u);
        if (!finite_float(obstacle->min_x) || !finite_float(obstacle->min_y) ||
            !finite_float(obstacle->min_z) || !finite_float(obstacle->max_x) ||
            !finite_float(obstacle->max_y) || !finite_float(obstacle->max_z) ||
            obstacle->min_x >= obstacle->max_x || obstacle->min_y >= obstacle->max_y ||
            obstacle->min_z >= obstacle->max_z || obstacle->kind > 2u) {
            return 0;
        }
        offset += 28u;
    }
    for (index = 0; index < STOPPORT_PLAYER_COUNT + STOPPORT_ENEMY_COUNT; index++) {
        StopSpawn *spawn = index < STOPPORT_PLAYER_COUNT ?
            &level->players[index] : &level->enemies[index - STOPPORT_PLAYER_COUNT];

        spawn->x = read_f32(data + offset);
        spawn->y = read_f32(data + offset + 4u);
        spawn->z = read_f32(data + offset + 8u);
        spawn->phase = read_f32(data + offset + 12u);
        if (!finite_float(spawn->x) || !finite_float(spawn->y) ||
            !finite_float(spawn->z) || !finite_float(spawn->phase)) {
            return 0;
        }
        offset += 16u;
    }
    return offset == size;
}

static int parse_style(StopStyle *style, const uint8_t *data)
{
    style->r = data[0];
    style->g = data[1];
    style->b = data[2];
    style->a = data[3];
    style->size = read_f32(data + 4);
    return valid_style(style);
}

int stop_graphics_parse(StopGraphics *graphics, const uint8_t *data, size_t size)
{
    uint32_t index;

    if (graphics == NULL || !magic_is(data, size, "SPG1") || size != 80u ||
        read_u32(data + 4) != 1u || read_u32(data + 8) != 0u || read_u32(data + 12) != 8u) {
        return 0;
    }
    memset(graphics, 0, sizeof(*graphics));
    if (!parse_style(&graphics->floor, data + 16) || !parse_style(&graphics->wall, data + 24)) {
        return 0;
    }
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (!parse_style(&graphics->players[index], data + 32u + index * 8u)) {
            return 0;
        }
    }
    return parse_style(&graphics->enemy, data + 56) &&
        parse_style(&graphics->projectile, data + 64) &&
        parse_style(&graphics->particle, data + 72);
}

int stop_audio_parse(StopAudio *audio, const uint8_t *data, size_t size)
{
    uint64_t pcm_size;
    uint64_t stride64;
    size_t stride;

    if (audio == NULL || !magic_is(data, size, "SPA1") || size < 32u ||
        read_u32(data + 4) != 1u || read_u32(data + 20) != 0u ||
        read_u32(data + 24) != 0u || read_u32(data + 28) != 0u) {
        return 0;
    }
    audio->voice_count = read_u32(data + 8);
    audio->sample_rate = read_u32(data + 12);
    audio->samples_per_voice = read_u32(data + 16);
    if (audio->voice_count != STOPPORT_VOICE_COUNT || audio->sample_rate != 48000u ||
        audio->samples_per_voice == 0u) {
        return 0;
    }
    stride64 = (uint64_t)audio->samples_per_voice * 2u;
    pcm_size = (uint64_t)audio->voice_count * stride64;
    if (stride64 > (uint64_t)SIZE_MAX || pcm_size > (uint64_t)SIZE_MAX ||
        stride64 % 32u != 0u || pcm_size > (uint64_t)(size - 32u) ||
        size != 32u + (size_t)pcm_size || ((size_t)pcm_size) % 32u != 0u) {
        return 0;
    }
    stride = (size_t)stride64;
    audio->samples = data + 32;
    audio->samples_size = (size_t)pcm_size;
    audio->voice_stride = stride;
    return 1;
}
