#include "measurement.h"

#include <stddef.h>
#include <string.h>

static int order_before(const uint32_t *values, uint32_t first, uint32_t second)
{
    if (values[first] != values[second]) {
        return values[first] < values[second];
    }
    return first < second;
}

static void sift_down(const uint32_t *values, uint32_t *order, size_t root, size_t count)
{
    for (;;) {
        size_t child = root * 2u + 1u;
        uint32_t temporary;

        if (child >= count) {
            return;
        }
        if (child + 1u < count && order_before(values, order[child], order[child + 1u])) {
            child++;
        }
        if (!order_before(values, order[root], order[child])) {
            return;
        }
        temporary = order[root];
        order[root] = order[child];
        order[child] = temporary;
        root = child;
    }
}

static void sort_order(const uint32_t *values, uint32_t *order, size_t count)
{
    size_t start;
    size_t end;
    size_t index;

    for (index = 0; index < count; index++) {
        order[index] = (uint32_t)index;
    }
    if (count < 2u) {
        return;
    }
    for (start = count / 2u; start > 0u; start--) {
        sift_down(values, order, start - 1u, count);
    }
    for (end = count; end > 1u; end--) {
        uint32_t temporary = order[0];
        order[0] = order[end - 1u];
        order[end - 1u] = temporary;
        sift_down(values, order, 0, end - 1u);
    }
}

static uint32_t percentile(const uint32_t *values, const uint32_t *order,
    size_t count, uint32_t percent)
{
    size_t rank;

    if (count == 0u) {
        return 0;
    }
    rank = (count * percent + 99u) / 100u;
    if (rank == 0u) {
        rank = 1u;
    }
    return values[order[rank - 1u]];
}

static uint32_t hash_sample(uint32_t hash, uint32_t value)
{
    uint32_t index;

    for (index = 0; index < 4u; index++) {
        hash ^= value >> 24;
        hash *= 16777619u;
        value <<= 8;
    }
    return hash;
}

void motor_measurement_init(MotorMeasurement *measurement)
{
    memset(measurement, 0, sizeof(*measurement));
    measurement->work_fnv1a = 2166136261u;
    measurement->interval_fnv1a = 2166136261u;
}

void motor_measurement_add(MotorMeasurement *measurement, uint32_t work_us,
    int has_interval, uint32_t interval_us)
{
    if (measurement->complete) {
        return;
    }
    if (measurement->work_count < MOTOR_MEASUREMENT_CAPACITY) {
        measurement->work_samples[measurement->work_count++] = work_us;
        measurement->work_fnv1a = hash_sample(measurement->work_fnv1a, work_us);
        if (work_us > measurement->work_max_us) {
            measurement->work_max_us = work_us;
        }
    }
    if (has_interval && measurement->interval_count < MOTOR_MEASUREMENT_CAPACITY) {
        measurement->interval_samples[measurement->interval_count++] = interval_us;
        measurement->interval_fnv1a = hash_sample(measurement->interval_fnv1a, interval_us);
        if (interval_us >= 40000u) {
            measurement->interval_long_count++;
        }
    }
}

void motor_measurement_summarize(MotorMeasurement *measurement)
{
    uint64_t scaled;

    if (measurement->complete) {
        return;
    }
    sort_order(measurement->work_samples, measurement->work_order, measurement->work_count);
    measurement->work_p95_us = percentile(measurement->work_samples, measurement->work_order,
        measurement->work_count, 95u);
    measurement->work_p99_us = percentile(measurement->work_samples, measurement->work_order,
        measurement->work_count, 99u);
    if (measurement->interval_count == 0u) {
        scaled = 1000000u;
    } else {
        scaled = ((uint64_t)measurement->interval_long_count * 1000000u +
            measurement->interval_count / 2u) / measurement->interval_count;
    }
    measurement->interval_long_ppm = (uint32_t)scaled;
    measurement->complete = 1;
}

void motor_measurement_series_init(MotorMeasurementSeries *series)
{
    memset(series, 0, sizeof(*series));
}

void motor_measurement_series_add(MotorMeasurementSeries *series, uint32_t value)
{
    if (series->count >= MOTOR_MEASUREMENT_SERIES_CAPACITY) {
        return;
    }
    series->values[series->count++] = value;
    if (value > series->maximum) {
        series->maximum = value;
    }
}
