#include "camera.h"

#include <math.h>

static float vector_dot(const StopCameraVector *first, const StopCameraVector *second)
{
    return first->x * second->x + first->y * second->y + first->z * second->z;
}

static void vector_normalize(StopCameraVector *vector)
{
    float length = sqrtf(vector_dot(vector, vector));

    vector->x /= length;
    vector->y /= length;
    vector->z /= length;
}

static void update_view(StopCamera *camera)
{
    StopCameraVector up = {0.0f, 1.0f, 0.0f};
    StopCameraVector look = {
        camera->position.x - camera->target.x,
        camera->position.y - camera->target.y,
        camera->position.z - camera->target.z
    };
    StopCameraVector right;
    StopCameraVector corrected_up;

    vector_normalize(&look);
    right.x = up.y * look.z - up.z * look.y;
    right.y = up.z * look.x - up.x * look.z;
    right.z = up.x * look.y - up.y * look.x;
    vector_normalize(&right);
    corrected_up.x = look.y * right.z - look.z * right.y;
    corrected_up.y = look.z * right.x - look.x * right.z;
    corrected_up.z = look.x * right.y - look.y * right.x;
    camera->view[0][0] = right.x;
    camera->view[0][1] = right.y;
    camera->view[0][2] = right.z;
    camera->view[0][3] = -vector_dot(&camera->position, &right);
    camera->view[1][0] = corrected_up.x;
    camera->view[1][1] = corrected_up.y;
    camera->view[1][2] = corrected_up.z;
    camera->view[1][3] = -vector_dot(&camera->position, &corrected_up);
    camera->view[2][0] = look.x;
    camera->view[2][1] = look.y;
    camera->view[2][2] = look.z;
    camera->view[2][3] = -vector_dot(&camera->position, &look);
}

void stop_camera_init(StopCamera *camera, float aspect)
{
    camera->aspect = aspect;
    camera->tan_half_fov = 0.577350269f;
}

void stop_camera_update(StopCamera *camera, const StopLevel *level,
    const StopCameraVector *players, uint32_t active_mask)
{
    uint32_t index;
    uint32_t active = 0;
    float spread_squared = 0.0f;
    float fit = 1.0f;

    camera->target.x = 0.0f;
    camera->target.y = 0.0f;
    camera->target.z = 0.0f;
    for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
        if (active_mask & (1u << index)) {
            camera->target.x += players[index].x;
            camera->target.y += players[index].y;
            camera->target.z += players[index].z;
            active++;
        }
    }
    if (active != 0u) {
        camera->target.x /= (float)active;
        camera->target.y /= (float)active;
        camera->target.z /= (float)active;
        for (index = 0; index < STOPPORT_PLAYER_COUNT; index++) {
            if (active_mask & (1u << index)) {
                float x = players[index].x - camera->target.x;
                float z = players[index].z - camera->target.z;
                float distance_squared = x * x + z * z;

                if (distance_squared > spread_squared) {
                    spread_squared = distance_squared;
                }
            }
        }
        if (spread_squared > level->camera_fit_radius * level->camera_fit_radius) {
            fit = sqrtf(spread_squared) / level->camera_fit_radius;
        }
    } else {
        camera->target.x = (level->min_x + level->max_x) * 0.5f;
        camera->target.y = 1.0f;
        camera->target.z = (level->min_z + level->max_z) * 0.5f;
    }
    camera->position.x = camera->target.x + level->camera_offset_x * fit;
    camera->position.y = camera->target.y + level->camera_offset_y * fit;
    camera->position.z = camera->target.z + level->camera_offset_z * fit;
    for (index = 0; index < level->obstacle_count; index++) {
        float ceiling = level->obstacles[index].max_y + 1.0f;

        if (camera->position.y < ceiling) {
            camera->position.y = ceiling;
        }
    }
    update_view(camera);
}

int stop_camera_point_inside(const StopLevel *level, const StopCameraVector *point)
{
    uint32_t index;

    for (index = 0; index < level->obstacle_count; index++) {
        const StopObstacle *obstacle = &level->obstacles[index];

        if (point->x > obstacle->min_x && point->x < obstacle->max_x &&
            point->y > obstacle->min_y && point->y < obstacle->max_y &&
            point->z > obstacle->min_z && point->z < obstacle->max_z) {
            return 1;
        }
    }
    return 0;
}

static int ray_obstacle(const StopCameraVector *origin, const StopCameraVector *direction,
    const StopObstacle *obstacle, float *enter)
{
    float minimum = 0.0f;
    float maximum = 1.0f;
    float origins[3] = {origin->x, origin->y, origin->z};
    float directions[3] = {direction->x, direction->y, direction->z};
    float minima[3] = {obstacle->min_x, obstacle->min_y, obstacle->min_z};
    float maxima[3] = {obstacle->max_x, obstacle->max_y, obstacle->max_z};
    uint32_t axis;

    for (axis = 0; axis < 3u; axis++) {
        float first;
        float second;

        if (fabsf(directions[axis]) < 0.000001f) {
            if (origins[axis] < minima[axis] || origins[axis] > maxima[axis]) {
                return 0;
            }
            continue;
        }
        first = (minima[axis] - origins[axis]) / directions[axis];
        second = (maxima[axis] - origins[axis]) / directions[axis];
        if (first > second) {
            float temporary = first;
            first = second;
            second = temporary;
        }
        if (first > minimum) {
            minimum = first;
        }
        if (second < maximum) {
            maximum = second;
        }
        if (minimum > maximum) {
            return 0;
        }
    }
    *enter = minimum;
    return maximum >= 0.0f && minimum <= 1.0f;
}

int stop_camera_ray_hit(const StopLevel *level, const StopCameraVector *origin,
    const StopCameraVector *target, int occlusion_only, float *nearest)
{
    StopCameraVector direction = {
        target->x - origin->x,
        target->y - origin->y,
        target->z - origin->z
    };
    float best = 2.0f;
    uint32_t index;

    for (index = 0; index < level->obstacle_count; index++) {
        const StopObstacle *obstacle = &level->obstacles[index];
        float enter;

        if (occlusion_only && obstacle->kind == 2u) {
            continue;
        }
        if (ray_obstacle(origin, &direction, obstacle, &enter) && enter < best) {
            best = enter;
        }
    }
    *nearest = best;
    return best <= 1.0f;
}

int stop_camera_center_in_frustum(const StopCamera *camera, float x, float y, float z)
{
    float view_x = camera->view[0][0] * x + camera->view[0][1] * y +
        camera->view[0][2] * z + camera->view[0][3];
    float view_y = camera->view[1][0] * x + camera->view[1][1] * y +
        camera->view[1][2] * z + camera->view[1][3];
    float view_z = camera->view[2][0] * x + camera->view[2][1] * y +
        camera->view[2][2] * z + camera->view[2][3];
    float depth = -view_z;
    float x_limit;
    float y_limit;

    if (depth <= 0.1f || depth >= 100.0f) {
        return 0;
    }
    y_limit = depth * camera->tan_half_fov;
    x_limit = y_limit * camera->aspect;
    return fabsf(view_x) <= x_limit && fabsf(view_y) <= y_limit;
}
