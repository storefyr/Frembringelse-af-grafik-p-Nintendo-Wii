#include "content.h"
#include "controller_selection.h"
#include "game.h"
#include "measurement.h"
#include "measurement_export.h"
#include "motor.h"
#include "navigation.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { \
    if (!(condition)) { \
        fprintf(stderr, "reaktorvagt-test fejlede ved linje %d\n", __LINE__); \
        return 1; \
    } \
} while (0)

static uint8_t *read_file(const char *path, size_t *size)
{
    FILE *file = fopen(path, "rb");
    uint8_t *data;
    long length;

    if (file == NULL) return NULL;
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

static void write_f32(uint8_t *data, float value)
{
    uint32_t bits;

    memcpy(&bits, &value, sizeof(bits));
    data[0] = (uint8_t)(bits >> 24);
    data[1] = (uint8_t)(bits >> 16);
    data[2] = (uint8_t)(bits >> 8);
    data[3] = (uint8_t)bits;
}

static uint32_t read_u32(const uint8_t *data)
{
    return ((uint32_t)data[0] << 24) |
        ((uint32_t)data[1] << 16) |
        ((uint32_t)data[2] << 8) |
        (uint32_t)data[3];
}

static ReaktorvagtContent make_content(void)
{
    ReaktorvagtContent content;

    memset(&content, 0, sizeof(content));
    content.level.min_x = -10.0f;
    content.level.max_x = 10.0f;
    content.level.min_z = -10.0f;
    content.level.max_z = 10.0f;
    content.level.camera_offset_y = 18.0f;
    content.level.camera_offset_z = 14.0f;
    content.level.camera_fit_radius = 5.0f;
    content.level.obstacle_count = 1u;
    content.level.obstacles[0].min_x = 3.0f;
    content.level.obstacles[0].max_x = 4.0f;
    content.level.obstacles[0].min_y = 0.0f;
    content.level.obstacles[0].max_y = 1.0f;
    content.level.obstacles[0].min_z = 3.0f;
    content.level.obstacles[0].max_z = 4.0f;
    content.level.obstacles[0].kind = MOTOR_OBSTACLE_PLATFORM;
    content.player_spawn.x = 0.0f;
    content.player_spawn.z = 0.0f;
    content.enemy_spawn.x = 1.0f;
    content.enemy_spawn.z = 0.0f;
    content.checkpoint_spawn.x = 5.0f;
    content.checkpoint_spawn.z = 5.0f;
    content.rules.player_speed = 5.0f;
    content.rules.enemy_speed = 2.0f;
    content.rules.player_radius = 0.4f;
    content.rules.enemy_radius = 0.4f;
    content.rules.melee_range = 2.0f;
    content.rules.enemy_range = 1.0f;
    content.rules.aggro_range = 0.5f;
    content.rules.checkpoint_radius = 1.0f;
    content.rules.player_health = 5u;
    content.rules.enemy_health = 3u;
    content.rules.player_attack_cooldown = 12u;
    content.rules.enemy_attack_cooldown = 3u;
    content.rules.enemy_attack_windup = 2u;
    return content;
}

static int test_measurement(void)
{
    static MotorMeasurement measurement;
    static MotorMeasurementSeries series;
    uint32_t index;
    uint32_t first_work;
    uint32_t last_work;
    uint32_t work_hash;
    uint32_t interval_hash;

    motor_measurement_init(&measurement);
    for (index = 0; index < MOTOR_MEASUREMENT_CAPACITY; index++) {
        uint32_t work = (index * 7919u) % MOTOR_MEASUREMENT_CAPACITY + 1u;

        if (index == 0u) {
            first_work = work;
        }
        if (index + 1u == MOTOR_MEASUREMENT_CAPACITY) {
            last_work = work;
        }
        motor_measurement_add(&measurement, work, 1,
            index % 2u == 0u ? 10000u : 50000u);
    }
    work_hash = measurement.work_fnv1a;
    interval_hash = measurement.interval_fnv1a;
    motor_measurement_summarize(&measurement);
    CHECK(measurement.work_fnv1a == work_hash && measurement.interval_fnv1a == interval_hash);
    CHECK(work_hash != 2166136261u && interval_hash != 2166136261u);
    CHECK(measurement.work_count == MOTOR_MEASUREMENT_CAPACITY);
    CHECK(measurement.interval_count == MOTOR_MEASUREMENT_CAPACITY);
    CHECK(measurement.work_p95_us == 5700u);
    CHECK(measurement.work_p99_us == 5940u);
    CHECK(measurement.work_max_us == 6000u);
    CHECK(measurement.interval_long_count == 3000u);
    CHECK(measurement.interval_long_ppm == 500000u);
    CHECK(measurement.work_samples[0] == first_work);
    CHECK(measurement.work_samples[MOTOR_MEASUREMENT_CAPACITY - 1u] == last_work);
    CHECK(measurement.interval_samples[0] == 10000u);
    CHECK(measurement.interval_samples[1] == 50000u);

    motor_measurement_init(&measurement);
    for (index = 0; index < 5999u; index++) {
        motor_measurement_add(&measurement, 1000u, 1, index < 60u ? 50000u : 10000u);
    }
    motor_measurement_summarize(&measurement);
    CHECK(measurement.interval_long_count == 60u);
    CHECK(measurement.interval_long_ppm == 10002u);
    CHECK(measurement.interval_samples[59] == 50000u);
    CHECK(measurement.interval_samples[60] == 10000u);

    motor_measurement_init(&measurement);
    motor_measurement_add(&measurement, 1000u, 0, 0u);
    motor_measurement_summarize(&measurement);
    CHECK(measurement.interval_long_ppm == 1000000u);

    motor_measurement_series_init(&series);
    motor_measurement_series_add(&series, 100u);
    motor_measurement_series_add(&series, 250u);
    motor_measurement_series_add(&series, 175u);
    motor_measurement_series_add(&series, 999u);
    CHECK(series.count == 3u && series.maximum == 250u);
    CHECK(series.values[0] == 100u && series.values[1] == 250u && series.values[2] == 175u);

    motor_measurement_init(&measurement);
    motor_measurement_add(&measurement, 0x11223344u, 0, 0u);
    CHECK(measurement.work_fnv1a == 0x9CABA13Du);
    CHECK(measurement.interval_fnv1a == 2166136261u);
    return 0;
}

static int test_measurement_export(const char *path)
{
    MotorMeasurement measurement;
    ReaktorvagtExportMetadata metadata;
    static uint8_t data[212];
    size_t size;
    uint32_t index;

    motor_measurement_init(&measurement);
    motor_measurement_add(&measurement, 100u, 0, 0u);
    motor_measurement_add(&measurement, 200u, 1, 40000u);
    motor_measurement_add(&measurement, 300u, 1, 10000u);
    motor_measurement_summarize(&measurement);
    memset(&metadata, 0, sizeof(metadata));
    metadata.build_id = 0x0102030405060708ULL;
    memcpy(metadata.disc_id, "GRFP04", 6u);
    metadata.frame_count = 3u;
    metadata.cold_load_ms = 1000u;
    metadata.warm_reload_ms = 2000u;
    metadata.release_ms = 3u;
    metadata.reload_count = 4u;
    metadata.controller_channel = 2;
    metadata.memory_initial.mem1_arena = 1000u;
    metadata.memory_initial.mem2_arena = 2048u;
    metadata.memory_initial.mem1_free = 1024u;
    metadata.memory_initial.mem2_free = 2048u;
    metadata.memory_initial.heap_used = 76u;
    metadata.memory_initial.heap_free = 24u;
    metadata.memory_min = metadata.memory_initial;
    motor_measurement_series_add(&metadata.warm_reload_series, 100u);
    motor_measurement_series_add(&metadata.warm_reload_series, 200u);
    motor_measurement_series_add(&metadata.release_series, 50u);
    size = reaktorvagt_export_size(&measurement);
    CHECK(size == sizeof(data));
    CHECK(reaktorvagt_export_write(data, size - 1u, &measurement, &metadata) == 0);
    CHECK(reaktorvagt_export_write(data, size, &measurement, &metadata) == 1);
    CHECK(memcmp(data, "RVM1", 4u) == 0);
    CHECK(read_u32(data + 4u) == REAKTORVAGT_EXPORT_VERSION);
    CHECK(read_u32(data + 8u) == REAKTORVAGT_EXPORT_HEADER_SIZE);
    CHECK(read_u32(data + 12u) == 0x01020304u);
    CHECK(read_u32(data + 16u) == 0x05060708u);
    CHECK(memcmp(data + 20u, "GRFP04", 6u) == 0);
    CHECK(read_u32(data + 26u) == 1u);
    CHECK(read_u32(data + 30u) == 3u);
    CHECK(read_u32(data + 34u) == 2u);
    CHECK(read_u32(data + 38u) == 300u);
    CHECK(read_u32(data + 42u) == 300u);
    CHECK(read_u32(data + 46u) == 300u);
    CHECK(read_u32(data + 50u) == 1u);
    CHECK(read_u32(data + 54u) == 500000u);
    CHECK(read_u32(data + 58u) == measurement.work_fnv1a);
    CHECK(read_u32(data + 62u) == measurement.interval_fnv1a);
    CHECK(read_u32(data + 66u) == 3u);
    CHECK(read_u32(data + 70u) == 1000u);
    CHECK(read_u32(data + 74u) == 2000u);
    CHECK(read_u32(data + 78u) == 3u);
    CHECK(read_u32(data + 82u) == 4u);
    CHECK(read_u32(data + 86u) == 2u);
    for (index = 178u; index < REAKTORVAGT_EXPORT_HEADER_SIZE; index++) {
        CHECK(data[index] == 0u);
    }
    CHECK(read_u32(data + 192u) == 100u);
    CHECK(read_u32(data + 196u) == 200u);
    CHECK(read_u32(data + 200u) == 300u);
    CHECK(read_u32(data + 204u) == 40000u);
    CHECK(read_u32(data + 208u) == 10000u);
    if (path != NULL) {
        FILE *file = fopen(path, "wb");

        CHECK(file != NULL);
        CHECK(fwrite(data, 1u, size, file) == size);
        CHECK(fclose(file) == 0);
    }
    measurement.complete = 0;
    CHECK(reaktorvagt_export_write(data, size, &measurement, &metadata) == 0);
    measurement.complete = 1;
    metadata.build_id = 0u;
    CHECK(reaktorvagt_export_write(data, size, &measurement, &metadata) == 0);
    metadata.build_id = 0x0102030405060708ULL;
    measurement.work_count = MOTOR_MEASUREMENT_CAPACITY + 1u;
    CHECK(reaktorvagt_export_size(&measurement) == 0u);
    return 0;
}

static int test_controller_selection(void)
{
    MotorControllerSelection selection;
    uint8_t pressed[MOTOR_CONTROLLER_CHANNEL_COUNT] = {0};
    uint8_t ready[MOTOR_CONTROLLER_CHANNEL_COUNT] = {1u, 1u, 1u, 1u};

    motor_controller_selection_init(&selection);
    CHECK(!motor_controller_selection_advance(&selection, pressed, ready,
        MOTOR_CONTROLLER_CHANNEL_COUNT));
    pressed[2] = 1u;
    ready[2] = 0u;
    CHECK(!motor_controller_selection_advance(&selection, pressed, ready,
        MOTOR_CONTROLLER_CHANNEL_COUNT));
    CHECK(selection.pending_channel == 2);
    pressed[2] = 0u;
    ready[2] = 1u;
    CHECK(motor_controller_selection_advance(&selection, pressed, ready,
        MOTOR_CONTROLLER_CHANNEL_COUNT));
    CHECK(selection.selected_channel == 2);

    motor_controller_selection_init(&selection);
    memset(pressed, 0, sizeof(pressed));
    pressed[1] = 1u;
    CHECK(motor_controller_selection_advance(&selection, pressed, ready,
        MOTOR_CONTROLLER_CHANNEL_COUNT));
    CHECK(selection.selected_channel == 1);
    return 0;
}

static int test_clock(void)
{
    MotorClock clock;

    motor_clock_init(&clock);
    CHECK(motor_clock_advance(&clock, 19u) == 0u);
    CHECK(fabsf(motor_clock_alpha(&clock) - 0.95f) < 0.0001f);
    CHECK(motor_clock_advance(&clock, 1u) == 1u);
    CHECK(clock.tick == 1u && clock.accumulator_ms == 0u);
    CHECK(motor_clock_advance(&clock, 1000u) == MOTOR_MAX_CATCH_UP_STEPS);
    CHECK(clock.tick == 3u && clock.accumulator_ms == 0u);
    CHECK(motor_clock_advance(&clock, 0u) == 0u);
    return 0;
}

static int test_collision_and_interpolation(void)
{
    MotorLevel level;
    MotorBody body;
    MotorVector position = {0.0f, 0.0f, 0.0f};
    MotorVector interpolated;

    memset(&level, 0, sizeof(level));
    level.min_x = -5.0f;
    level.max_x = 5.0f;
    level.min_z = -5.0f;
    level.max_z = 5.0f;
    level.obstacle_count = 2u;
    level.obstacles[0].min_x = -1.0f;
    level.obstacles[0].max_x = 1.0f;
    level.obstacles[0].min_z = -2.0f;
    level.obstacles[0].max_z = 2.0f;
    level.obstacles[0].min_y = 0.0f;
    level.obstacles[0].max_y = 2.0f;
    level.obstacles[0].kind = MOTOR_OBSTACLE_SOLID;
    level.obstacles[1].min_x = 2.0f;
    level.obstacles[1].max_x = 4.0f;
    level.obstacles[1].min_z = 2.0f;
    level.obstacles[1].max_z = 4.0f;
    level.obstacles[1].min_y = 0.0f;
    level.obstacles[1].max_y = 0.75f;
    level.obstacles[1].kind = MOTOR_OBSTACLE_PLATFORM;
    position.x = -2.0f;
    motor_body_init(&body, &level, position, 0.25f, 1.0f);
    motor_move_body(&level, &body, 2.0f, 0.0f);
    CHECK(fabsf(body.position.x + 2.0f) < 0.0001f);
    motor_move_body(&level, &body, 0.0f, 3.0f);
    CHECK(fabsf(body.position.z - 3.0f) < 0.0001f);
    motor_move_body(&level, &body, 4.0f, 0.0f);
    CHECK(body.position.y == 0.75f);
    body.previous.x = 1.0f;
    body.position.x = 3.0f;
    interpolated = motor_interpolate(body.previous, body.position, 0.5f);
    CHECK(fabsf(interpolated.x - 2.0f) < 0.0001f);
    position.x = -2.0f;
    position.y = 0.5f;
    position.z = 0.0f;
    motor_body_init(&body, &level, position, 0.25f, 1.0f);
    motor_move_body(&level, &body, 0.0f, 0.0f);
    CHECK(fabsf(body.position.y - 0.5f) < 0.0001f);
    return 0;
}

static int test_content(const char *path)
{
    uint8_t *data;
    uint8_t * malformed;
    size_t size;
    ReaktorvagtContent content;

    data = read_file(path, &size);
    CHECK(data != NULL);
    CHECK(size == 396u);
    CHECK(reaktorvagt_content_parse(&content, data, size));
    CHECK(content.level.obstacle_count == 9u);
    CHECK(content.rules.player_health == 5u && content.rules.enemy_health == 3u);
    CHECK(content.player_spawn.x == -7.0f && content.enemy_spawn.x == 5.0f);
    CHECK(!reaktorvagt_content_parse(&content, data, size - 1u));
    malformed = (uint8_t *)malloc(size);
    CHECK(malformed != NULL);
    memcpy(malformed, data, size);
    malformed[0] = 'X';
    CHECK(!reaktorvagt_content_parse(&content, malformed, size));
    memcpy(malformed, data, size);
    malformed[116] = 0;
    malformed[117] = 0;
    malformed[118] = 0;
    malformed[119] = 0;
    CHECK(!reaktorvagt_content_parse(&content, malformed, size));
    memcpy(malformed, data, size);
    write_f32(malformed + 48u, 100.0f);
    CHECK(!reaktorvagt_content_parse(&content, malformed, size));
    memcpy(malformed, data, size);
    write_f32(malformed + 52u, -1.0f);
    CHECK(!reaktorvagt_content_parse(&content, malformed, size));
    memcpy(malformed, data, size);
    write_f32(malformed + 48u, -9.5f);
    write_f32(malformed + 56u, 0.0f);
    CHECK(!reaktorvagt_content_parse(&content, malformed, size));
    memcpy(malformed, data, size);
    write_f32(malformed + 100u, 1e38f);
    CHECK(!reaktorvagt_content_parse(&content, malformed, size));
    memcpy(malformed, data, size);
    write_f32(malformed + 84u, 1000.0f);
    CHECK(!reaktorvagt_content_parse(&content, malformed, size));
    free(malformed);
    free(data);
    return 0;
}

static int test_combat_and_checkpoint(void)
{
    ReaktorvagtContent content = make_content();
    ReaktorvagtGame game;
    ReaktorvagtView view;
    uint32_t events;
    uint32_t terminal_tick;

    reaktorvagt_game_init(&game, &content);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 20u) == 1u);
    CHECK(game.enemy_health == 2u);
    events = reaktorvagt_game_take_events(&game);
    CHECK((events & REAKTORVAGT_EVENT_ATTACK) != 0u);
    CHECK((events & REAKTORVAGT_EVENT_ENEMY_HIT) != 0u);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 20u) == 1u);
    CHECK(game.enemy_health == 2u);
    game.enemy_health = 1u;
    game.player_attack_cooldown = 0u;
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 20u) == 1u);
    CHECK(game.phase == REAKTORVAGT_PHASE_WON && game.enemy_health == 0u);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_WON) != 0u);
    terminal_tick = game.clock.tick;
    reaktorvagt_game_view(&game, &view);
    CHECK(view.attack_strength == 0.0f);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 20u) == 0u);
    CHECK(game.clock.tick == terminal_tick && game.enemy_health == 0u);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_ATTACK) == 0u);
    reaktorvagt_game_view(&game, &view);
    CHECK(view.attack_strength == 0.0f);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_RESTART, 20u) == 0u);
    CHECK(game.phase == REAKTORVAGT_PHASE_PLAYING && game.enemy_health == 3u);

    reaktorvagt_game_init(&game, &content);
    game.player.position.x = content.checkpoint_spawn.x;
    game.player.position.z = content.checkpoint_spawn.z;
    game.player.previous = game.player.position;
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.checkpoint_active == 1u);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_CHECKPOINT) != 0u);
    game.player_health = 2u;
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.player_health == 2u);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_CHECKPOINT) == 0u);
    game.player.position.x = content.checkpoint_spawn.x + 2.0f * content.rules.checkpoint_radius;
    game.player.previous = game.player.position;
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.checkpoint_inside == 0u);
    game.player.position.x = content.checkpoint_spawn.x;
    game.player.position.z = content.checkpoint_spawn.z;
    game.player.previous = game.player.position;
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.player_health == content.rules.player_health);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_CHECKPOINT) != 0u);
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_CHECKPOINT) == 0u);
    game.phase = REAKTORVAGT_PHASE_LOST;
    game.player_health = 0u;
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_RESTART, 20u) == 0u);
    CHECK(game.phase == REAKTORVAGT_PHASE_PLAYING);
    CHECK(game.player_health == content.rules.player_health);
    CHECK(game.checkpoint_active == 1u);
    CHECK(game.player.position.x == content.checkpoint_spawn.x);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_RESTART) != 0u);
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK((reaktorvagt_game_take_events(&game) & REAKTORVAGT_EVENT_CHECKPOINT) == 0u);

    content.player_spawn.x = -0.5f;
    content.player_spawn.z = 0.0f;
    content.checkpoint_spawn.x = 0.5f;
    content.checkpoint_spawn.z = 0.0f;
    content.level.obstacles[0].min_x = -0.1f;
    content.level.obstacles[0].max_x = 0.1f;
    content.level.obstacles[0].min_y = 0.0f;
    content.level.obstacles[0].max_y = 2.0f;
    content.level.obstacles[0].min_z = -1.0f;
    content.level.obstacles[0].max_z = 1.0f;
    content.level.obstacles[0].kind = MOTOR_OBSTACLE_SOLID;
    reaktorvagt_game_init(&game, &content);
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.checkpoint_active == 0u);
    game.player.position.x = content.checkpoint_spawn.x;
    game.player.position.z = content.checkpoint_spawn.z;
    game.player.previous = game.player.position;
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.checkpoint_active == 1u);

    content = make_content();
    reaktorvagt_game_init(&game, &content);
    CHECK(reaktorvagt_game_advance(&game, MOTOR_INPUT_RIGHT, 0u, 20u) == 1u);
    game.clock.accumulator_ms = 10u;
    reaktorvagt_game_view(&game, &view);
    CHECK(view.player_position.x > game.player.previous.x);
    CHECK(view.player_position.x < game.player.position.x);
    return 0;
}

