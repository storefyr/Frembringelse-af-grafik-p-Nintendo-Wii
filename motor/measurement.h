#ifndef MOTOR_MEASUREMENT_H
#define MOTOR_MEASUREMENT_H

#include <stdint.h>

#define MOTOR_MEASUREMENT_CAPACITY 6000u
#define MOTOR_MEASUREMENT_SERIES_CAPACITY 3u

typedef struct {
    uint32_t values[MOTOR_MEASUREMENT_SERIES_CAPACITY];
    uint32_t count;
    uint32_t maximum;
} MotorMeasurementSeries;

typedef struct {
    uint32_t work_samples[MOTOR_MEASUREMENT_CAPACITY];
    uint32_t interval_samples[MOTOR_MEASUREMENT_CAPACITY];
    uint32_t work_order[MOTOR_MEASUREMENT_CAPACITY];
    uint32_t work_count;
    uint32_t interval_count;
    uint32_t work_p95_us;
    uint32_t work_p99_us;
    uint32_t work_max_us;
    uint32_t interval_long_count;
    uint32_t interval_long_ppm;
    uint32_t work_fnv1a;
    uint32_t interval_fnv1a;
    int complete;
} MotorMeasurement;

void motor_measurement_init(MotorMeasurement *measurement);
void motor_measurement_add(MotorMeasurement *measurement, uint32_t work_us,
    int has_interval, uint32_t interval_us);
void motor_measurement_summarize(MotorMeasurement *measurement);
void motor_measurement_series_init(MotorMeasurementSeries *series);
void motor_measurement_series_add(MotorMeasurementSeries *series, uint32_t value);

#endif
