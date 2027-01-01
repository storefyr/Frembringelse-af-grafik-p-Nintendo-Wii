#include "motor.h"

#include <math.h>
#include <string.h>

void motor_clock_init(MotorClock *clock)
{
    memset(clock, 0, sizeof(*clock));
}

uint32_t motor_clock_advance(MotorClock *clock, uint32_t elapsed_ms)
{
    uint64_t total = (uint64_t)clock->accumulator_ms + elapsed_ms;
    uint32_t steps = 0;

    while (total >= MOTOR_FIXED_STEP_MS && steps < MOTOR_MAX_CATCH_UP_STEPS) {
        total -= MOTOR_FIXED_STEP_MS;
        clock->tick++;
        steps++;
    }
    if (total >= MOTOR_FIXED_STEP_MS) {
        total %= MOTOR_FIXED_STEP_MS;
    }
    clock->accumulator_ms = (uint32_t)total;
    return steps;
}

float motor_clock_alpha(const MotorClock *clock)
{
    return (float)clock->accumulator_ms / (float)MOTOR_FIXED_STEP_MS;
}

float motor_ground_height(const MotorLevel *level, float x, float z)
{
    float height = 0.0f;
    uint32_t index;

    for (index = 0; index < level->obstacle_count; index++) {
        const MotorObstacle *obstacle = &level->obstacles[index];

        if (obstacle->kind == MOTOR_OBSTACLE_PLATFORM &&
            x >= obstacle->min_x && x <= obstacle->max_x &&
            z >= obstacle->min_z && z <= obstacle->max_z &&
            obstacle->max_y > height) {
            height = obstacle->max_y;
        }
    }
    return height;
}

void motor_body_init(MotorBody *body, const MotorLevel *level, MotorVector position,
    float radius, float height)
{
    memset(body, 0, sizeof(*body));
    body->radius = radius;
    body->height = height;
    body->position.x = position.x;
    body->position.z = position.z;
    body->position.y = motor_ground_height(level, position.x, position.z) + position.y;
    body->previous = body->position;
}

void motor_body_begin_step(MotorBody *body)
{
    body->previous = body->position;
}

int motor_position_blocked(const MotorLevel *level, float x, float z, float radius)
{
    uint32_t index;

    if (x - radius < level->min_x || x + radius > level->max_x ||
        z - radius < level->min_z || z + radius > level->max_z) {
        return 1;
    }
    for (index = 0; index < level->obstacle_count; index++) {
        const MotorObstacle *obstacle = &level->obstacles[index];

        if (obstacle->kind != MOTOR_OBSTACLE_PLATFORM &&
            x + radius > obstacle->min_x && x - radius < obstacle->max_x &&
            z + radius > obstacle->min_z && z - radius < obstacle->max_z) {
            return 1;
        }
    }
    return 0;
}

void motor_move_body(const MotorLevel *level, MotorBody *body, float delta_x, float delta_z)
{
    float x = body->position.x;
    float z = body->position.z;
    float desired_x = x + delta_x;
    float desired_z = z + delta_z;

    if (!motor_position_blocked(level, desired_x, desired_z, body->radius)) {
        x = desired_x;
        z = desired_z;
    } else if (!motor_position_blocked(level, desired_x, z, body->radius)) {
        x = desired_x;
    } else if (!motor_position_blocked(level, x, desired_z, body->radius)) {
        z = desired_z;
    }
    body->position.x = x;
    body->position.z = z;
    body->position.y = motor_ground_height(level, x, z);
}

float motor_distance_squared_xz(MotorVector first, MotorVector second)
{
    float x = first.x - second.x;
    float z = first.z - second.z;

    return x * x + z * z;
}

MotorVector motor_interpolate(MotorVector previous, MotorVector current, float alpha)
{
    MotorVector result;

    result.x = previous.x + (current.x - previous.x) * alpha;
    result.y = previous.y + (current.y - previous.y) * alpha;
    result.z = previous.z + (current.z - previous.z) * alpha;
    return result;
}

int motor_vector_finite(MotorVector value)
{
    return isfinite(value.x) && isfinite(value.y) && isfinite(value.z);
}
