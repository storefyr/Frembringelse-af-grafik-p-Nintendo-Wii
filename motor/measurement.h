#ifndef MOTOR_MEASUREMENT_H
#define MOTOR_MEASUREMENT_H

#include <stdint.h>

#define MOTOR_MEASUREMENT_CAPACITY 6000u

typedef struct {
    uint32_t work_samples[MOTOR_MEASUREMENT_CAPACITY];
    uint32_t interval_samples[MOTOR_MEASUREMENT_CAPACITY];
    uint32_t work_count;
    uint32_t interval_count;
    uint32_t work_p95_us;
    uint32_t work_p99_us;
    uint32_t work_max_us;
    uint32_t interval_long_count;
    uint32_t interval_long_bp;
    int complete;
} MotorMeasurement;

void motor_measurement_init(MotorMeasurement *measurement);
void motor_measurement_add(MotorMeasurement *measurement, uint32_t work_us,
    int has_interval, uint32_t interval_us);
void motor_measurement_summarize(MotorMeasurement *measurement);

#endif