static int test_input_edges_and_attack_geometry(void)
{
    ReaktorvagtContent content = make_content();
    ReaktorvagtGame game;

    content.rules.player_attack_cooldown = 1u;
    reaktorvagt_game_init(&game, &content);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 40u) == 2u);
    CHECK(game.enemy_health == 2u);

    reaktorvagt_game_init(&game, &content);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 0u) == 0u);
    CHECK(game.enemy_health == 3u);
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.enemy_health == 2u);

    reaktorvagt_game_init(&game, &content);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 0u) == 0u);
    reaktorvagt_game_cancel_pending_input(&game);
    CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    CHECK(game.enemy_health == 3u);

    content = make_content();
    reaktorvagt_game_init(&game, &content);
    game.player_facing = 0.0f;
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 20u) == 1u);
    CHECK(game.enemy_health == 3u);

    content.level.obstacles[0].min_x = 0.4f;
    content.level.obstacles[0].max_x = 0.6f;
    content.level.obstacles[0].min_y = 0.0f;
    content.level.obstacles[0].max_y = 2.0f;
    content.level.obstacles[0].min_z = -1.0f;
    content.level.obstacles[0].max_z = 1.0f;
    content.level.obstacles[0].kind = MOTOR_OBSTACLE_SOLID;
    content.rules.enemy_range = 2.0f;
    content.rules.aggro_range = 10.0f;
    reaktorvagt_game_init(&game, &content);
    CHECK(reaktorvagt_game_advance(&game, 0u, MOTOR_INPUT_ATTACK, 20u) == 1u);
    CHECK(game.enemy_health == 3u);
    CHECK(game.enemy_attack_windup == 0u);
    return 0;
}

