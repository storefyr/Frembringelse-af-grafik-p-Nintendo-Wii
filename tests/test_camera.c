#include "camera.h"
#include "data.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define FRAME_COUNT 6000u
#define CHECK(condition) do { \
    if (!(condition)) { \
        fprintf(stderr, "kamera-test fejlede ved linje %d\n", __LINE__); \
        return 1; \
    } \
} while (0)

typedef struct {
    float x;
    float y;
    float z;
    float base_y;
    float origin_x;
    float origin_z;
    float phase;
    uint32_t occluded_streak;
    uint32_t max_occluded_streak;
} TestPlayer;

typedef struct {
    float visible_percent;
    uint32_t max_occlusion_ms;
    uint32_t max_inside_ms;
} TestMetrics;

static uint8_t *read_file(const char *path, size_t *size)
{
    FILE *file = fopen(path, "rb");
    uint8_t *data;
    long length;

    if (file == NULL) {
        return NULL;
    }
    if (fseek(file, 0, SEEK_END) != 0 || (length = ftell(file)) < 0 ||
        fseek(file, 0, SEEK_SET) != 0) {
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

static float ground_height(const StopLevel *level, float x, float z)
{
    float height = 0.0f;
    uint32_t index;

    for (index = 0; index < level->obstacle_count; index++) {
        const StopObstacle *obstacle = &level->obstacles[index];

        if (obstacle->kind == 2u && x >= obstacle->min_x && x <= obstacle->max_x &&
            z >= obstacle->min_z && z <= obstacle->max_z && obstacle->max_y > height) {
            height = obstacle->max_y;
        }
    }
    return height;
}

static int horizontal_blocked(const StopLevel *level, float x, float z, float radius)
{
    uint32_t index;

    for (index = 0; index < level->obstacle_count; index++) {
        const StopObstacle *obstacle = &level->obstacles[index];

        if (obstacle->kind != 2u && x + radius > obstacle->min_x &&
            x - radius < obstacle->max_x && z + radius > obstacle->min_z &&
            z - radius < obstacle->max_z) {
            return 1;
        }
    }
    return 0;
}

static void move_with_collision(const StopLevel *level, TestPlayer *player,
    float desired_x, float desired_z)
{
    if (!horizontal_blocked(level, desired_x, desired_z, 0.35f)) {
        player->x = desired_x;
        player->z = desired_z;
    } else if (!horizontal_blocked(level, desired_x, player->z, 0.35f)) {
        player->x = desired_x;
    } else if (!horizontal_blocked(level, player->x, desired_z, 0.35f)) {
        player->z = desired_z;
    }
}

static void run_scenario(const StopLevel *level, const float manual[6], TestMetrics *metrics)
{
    TestPlayer players[STOPPORT_PLAYER_COUNT];
    StopCameraVector positions[STOPPORT_PLAYER_COUNT];
    StopCamera camera;
    uint32_t frame;
    uint32_t index;
    uint32_t visible_frames = 0;
    uint32_t inside_streak = 0;
    uint32_t max_inside_streak = 0;
    uint32_t max_occluded_streak = 0;

    memset(players, 0, sizeof(players));
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        players[index].x = level->players[index].x;
        players[index].y = level->players[index].y;
        players[index].z = level->players[index].z;
        players[index].base_y = level->players[index].y;
        players[index].origin_x = level->players[index].x;
        players[index].origin_z = level->players[index].z;
        players[index].phase = level->players[index].phase;
    }
    stop_camera_init(&camera, 640.0f / 574.0f);
    for (frame = 0; frame < FRAME_COUNT; frame++) {
        int all_visible = 1;

        for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
            TestPlayer *player = &players[index];
            float radius = 1.5f + (float)index * 0.8f;
            float desired_x;
            float desired_z;

            player->phase += 0.006f * (float)(index + 1u);
            desired_x = player->origin_x + cosf(player->phase) * radius + manual[index * 2u];
            desired_z = player->origin_z + sinf(player->phase) * radius * 0.7f + manual[index * 2u + 1u];
            if (desired_x < level->min_x + 0.5f) desired_x = level->min_x + 0.5f;
            if (desired_x > level->max_x - 0.5f) desired_x = level->max_x - 0.5f;
            if (desired_z < level->min_z + 0.5f) desired_z = level->min_z + 0.5f;
            if (desired_z > level->max_z - 0.5f) desired_z = level->max_z - 0.5f;
            move_with_collision(level, player, desired_x, desired_z);
            player->y = ground_height(level, player->x, player->z) + player->base_y;
            positions[index].x = player->x;
            positions[index].y = player->y;
            positions[index].z = player->z;
        }
        stop_camera_update(&camera, level, positions, 0x7u);
        for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
            float nearest;
            int occluded = stop_camera_ray_hit(level, &camera.position, &positions[index], 1, &nearest) &&
                nearest > 0.001f && nearest < 0.999f;
            int visible = stop_camera_center_in_frustum(&camera, positions[index].x,
                positions[index].y, positions[index].z) && !occluded;

            if (!visible) {
                all_visible = 0;
            }
            if (occluded) {
                players[index].occluded_streak++;
                if (players[index].occluded_streak > players[index].max_occluded_streak) {
                    players[index].max_occluded_streak = players[index].occluded_streak;
                }
            } else {
                players[index].occluded_streak = 0;
            }
        }
        if (all_visible) {
            visible_frames++;
        }
        if (stop_camera_point_inside(level, &camera.position)) {
            inside_streak++;
            if (inside_streak > max_inside_streak) {
                max_inside_streak = inside_streak;
            }
        } else {
            inside_streak = 0;
        }
    }
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (players[index].max_occluded_streak > max_occluded_streak) {
            max_occluded_streak = players[index].max_occluded_streak;
        }
    }
    metrics->visible_percent = 100.0f * (float)visible_frames / (float)FRAME_COUNT;
    metrics->max_occlusion_ms = max_occluded_streak * 20u;
    metrics->max_inside_ms = max_inside_streak * 20u;
}

