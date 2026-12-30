#ifndef STOPPORT_DATA_H
#define STOPPORT_DATA_H

#include <stddef.h>
#include <stdint.h>

#define STOPPORT_MAX_OBSTACLES 16u
#define STOPPORT_PLAYER_COUNT 3u
#define STOPPORT_ENEMY_COUNT 12u
#define STOPPORT_PROJECTILE_COUNT 32u
#define STOPPORT_PARTICLE_COUNT 256u
#define STOPPORT_VOICE_COUNT 16u

typedef struct {
    float min_x;
    float min_y;
    float min_z;
    float max_x;
    float max_y;
    float max_z;
    uint32_t kind;
} StopObstacle;

typedef struct {
    float x;
    float y;
    float z;
    float phase;
} StopSpawn;

typedef struct {
    uint32_t obstacle_count;
    StopObstacle obstacles[STOPPORT_MAX_OBSTACLES];
    StopSpawn players[STOPPORT_PLAYER_COUNT];
    StopSpawn enemies[STOPPORT_ENEMY_COUNT];
    float min_x;
    float max_x;
    float min_z;
    float max_z;
    float camera_offset_x;
    float camera_offset_y;
    float camera_offset_z;
    float camera_fit_radius;
} StopLevel;

typedef struct {
    uint8_t r;
    uint8_t g;
    uint8_t b;
    uint8_t a;
    float size;
} StopStyle;

typedef struct {
    StopStyle floor;
    StopStyle wall;
    StopStyle players[STOPPORT_PLAYER_COUNT];
    StopStyle enemy;
    StopStyle projectile;
    StopStyle particle;
} StopGraphics;

typedef struct {
    uint32_t voice_count;
    uint32_t sample_rate;
    uint32_t samples_per_voice;
    const uint8_t *samples;
    size_t samples_size;
    size_t voice_stride;
} StopAudio;

int stop_level_parse(StopLevel *level, const uint8_t *data, size_t size);
int stop_graphics_parse(StopGraphics *graphics, const uint8_t *data, size_t size);
int stop_audio_parse(StopAudio *audio, const uint8_t *data, size_t size);

#endif
