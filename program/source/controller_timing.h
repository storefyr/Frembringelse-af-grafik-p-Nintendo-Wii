#ifndef STOPPORT_CONTROLLER_TIMING_H
#define STOPPORT_CONTROLLER_TIMING_H

#include <stdint.h>

typedef enum {
    CONTROLLER_TIMING_DISCONNECT,
    CONTROLLER_TIMING_RECONNECT,
    CONTROLLER_TIMING_COMPLETE
} ControllerTimingState;

typedef enum {
    CONTROLLER_PROBE_DISCONNECTED,
    CONTROLLER_PROBE_CONNECTING,
    CONTROLLER_PROBE_READY,
    CONTROLLER_PROBE_ERROR
} ControllerProbe;

typedef enum {
    CONTROLLER_ASSIGN_WAIT,
    CONTROLLER_ASSIGN_READY,
    CONTROLLER_ASSIGN_TIMEOUT
} ControllerAssignment;

#define CONTROLLER_ASSIGNMENT_MASK 0x7u
#define CONTROLLER_ASSIGNMENT_LIMIT_MS 2000u

typedef struct {
    ControllerTimingState state;
    uint32_t last_ready_ms;
    uint32_t link_ms;
    uint32_t disconnect_ms;
    uint32_t reconnect_ms;
    int valid;
} ControllerTiming;

void controller_timing_begin(ControllerTiming *timing, ControllerProbe probe, uint32_t now_ms);
int controller_timing_advance(ControllerTiming *timing, ControllerProbe probe, uint32_t now_ms);
ControllerAssignment controller_assignment_evaluate(uint32_t mask, uint32_t elapsed_ms);

#endif
