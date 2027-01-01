#include "content.h"

#include <math.h>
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

static MotorVector read_vector(const uint8_t *data)
{
    MotorVector value;

    value.x = read_f32(data);
    value.y = read_f32(data + 4u);
    value.z = read_f32(data + 8u);
    return value;
}

static int finite_float(float value)
{
    return isfinite(value);
}

static int valid_spawn(const MotorLevel *level, MotorVector spawn, float radius)
{
    if (!motor_vector_finite(spawn) || spawn.y < 0.0f ||
        !finite_float(radius) || radius <= 0.0f) {
        return 0;
    }
    return !motor_position_blocked(level, spawn.x, spawn.z, radius);
}

static int valid_rules(const ReaktorvagtRules *rules)
{
    return finite_float(rules->player_speed) && rules->player_speed > 0.0f &&
        finite_float(rules->enemy_speed) && rules->enemy_speed > 0.0f &&
        finite_float(rules->player_radius) && rules->player_radius > 0.0f &&
        finite_float(rules->enemy_radius) && rules->enemy_radius > 0.0f &&
        finite_float(rules->melee_range) && rules->melee_range > 0.0f &&
        finite_float(rules->enemy_range) && rules->enemy_range > 0.0f &&
        finite_float(rules->aggro_range) && rules->aggro_range > 0.0f &&
        finite_float(rules->checkpoint_radius) && rules->checkpoint_radius > 0.0f &&
        rules->player_health > 0u && rules->player_health <= 100u &&
        rules->enemy_health > 0u && rules->enemy_health <= 100u &&
        rules->player_attack_cooldown > 0u && rules->player_attack_cooldown <= 1000u &&
        rules->enemy_attack_cooldown > 0u && rules->enemy_attack_cooldown <= 1000u &&
        rules->enemy_attack_windup > 0u && rules->enemy_attack_windup <= 1000u;
}

int reaktorvagt_content_parse(ReaktorvagtContent *content, const uint8_t *data, size_t size)
{
    ReaktorvagtContent parsed;
    uint32_t obstacle_count;
    uint32_t index;
    size_t offset;

    if (content == NULL || data == NULL || size < REAKTORVAGT_CONTENT_HEADER_SIZE ||
        memcmp(data, "RAK1", 4u) != 0 || read_u32(data + 4u) != 1u ||
        read_u32(data + 12u) != 0u || read_u32(data + 136u) != 0u ||
        read_u32(data + 140u) != 0u) {
        return 0;
    }
    obstacle_count = read_u32(data + 8u);
    if (obstacle_count == 0u || obstacle_count > MOTOR_MAX_OBSTACLES ||
        size != REAKTORVAGT_CONTENT_HEADER_SIZE +
            (size_t)obstacle_count * REAKTORVAGT_CONTENT_OBSTACLE_SIZE) {
        return 0;
    }
    memset(&parsed, 0, sizeof(parsed));
    parsed.level.obstacle_count = obstacle_count;
    parsed.level.min_x = read_f32(data + 16u);
    parsed.level.max_x = read_f32(data + 20u);
    parsed.level.min_z = read_f32(data + 24u);
    parsed.level.max_z = read_f32(data + 28u);
    parsed.level.camera_offset_x = read_f32(data + 32u);
    parsed.level.camera_offset_y = read_f32(data + 36u);
    parsed.level.camera_offset_z = read_f32(data + 40u);
    parsed.level.camera_fit_radius = read_f32(data + 44u);
    parsed.player_spawn = read_vector(data + 48u);
    parsed.enemy_spawn = read_vector(data + 60u);
    parsed.checkpoint_spawn = read_vector(data + 72u);
    parsed.rules.player_speed = read_f32(data + 84u);
    parsed.rules.enemy_speed = read_f32(data + 88u);
    parsed.rules.player_radius = read_f32(data + 92u);
    parsed.rules.enemy_radius = read_f32(data + 96u);
    parsed.rules.melee_range = read_f32(data + 100u);
    parsed.rules.enemy_range = read_f32(data + 104u);
    parsed.rules.aggro_range = read_f32(data + 108u);
    parsed.rules.checkpoint_radius = read_f32(data + 112u);
    parsed.rules.player_health = read_u32(data + 116u);
    parsed.rules.enemy_health = read_u32(data + 120u);
    parsed.rules.player_attack_cooldown = read_u32(data + 124u);
    parsed.rules.enemy_attack_cooldown = read_u32(data + 128u);
    parsed.rules.enemy_attack_windup = read_u32(data + 132u);
    if (!finite_float(parsed.level.min_x) || !finite_float(parsed.level.max_x) ||
        !finite_float(parsed.level.min_z) || !finite_float(parsed.level.max_z) ||
        parsed.level.min_x >= parsed.level.max_x || parsed.level.min_z >= parsed.level.max_z ||
        !finite_float(parsed.level.camera_offset_x) ||
        !finite_float(parsed.level.camera_offset_y) || parsed.level.camera_offset_y <= 0.0f ||
        !finite_float(parsed.level.camera_offset_z) || parsed.level.camera_offset_z <= 0.0f ||
        !finite_float(parsed.level.camera_fit_radius) || parsed.level.camera_fit_radius <= 0.0f ||
        !motor_vector_finite(parsed.player_spawn) || !motor_vector_finite(parsed.enemy_spawn) ||
        !motor_vector_finite(parsed.checkpoint_spawn) || !valid_rules(&parsed.rules)) {
        return 0;
    }
    offset = REAKTORVAGT_CONTENT_HEADER_SIZE;
    for (index = 0; index < obstacle_count; index++) {
        MotorObstacle *obstacle = &parsed.level.obstacles[index];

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
            obstacle->min_z >= obstacle->max_z || obstacle->kind > MOTOR_OBSTACLE_PLATFORM) {
            return 0;
        }
        offset += REAKTORVAGT_CONTENT_OBSTACLE_SIZE;
    }
    if (!valid_spawn(&parsed.level, parsed.player_spawn, parsed.rules.player_radius) ||
        !valid_spawn(&parsed.level, parsed.enemy_spawn, parsed.rules.enemy_radius) ||
        !valid_spawn(&parsed.level, parsed.checkpoint_spawn, parsed.rules.player_radius)) {
        return 0;
    }
    *content = parsed;
    return 1;
}