static int test_navigation(const char *path)
{
    ReaktorvagtContent content = make_content();
    ReaktorvagtGame game;
    MotorVector next;
    uint32_t index;

    content.level.min_x = -5.0f;
    content.level.max_x = 5.0f;
    content.level.min_z = -5.0f;
    content.level.max_z = 5.0f;
    content.player_spawn.x = 2.0f;
    content.player_spawn.z = 0.0f;
    content.enemy_spawn.x = -2.0f;
    content.enemy_spawn.z = 0.0f;
    content.checkpoint_spawn.x = 0.0f;
    content.checkpoint_spawn.z = 4.0f;
    content.level.obstacles[0].min_x = -0.5f;
    content.level.obstacles[0].max_x = 0.5f;
    content.level.obstacles[0].min_y = 0.0f;
    content.level.obstacles[0].max_y = 2.0f;
    content.level.obstacles[0].min_z = -2.0f;
    content.level.obstacles[0].max_z = 2.0f;
    content.level.obstacles[0].kind = MOTOR_OBSTACLE_SOLID;
    content.rules.aggro_range = 10.0f;
    content.rules.enemy_range = 0.5f;
    content.rules.enemy_attack_cooldown = 1000u;
    content.rules.enemy_attack_windup = 1000u;
    content.rules.player_health = 100u;
    reaktorvagt_game_init(&game, &content);
    CHECK(motor_navigation_next(&game.level, game.enemy.position, game.player.position,
        game.rules.enemy_radius, &next) == 1);
    CHECK(fabsf(next.z) > 0.5f);
    for (index = 0; index < 300u && game.phase == REAKTORVAGT_PHASE_PLAYING; index++) {
        game.player_health = 100u;
        CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
    }
    CHECK(game.enemy.position.x > 0.5f);
    CHECK(motor_distance_squared_xz(game.enemy.position, game.player.position) < 4.0f);
    {
        uint8_t *data;
        size_t size;
        ReaktorvagtContent current;

        data = read_file(path, &size);
        CHECK(data != NULL);
        CHECK(reaktorvagt_content_parse(&current, data, size));
        free(data);
        current.rules.aggro_range = 1000.0f;
        current.rules.enemy_range = 0.5f;
        current.rules.enemy_attack_cooldown = 1000u;
        current.rules.enemy_attack_windup = 1000u;
        current.rules.player_health = 100u;
        reaktorvagt_game_init(&game, &current);
        for (index = 0; index < 1000u && game.phase == REAKTORVAGT_PHASE_PLAYING; index++) {
            game.player_health = 100u;
            CHECK(reaktorvagt_game_advance(&game, 0u, 0u, 20u) == 1u);
        }
        CHECK(motor_distance_squared_xz(game.enemy.position, game.player.position) < 4.0f);
    }
    return 0;
}

