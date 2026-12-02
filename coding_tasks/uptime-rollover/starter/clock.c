#include <stdint.h>

int maintenance_due(uint32_t now, uint32_t last, uint32_t interval) {
    return now >= last + interval;
}