static int test_fit(const StopLevel *level)
{
    StopCameraVector positions[STOPPORT_PLAYER_COUNT] = {
        {-10.0f, 0.8f, 0.0f},
        {0.0f, 0.8f, 0.0f},
        {10.0f, 0.8f, 0.0f}
    };
    StopCamera camera;
    float fit = 10.0f / level->camera_fit_radius;

    stop_camera_init(&camera, 640.0f / 574.0f);
    stop_camera_update(&camera, level, positions, 0x7u);
    CHECK(fabsf(camera.target.x) < 0.0001f);
    CHECK(fabsf(camera.target.y - 0.8f) < 0.0001f);
    CHECK(fabsf(camera.target.z) < 0.0001f);
    CHECK(fabsf(camera.position.y - (0.8f + level->camera_offset_y * fit)) < 0.001f);
    CHECK(fabsf(camera.position.z - level->camera_offset_z * fit) < 0.001f);
    CHECK(!stop_camera_point_inside(level, &camera.position));
    CHECK(stop_camera_center_in_frustum(&camera, camera.target.x, camera.target.y, camera.target.z));
    return 0;
}

static int test_ceiling(const StopLevel *level)
{
    StopLevel low_level = *level;
    StopCameraVector positions[STOPPORT_PLAYER_COUNT] = {
        {-3.0f, 0.8f, 0.0f},
        {0.0f, 0.8f, 2.0f},
        {3.0f, 0.8f, 0.0f}
    };
    StopCamera camera;
    uint32_t index;

    low_level.camera_offset_y = 0.1f;
    stop_camera_init(&camera, 640.0f / 574.0f);
    stop_camera_update(&camera, &low_level, positions, 0x7u);
    for (index = 0; index < low_level.obstacle_count; index++) {
        CHECK(camera.position.y >= low_level.obstacles[index].max_y + 1.0f);
    }
    CHECK(!stop_camera_point_inside(&low_level, &camera.position));
    return 0;
}

int main(int argc, char **argv)
{
    static const float scenarios[][6] = {
        {0.0f, 0.0f, 0.0f, 0.0f, 0.0f, 0.0f},
        {-2.0f, -2.0f, 2.0f, 2.0f, -2.0f, 2.0f},
        {2.0f, 2.0f, -2.0f, -2.0f, 2.0f, -2.0f},
        {-2.0f, 2.0f, -2.0f, 2.0f, -2.0f, 2.0f},
        {2.0f, -2.0f, 2.0f, -2.0f, 2.0f, -2.0f}
    };
    uint8_t *data;
    size_t size;
    StopLevel level;
    float minimum_visible = 100.0f;
    uint32_t maximum_occlusion = 0;
    uint32_t maximum_inside = 0;
    size_t index;

    if (argc != 2) {
        fprintf(stderr, "Brug: test_camera <level.bin>\n");
        return 2;
    }
    data = read_file(argv[1], &size);
    CHECK(data != NULL);
    CHECK(stop_level_parse(&level, data, size));
    free(data);
    CHECK(level.camera_offset_x == 0.0f && level.camera_offset_y == 40.0f);
    CHECK(level.camera_offset_z == 12.0f && level.camera_fit_radius == 8.0f);
    CHECK(test_fit(&level) == 0);
    CHECK(test_ceiling(&level) == 0);
    for (index = 0; index < sizeof(scenarios) / sizeof(scenarios[0]); index++) {
        TestMetrics metrics;

        run_scenario(&level, scenarios[index], &metrics);
        CHECK(metrics.visible_percent >= 95.0f);
        CHECK(metrics.max_occlusion_ms <= 1000u);
        CHECK(metrics.max_inside_ms <= 100u);
        if (metrics.visible_percent < minimum_visible) minimum_visible = metrics.visible_percent;
        if (metrics.max_occlusion_ms > maximum_occlusion) maximum_occlusion = metrics.max_occlusion_ms;
        if (metrics.max_inside_ms > maximum_inside) maximum_inside = metrics.max_inside_ms;
    }
    printf("Kameratests: 5 x 6000 billeder, mindst %.2f%% synlige, okklusion %u ms, geometri %u ms OK\n",
        minimum_visible, (unsigned)maximum_occlusion, (unsigned)maximum_inside);
    return 0;
}
