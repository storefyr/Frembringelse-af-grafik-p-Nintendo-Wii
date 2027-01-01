#ifndef IOS249KONTROL_RELOAD_H
#define IOS249KONTROL_RELOAD_H

#define IOS249KONTROL_EMISMATCH (-3102)

int ios249kontrol_reload_result(int call_result, int actual_version, int expected_version);
int ios249kontrol_restore_needed(int original_version, int current_version);
int ios249kontrol_deadline_exceeded(unsigned elapsed_ms, unsigned timeout_ms);

#endif