static int test_enemy_and_determinism(void)
{
    ReaktorvagtContent content = make_content();
    ReaktorvagtGame first;
    ReaktorvagtGame second;
    uint32_t index;

    content.enemy_spawn.x = 4.0f;
    content.rules.aggro_range = 10.0f;
    reaktorvagt_game_init(&first, &content);
    reaktorvagt_game_init(&second, &content);
    for (index = 0; index < 12u; index++) {
        uint32_t held = index < 4u ? MOTOR_INPUT_RIGHT : 0u;
        uint32_t pressed = index == 2u ? MOTOR_INPUT_ATTACK : 0u;

        CHECK(reaktorvagt_game_advance(&first, held, pressed, 20u) == 1u);
        CHECK(reaktorvagt_game_advance(&second, held, pressed, 20u) == 1u);
    }
    CHECK(first.player.position.x == second.player.position.x);
    CHECK(first.player.position.z == second.player.position.z);
    CHECK(first.enemy.position.x == second.enemy.position.x);
    CHECK(first.enemy.position.z == second.enemy.position.z);
    CHECK(first.player_health == second.player_health);
    CHECK(first.enemy_health == second.enemy_health);
    CHECK(first.enemy_mode == REAKTORVAGT_ENEMY_CHASE || first.enemy_mode == REAKTORVAGT_ENEMY_ATTACK);

    reaktorvagt_game_init(&first, &content);
    first.enemy.position.x = first.player.position.x + 0.5f;
    first.enemy.position.z = first.player.position.z;
    first.enemy.previous = first.enemy.position;
    for (index = 0; index < 8u && first.phase == REAKTORVAGT_PHASE_PLAYING; index++) {
        reaktorvagt_game_advance(&first, 0u, 0u, 20u);
    }
    CHECK(first.player_health < content.rules.player_health);
    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 2 && argc != 3) {
        fprintf(stderr, "Brug: test_reaktorvagt <level.bin> [rvm1-fil]\n");
        return 2;
    }
    if (test_measurement() != 0 || test_measurement_export(argc == 3 ? argv[2] : NULL) != 0 ||
        test_controller_selection() != 0 || test_clock() != 0 ||
        test_collision_and_interpolation() != 0 || test_content(argv[1]) != 0 ||
        test_combat_and_checkpoint() != 0 || test_input_edges_and_attack_geometry() != 0 ||
        test_navigation(argv[1]) != 0 || test_enemy_and_determinism() != 0) {
        return 1;
    }
    puts("Reaktorvagttests: maaling, raa serier og RVM1-eksport, controllervalg, klokke, kollision, data, kamp, siglinje, inddatakanter, kontrolpunkt, navigation, fjende og determinisme OK");
    return 0;
}
