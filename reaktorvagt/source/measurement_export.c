#include "measurement_export.h"

#include <string.h>

typedef struct {
    uint8_t *destination;
    size_t offset;
} ExportWriter;

static void write_bytes(ExportWriter *writer, const void *data, size_t size)
{
    memcpy(writer->destination + writer->offset, data, size);
    writer->offset += size;
}

static void write_u32(ExportWriter *writer, uint32_t value)
{
    uint8_t data[4];

    data[0] = (uint8_t)(value >> 24);
    data[1] = (uint8_t)(value >> 16);
    data[2] = (uint8_t)(value >> 8);
    data[3] = (uint8_t)value;
    write_bytes(writer, data, sizeof(data));
}

static void write_u64(ExportWriter *writer, uint64_t value)
{
    write_u32(writer, (uint32_t)(value >> 32));
    write_u32(writer, (uint32_t)value);
}

static void write_memory(ExportWriter *writer, const ReaktorvagtExportMemory *memory)
{
    write_u32(writer, memory->mem1_arena);
    write_u32(writer, memory->mem2_arena);
    write_u32(writer, memory->mem1_free);
    write_u32(writer, memory->mem2_free);
    write_u32(writer, memory->heap_used);
    write_u32(writer, memory->heap_free);
}

static void write_series(ExportWriter *writer, const MotorMeasurementSeries *series)
{
    uint32_t index;

    for (index = 0; index < MOTOR_MEASUREMENT_SERIES_CAPACITY; index++) {
        write_u32(writer, series->values[index]);
    }
    write_u32(writer, series->count);
    write_u32(writer, series->maximum);
}

size_t reaktorvagt_export_size(const MotorMeasurement *measurement)
{
    if (measurement == NULL ||
        measurement->work_count > MOTOR_MEASUREMENT_CAPACITY ||
        measurement->interval_count > MOTOR_MEASUREMENT_CAPACITY) {
        return 0u;
    }
    return REAKTORVAGT_EXPORT_HEADER_SIZE +
        (size_t)(measurement->work_count + measurement->interval_count) * 4u;
}

int reaktorvagt_export_write(uint8_t *destination, size_t capacity,
    const MotorMeasurement *measurement, const ReaktorvagtExportMetadata *metadata)
{
    ExportWriter writer;
    size_t required;
    uint32_t index;

    if (destination == NULL || measurement == NULL || metadata == NULL ||
        !measurement->complete || metadata->build_id == 0u ||
        metadata->warm_reload_series.count > MOTOR_MEASUREMENT_SERIES_CAPACITY ||
        metadata->release_series.count > MOTOR_MEASUREMENT_SERIES_CAPACITY) {
        return 0;
    }
    required = reaktorvagt_export_size(measurement);
    if (required == 0u || capacity < required) {
        return 0;
    }
    memset(destination, 0, REAKTORVAGT_EXPORT_HEADER_SIZE);
    writer.destination = destination;
    writer.offset = 0u;
    write_bytes(&writer, "RVM1", 4u);
    write_u32(&writer, REAKTORVAGT_EXPORT_VERSION);
    write_u32(&writer, REAKTORVAGT_EXPORT_HEADER_SIZE);
    write_u64(&writer, metadata->build_id);
    write_bytes(&writer, metadata->disc_id, sizeof(metadata->disc_id));
    write_u32(&writer, (uint32_t)measurement->complete);
    write_u32(&writer, measurement->work_count);
    write_u32(&writer, measurement->interval_count);
    write_u32(&writer, measurement->work_p95_us);
    write_u32(&writer, measurement->work_p99_us);
    write_u32(&writer, measurement->work_max_us);
    write_u32(&writer, measurement->interval_long_count);
    write_u32(&writer, measurement->interval_long_ppm);
    write_u32(&writer, measurement->work_fnv1a);
    write_u32(&writer, measurement->interval_fnv1a);
    write_u32(&writer, metadata->frame_count);
    write_u32(&writer, metadata->cold_load_ms);
    write_u32(&writer, metadata->warm_reload_ms);
    write_u32(&writer, metadata->release_ms);
    write_u32(&writer, metadata->reload_count);
    write_u32(&writer, (uint32_t)metadata->controller_channel);
    write_memory(&writer, &metadata->memory_initial);
    write_memory(&writer, &metadata->memory_min);
    write_series(&writer, &metadata->warm_reload_series);
    write_series(&writer, &metadata->release_series);
    if (writer.offset != 178u) {
        return 0;
    }
    writer.offset = REAKTORVAGT_EXPORT_HEADER_SIZE;
    for (index = 0; index < measurement->work_count; index++) {
        write_u32(&writer, measurement->work_samples[index]);
    }
    for (index = 0; index < measurement->interval_count; index++) {
        write_u32(&writer, measurement->interval_samples[index]);
    }
    return writer.offset == required;
}
