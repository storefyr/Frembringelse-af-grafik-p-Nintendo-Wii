#include "controller_selection.h"

#include <stddef.h>

void motor_controller_selection_init(MotorControllerSelection *selection)
{
    selection->pending_channel = -1;
    selection->selected_channel = -1;
}

int motor_controller_selection_advance(MotorControllerSelection *selection,
    const uint8_t *a_pressed, const uint8_t *ready, uint32_t channel_count)
{
    uint32_t index;

    if (selection == NULL || a_pressed == NULL || ready == NULL ||
        channel_count == 0u || channel_count > MOTOR_CONTROLLER_CHANNEL_COUNT) {
        return 0;
    }
    if (selection->selected_channel >= 0) {
        return 1;
    }
    for (index = 0; index < channel_count; index++) {
        if (a_pressed[index]) {
            selection->pending_channel = (int)index;
        }
    }
    if (selection->pending_channel >= 0 &&
        selection->pending_channel < (int)channel_count &&
        ready[selection->pending_channel]) {
        selection->selected_channel = selection->pending_channel;
        return 1;
    }
    return 0;
}
