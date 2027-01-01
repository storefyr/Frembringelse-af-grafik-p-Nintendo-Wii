#ifndef REAKTORVAGT_CONTENT_H
#define REAKTORVAGT_CONTENT_H

#include "game.h"

#include <stddef.h>
#include <stdint.h>

#define REAKTORVAGT_CONTENT_HEADER_SIZE 144u
#define REAKTORVAGT_CONTENT_OBSTACLE_SIZE 28u

int reaktorvagt_content_parse(ReaktorvagtContent *content, const uint8_t *data, size_t size);

#endif
