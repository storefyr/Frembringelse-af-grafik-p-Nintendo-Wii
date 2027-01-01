#include "measurement.h"

#include <stddef.h>
#include <string.h>

static void sift_down(uint32_t *values, size_t root, size_t count)
{
    for (;;) {
        size_t child = root * 2u + 1u;
        uint32_t temporary;

        if (child >= count) {
            return;
        }
        if (child + 1u < count && values[child] < values[child + 1u]) {
            child++;
        }
        if (values[root] >= values[child]) {
            return;
        }
        temporary = values[root];
        values[root] = values[child];
        values[child] = temporary;
        root = child;
    }
}

static void sort_u32(uint32_t *values, size_t count)
{
    size_t start;
    size_t end;

    if (count < 2u) {
        return;
    }
    for (start = count / 2u; start > 0u; start--) {
        sift_down(values, start - 1u, count);
    }
    for (end = count; end > 1u; end--) {
        uint32_t temporary = values[0];
        values[0] = values[end - 1u];
        values[end - 1u] = temporary;
        sift_down(values, 0, end - 1u);
    }
}

static uint32_t percentile(const uint32_t *values, size_t count, uint32_t percent)
{
    size_t rank;

    if (count == 0u) {
        return 0;
    }
    rank = (count * percent + 99u) / 100u;
    if (rank == 0u) {
        rank = 1u;
    }
    return values[rank - 1u];
}

void motor_measurement_init(MotorMeasurement *measurement)
{
    memset(measurement, 0, sizeof(*measurement));
}

void motor_measurement_add(MotorMeasurement *measurement, uint32_t work_us,
    int has_interval, uint32_t interval_us)
{
    if (measurement->complete) {
        return;
    }
    if (measurement->work_count < MOTOR_MEASUREMENT_CAPACITY) {
        measurement->work_samples[measurement->work_count++] = work_us;
        if (work_us > measurement->work_max_us) {
            measurement->work_max_us = work_us;
        }
    }
    if (has_interval && measurement->interval_count < MOTOR_MEASUREMENT_CAPACITY) {
        measurement->interval_samples[measurement->interval_count++] = interval_us;
        if (interval_us >= 40000u) {
            measurement->interval_long_count++;
        }
    }
}

void motor_measurement_summarize(MotorMeasurement *measurement)
{
    if (measurement->complete) {
        return;
    }
    sort_u32(measurement->work_samples, measurement->work_count);
    sort_u32(measurement->interval_samples, measurement->interval_count);
    measurement->work_p95_us = percentile(measurement->work_samples,
        measurement->work_count, 95u);
    measurement->work_p99_us = percentile(measurement->work_samples,
        measurement->work_count, 99u);
    measurement->interval_long_bp = measurement->interval_count == 0u ? 10000u :
        measurement->interval_long_count * 10000u / measurement->interval_count;
    measurement->complete = 1;
}
