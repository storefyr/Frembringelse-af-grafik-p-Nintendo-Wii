#include <stdio.h>

#include "reload.h"

#define CHECK(condition) do { \
    if (!(condition)) { \
        printf("Fejl linje %d: %s\n", __LINE__, #condition); \
        return 1; \
    } \
} while (0)

int main(void)
{
    CHECK(ios249kontrol_reload_result(249, 249, 249) == 0);
    CHECK(ios249kontrol_reload_result(58, 58, 58) == 0);
    CHECK(ios249kontrol_reload_result(-1017, 249, 249) == -1017);
    CHECK(ios249kontrol_reload_result(249, 58, 249) == IOS249KONTROL_EMISMATCH);
    CHECK(ios249kontrol_reload_result(0, 0, 249) == IOS249KONTROL_EMISMATCH);
    CHECK(ios249kontrol_restore_needed(58, 58) == 0);
    CHECK(ios249kontrol_restore_needed(58, 249) == 1);
    CHECK(ios249kontrol_restore_needed(58, -1) == 1);
    CHECK(ios249kontrol_deadline_exceeded(4999u, 5000u) == 0);
    CHECK(ios249kontrol_deadline_exceeded(5000u, 5000u) == 1);
    CHECK(ios249kontrol_deadline_exceeded(5001u, 5000u) == 1);
    puts("IOS249Kontrol reloadtests: 11 tilfaelde OK");
    return 0;
}
