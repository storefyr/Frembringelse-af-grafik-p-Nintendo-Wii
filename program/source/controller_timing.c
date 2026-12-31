#include "controller_timing.h"

ControllerAssignment controller_assignment_evaluate(uint32_t mask, uint32_t elapsed_ms)
{
    if (elapsed_ms > CONTROLLER_ASSIGNMENT_LIMIT_MS) {
        return CONTROLLER_ASSIGN_TIMEOUT;
    }
    if (mask == CONTROLLER_ASSIGNMENT_MASK) {
        return CONTROLLER_ASSIGN_READY;
    }
    return CONTROLLER_ASSIGN_WAIT;
}

void controller_timing_begin(ControllerTiming *timing, ControllerProbe probe, uint32_t now_ms)
{
    timing->state = CONTROLLER_TIMING_DISCONNECT;
    timing->last_ready_ms = now_ms;
    timing->link_ms = UINT32_MAX;
    timing->disconnect_ms = UINT32_MAX;
    timing->reconnect_ms = UINT32_MAX;
    timing->valid = probe == CONTROLLER_PROBE_READY;
}

static int finish_with_error(ControllerTiming *timing)
{
    timing->state = CONTROLLER_TIMING_COMPLETE;
    timing->disconnect_ms = UINT32_MAX;
    timing->reconnect_ms = UINT32_MAX;
    timing->valid = 0;
    return 1;
}

int controller_timing_advance(ControllerTiming *timing, ControllerProbe probe, uint32_t now_ms)
{
    if (probe == CONTROLLER_PROBE_ERROR) {
        return finish_with_error(timing);
    }
    if (timing->state == CONTROLLER_TIMING_COMPLETE) {
        return 1;
    }
    if (timing->state == CONTROLLER_TIMING_DISCONNECT) {
        if (probe == CONTROLLER_PROBE_READY) {
            timing->last_ready_ms = now_ms;
        } else if (probe == CONTROLLER_PROBE_DISCONNECTED) {
            timing->disconnect_ms = now_ms - timing->last_ready_ms;
            timing->state = CONTROLLER_TIMING_RECONNECT;
        }
        return 0;
    }
    if (probe == CONTROLLER_PROBE_DISCONNECTED) {
        timing->link_ms = UINT32_MAX;
    } else if (probe == CONTROLLER_PROBE_CONNECTING) {
        if (timing->link_ms == UINT32_MAX) {
            timing->link_ms = now_ms;
        }
    } else if (probe == CONTROLLER_PROBE_READY) {
        if (timing->link_ms != UINT32_MAX && timing->valid) {
            timing->reconnect_ms = now_ms - timing->link_ms;
        } else {
            timing->valid = 0;
        }
        timing->state = CONTROLLER_TIMING_COMPLETE;
        return 1;
    }
    return 0;
}
