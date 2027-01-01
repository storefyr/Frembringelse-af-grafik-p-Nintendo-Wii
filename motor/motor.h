#ifndef MOTOR_MOTOR_H
#define MOTOR_MOTOR_H

#include <stdint.h>

#define MOTOR_MAX_OBSTACLES 16u
#define MOTOR_FIXED_STEP_MS 20u
#define MOTOR_MAX_CATCH_UP_STEPS 2u
#define MOTOR_OBSTACLE_SOLID 0u
#define MOTOR_OBSTACLE_LOW 1u
#define MOTOR_OBSTACLE_PLATFORM 2u
#define MOTOR_INPUT_LEFT (1u << 0)
#define MOTOR_INPUT_RIGHT (1u << 1)
#define MOTOR_INPUT_UP (1u << 2)
#define MOTOR_INPUT_DOWN (1u << 3)
#define MOTOR_INPUT_ATTACK (1u << 4)
#define MOTOR_INPUT_RESTART (1u << 5)

typedef struct {
    float x;
    float y;
    float z;
} MotorVector;

typedef struct {
    float min_x;
    float min_y;
    float min_z;
    float max_x;
    float max_y;
    float max_z;
    uint32_t kind;
} MotorObstacle;

typedef struct {
    uint32_t obstacle_count;
    MotorObstacle obstacles[MOTOR_MAX_OBSTACLES];
    float min_x;
    float max_x;
    float min_z;
    float max_z;
    float camera_offset_x;
    float camera_offset_y;
    float camera_offset_z;
    float camera_fit_radius;
} MotorLevel;

typedef struct {
    MotorVector position;
    MotorVector previous;
    float radius;
    float height;
    float base_y;
} MotorBody;

typedef struct {
    uint32_t accumulator_ms;
    uint32_t tick;
} MotorClock;

void motor_clock_init(MotorClock *clock);
uint32_t motor_clock_advance(MotorClock *clock, uint32_t elapsed_ms);
float motor_clock_alpha(const MotorClock *clock);
void motor_body_init(MotorBody *body, const MotorLevel *level, MotorVector position,
    float radius, float height);
void motor_body_begin_step(MotorBody *body);
float motor_ground_height(const MotorLevel *level, float x, float z);
int motor_position_blocked(const MotorLevel *level, float x, float z, float radius);
int motor_segment_blocked(const MotorLevel *level, MotorVector start, MotorVector end);
int motor_segment_blocked_radius(const MotorLevel *level, MotorVector start, MotorVector end,
    float radius);
void motor_move_body(const MotorLevel *level, MotorBody *body, float delta_x, float delta_z);
float motor_distance_squared_xz(MotorVector first, MotorVector second);
MotorVector motor_interpolate(MotorVector previous, MotorVector current, float alpha);
int motor_vector_finite(MotorVector value);

#endif
