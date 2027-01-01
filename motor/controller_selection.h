#ifndef MOTOR_CONTROLLER_SELECTION_H
#define MOTOR_CONTROLLER_SELECTION_H

#include <stdint.h>

#define MOTOR_CONTROLLER_CHANNEL_COUNT 4u

typedef struct {
    int pending_channel;
    int selected_channel;
} MotorControllerSelection;

void motor_controller_selection_init(MotorControllerSelection *selection);
int motor_controller_selection_advance(MotorControllerSelection *selection,
    const uint8_t *a_pressed, const uint8_t *ready, uint32_t channel_count);

#endif
