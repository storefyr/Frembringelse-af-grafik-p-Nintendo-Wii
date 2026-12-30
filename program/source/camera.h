#ifndef STOPPORT_CAMERA_H
#define STOPPORT_CAMERA_H

#include "data.h"

typedef struct {
    float x;
    float y;
    float z;
} StopCameraVector;

typedef float StopCameraMatrix[3][4];

typedef struct {
    StopCameraVector position;
    StopCameraVector target;
    StopCameraMatrix view;
    float aspect;
    float tan_half_fov;
} StopCamera;

void stop_camera_init(StopCamera *camera, float aspect);
void stop_camera_update(StopCamera *camera, const StopLevel *level,
    const StopCameraVector *players, uint32_t active_mask);
int stop_camera_point_inside(const StopLevel *level, const StopCameraVector *point);
int stop_camera_ray_hit(const StopLevel *level, const StopCameraVector *origin,
    const StopCameraVector *target, int occlusion_only, float *nearest);
int stop_camera_center_in_frustum(const StopCamera *camera, float x, float y, float z);

#endif
