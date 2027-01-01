#include "reload.h"

int ios249kontrol_reload_result(int call_result, int actual_version, int expected_version)
{
    if (call_result < 0) {
        return call_result;
    }
    if (actual_version != expected_version) {
        return IOS249KONTROL_EMISMATCH;
    }
    return 0;
}

int ios249kontrol_restore_needed(int original_version, int current_version)
{
    return original_version != current_version;
}

int ios249kontrol_deadline_exceeded(unsigned elapsed_ms, unsigned timeout_ms)
{
    return elapsed_ms >= timeout_ms;
}
