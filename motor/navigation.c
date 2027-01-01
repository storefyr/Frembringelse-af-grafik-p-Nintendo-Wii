#include "navigation.h"

#include <float.h>
#include <math.h>
#include <stddef.h>

#define MOTOR_NAVIGATION_EPSILON 0.001f

static float navigation_distance(MotorVector first, MotorVector second)
{
    float x = first.x - second.x;
    float z = first.z - second.z;

    return sqrtf(x * x + z * z);
}

int motor_navigation_next(const MotorLevel *level, MotorVector start, MotorVector target,
    float radius, MotorVector *next)
{
    MotorVector nodes[MOTOR_NAVIGATION_MAX_NODES];
    float distances[MOTOR_NAVIGATION_MAX_NODES];
    int next_node[MOTOR_NAVIGATION_MAX_NODES];
    uint8_t visited[MOTOR_NAVIGATION_MAX_NODES];
    uint32_t node_count = 2u;
    uint32_t index;
    uint32_t iteration;

    if (level == NULL || next == NULL || !motor_vector_finite(start) ||
        !motor_vector_finite(target) || !isfinite(radius) || radius < 0.0f ||
        motor_position_blocked(level, start.x, start.z, radius) ||
        motor_position_blocked(level, target.x, target.z, radius)) {
        return 0;
    }
    if (!motor_segment_blocked_radius(level, start, target, radius)) {
        *next = target;
        return 1;
    }
    nodes[0] = start;
    nodes[1] = target;
    for (index = 0; index < level->obstacle_count; index++) {
        const MotorObstacle *obstacle = &level->obstacles[index];
        float min_x;
        float max_x;
        float min_z;
        float max_z;
        MotorVector candidates[4];
        uint32_t corner;

        if (obstacle->kind == MOTOR_OBSTACLE_PLATFORM) {
            continue;
        }
        min_x = obstacle->min_x - radius - MOTOR_NAVIGATION_EPSILON;
        max_x = obstacle->max_x + radius + MOTOR_NAVIGATION_EPSILON;
        min_z = obstacle->min_z - radius - MOTOR_NAVIGATION_EPSILON;
        max_z = obstacle->max_z + radius + MOTOR_NAVIGATION_EPSILON;
        candidates[0].x = min_x;
        candidates[0].z = min_z;
        candidates[1].x = min_x;
        candidates[1].z = max_z;
        candidates[2].x = max_x;
        candidates[2].z = min_z;
        candidates[3].x = max_x;
        candidates[3].z = max_z;
        for (corner = 0; corner < 4u; corner++) {
            candidates[corner].y = 0.0f;
            if (node_count >= MOTOR_NAVIGATION_MAX_NODES) {
                return 0;
            }
            if (!motor_position_blocked(level, candidates[corner].x, candidates[corner].z, radius)) {
                nodes[node_count++] = candidates[corner];
            }
        }
    }
    for (index = 0; index < node_count; index++) {
        distances[index] = FLT_MAX;
        next_node[index] = -1;
        visited[index] = 0u;
    }
    distances[0] = 0.0f;
    next_node[0] = 0;
    for (iteration = 0; iteration < node_count; iteration++) {
        uint32_t current = node_count;
        float best = FLT_MAX;
        uint32_t candidate;

        for (index = 0; index < node_count; index++) {
            if (!visited[index] && distances[index] < best) {
                best = distances[index];
                current = index;
            }
        }
        if (current == node_count || current == 1u) {
            break;
        }
        visited[current] = 1u;
        for (candidate = 0; candidate < node_count; candidate++) {
            float cost;

            if (candidate == current || visited[candidate] ||
                motor_segment_blocked_radius(level, nodes[current], nodes[candidate], radius)) {
                continue;
            }
            cost = distances[current] + navigation_distance(nodes[current], nodes[candidate]);
            if (cost < distances[candidate]) {
                distances[candidate] = cost;
                next_node[candidate] = current == 0u ? (int)candidate : next_node[current];
            }
        }
    }
    if (next_node[1] < 0) {
        return 0;
    }
    *next = nodes[next_node[1]];
    return 1;
}
