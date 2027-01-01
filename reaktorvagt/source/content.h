#ifndef REAKTORVAGT_CONTENT_H
#define REAKTORVAGT_CONTENT_H

#include "game.h"

#include <stddef.h>
#include <stdint.h>

#define REAKTORVAGT_CONTENT_HEADER_SIZE 144u
#define REAKTORVAGT_CONTENT_OBSTACLE_SIZE 28u
#define REAKTORVAGT_MAX_ABS_COORDINATE 1000.0f
#define REAKTORVAGT_MAX_SPEED 100.0f
#define REAKTORVAGT_MAX_RADIUS 100.0f
#define REAKTORVAGT_MAX_RANGE 1000.0f

int reaktorvagt_content_parse(ReaktorvagtContent *content, const uint8_t *data, size_t size);

#endif
