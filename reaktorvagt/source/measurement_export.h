#ifndef REAKTORVAGT_MEASUREMENT_EXPORT_H
#define REAKTORVAGT_MEASUREMENT_EXPORT_H

#include "measurement.h"

#include <stddef.h>
#include <stdint.h>

#define REAKTORVAGT_EXPORT_VERSION 1u
#define REAKTORVAGT_EXPORT_HEADER_SIZE 192u

typedef struct {
    uint32_t mem1_arena;
    uint32_t mem2_arena;
    uint32_t mem1_free;
    uint32_t mem2_free;
    uint32_t heap_used;
    uint32_t heap_free;
} ReaktorvagtExportMemory;

typedef struct {
    uint64_t build_id;
    char disc_id[6];
    uint32_t frame_count;
    uint32_t cold_load_ms;
    uint32_t warm_reload_ms;
    uint32_t release_ms;
    uint32_t reload_count;
    int32_t controller_channel;
    ReaktorvagtExportMemory memory_initial;
    ReaktorvagtExportMemory memory_min;
    MotorMeasurementSeries warm_reload_series;
    MotorMeasurementSeries release_series;
} ReaktorvagtExportMetadata;

size_t reaktorvagt_export_size(const MotorMeasurement *measurement);
int reaktorvagt_export_write(uint8_t *destination, size_t capacity,
    const MotorMeasurement *measurement, const ReaktorvagtExportMetadata *metadata);

#endif
