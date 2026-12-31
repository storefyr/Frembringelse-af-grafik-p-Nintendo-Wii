#include "controller_timing.h"

#include <stdio.h>

#define CHECK(condition) do { \
    if (!(condition)) { \
        fprintf(stderr, "controllertiming-test fejlede ved linje %d\n", __LINE__); \
        return 1; \
    } \
} while (0)

static int test_disconnect_and_reconnect(void)
{
    ControllerTiming timing;

    controller_timing_begin(&timing, CONTROLLER_PROBE_READY, 1000u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 1020u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 1040u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 1100u));
    CHECK(timing.state == CONTROLLER_TIMING_RECONNECT);
    CHECK(timing.disconnect_ms == 80u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 1120u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 1200u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 1220u));
    CHECK(timing.link_ms == 1200u);
    CHECK(controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 1300u));
    CHECK(timing.state == CONTROLLER_TIMING_COMPLETE);
    CHECK(timing.valid);
    CHECK(timing.reconnect_ms == 100u);
    return 0;
}

static int test_operator_delay_is_excluded(void)
{
    ControllerTiming timing;

    controller_timing_begin(&timing, CONTROLLER_PROBE_READY, 0u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 4980u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 5020u));
    CHECK(timing.disconnect_ms == 40u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 9000u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 9500u));
    CHECK(controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 9600u));
    CHECK(timing.valid);
    CHECK(timing.reconnect_ms == 100u);
    return 0;
}

static int test_direct_ready_is_invalid(void)
{
    ControllerTiming timing;

    controller_timing_begin(&timing, CONTROLLER_PROBE_READY, 0u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 20u));
    CHECK(controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 30u));
    CHECK(!timing.valid);
    CHECK(timing.reconnect_ms == UINT32_MAX);
    return 0;
}

static int test_failed_reconnect_attempt_restarts_link_time(void)
{
    ControllerTiming timing;

    controller_timing_begin(&timing, CONTROLLER_PROBE_READY, 0u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 20u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 30u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 40u));
    CHECK(timing.link_ms == UINT32_MAX);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 50u));
    CHECK(controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 80u));
    CHECK(timing.valid);
    CHECK(timing.reconnect_ms == 30u);
    return 0;
}

static int test_probe_error_invalidates_cycle(void)
{
    ControllerTiming timing;

    controller_timing_begin(&timing, CONTROLLER_PROBE_READY, 0u);
    CHECK(controller_timing_advance(&timing, CONTROLLER_PROBE_ERROR, 20u));
    CHECK(!timing.valid);
    CHECK(timing.disconnect_ms == UINT32_MAX);
    CHECK(timing.reconnect_ms == UINT32_MAX);
    return 0;
}

static int test_initial_not_ready_invalidates_cycle(void)
{
    ControllerTiming timing;

    controller_timing_begin(&timing, CONTROLLER_PROBE_CONNECTING, 0u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 20u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 30u));
    CHECK(controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 40u));
    CHECK(!timing.valid);
    CHECK(timing.reconnect_ms == UINT32_MAX);
    return 0;
}

static int test_new_cycle_resets_previous_result(void)
{
    ControllerTiming timing;

    controller_timing_begin(&timing, CONTROLLER_PROBE_READY, 0u);
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_DISCONNECTED, 20u));
    CHECK(!controller_timing_advance(&timing, CONTROLLER_PROBE_CONNECTING, 30u));
    CHECK(controller_timing_advance(&timing, CONTROLLER_PROBE_READY, 40u));
    CHECK(timing.valid);
    controller_timing_begin(&timing, CONTROLLER_PROBE_READY, 100u);
    CHECK(timing.state == CONTROLLER_TIMING_DISCONNECT);
    CHECK(timing.disconnect_ms == UINT32_MAX);
    CHECK(timing.reconnect_ms == UINT32_MAX);
    CHECK(timing.link_ms == UINT32_MAX);
    CHECK(timing.valid);
    return 0;
}

static int test_assignment_boundaries(void)
{
    CHECK(controller_assignment_evaluate(0u, 0u) == CONTROLLER_ASSIGN_WAIT);
    CHECK(controller_assignment_evaluate(0x7u, 2000u) == CONTROLLER_ASSIGN_READY);
    CHECK(controller_assignment_evaluate(0x7u, 2001u) == CONTROLLER_ASSIGN_TIMEOUT);
    CHECK(controller_assignment_evaluate(0x3u, 2000u) == CONTROLLER_ASSIGN_WAIT);
    CHECK(controller_assignment_evaluate(0x3u, 2001u) == CONTROLLER_ASSIGN_TIMEOUT);
    CHECK(controller_assignment_evaluate(0xfu, 2000u) == CONTROLLER_ASSIGN_WAIT);
    return 0;
}

int main(void)
{
    CHECK(test_assignment_boundaries() == 0);
    CHECK(test_disconnect_and_reconnect() == 0);
    CHECK(test_operator_delay_is_excluded() == 0);
    CHECK(test_direct_ready_is_invalid() == 0);
    CHECK(test_failed_reconnect_attempt_restarts_link_time() == 0);
    CHECK(test_probe_error_invalidates_cycle() == 0);
    CHECK(test_initial_not_ready_invalidates_cycle() == 0);
    CHECK(test_new_cycle_resets_previous_result() == 0);
    puts("Controllertimingtests: 8 tilfælde OK");
    return 0;
}
