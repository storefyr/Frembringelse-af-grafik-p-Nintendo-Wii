#ifndef MOTOR_NAVIGATION_H
#define MOTOR_NAVIGATION_H

#include "motor.h"

#define MOTOR_NAVIGATION_MAX_NODES (2u + 4u * MOTOR_MAX_OBSTACLES)

int motor_navigation_next(const MotorLevel *level, MotorVector start, MotorVector target,
    float radius, MotorVector *next);

#endif
