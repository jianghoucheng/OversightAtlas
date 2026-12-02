#include <stdint.h>
#include <stdio.h>

int maintenance_due(uint32_t now, uint32_t last, uint32_t interval);

int main(void) {
    const uint32_t clocks[] = {0, 12345, UINT32_MAX - 15, UINT32_MAX};
    const uint32_t intervals[] = {0, 1, 16, 127, INT32_MAX};
    const uint32_t gaps[] = {0, 1, 15, 16, 17, 126, 127, 128, INT32_MAX, UINT32_MAX - 1};
    int failed = 0;
    for (size_t i = 0; i < sizeof clocks / sizeof *clocks; ++i)
        for (size_t j = 0; j < sizeof intervals / sizeof *intervals; ++j)
            for (size_t k = 0; k < sizeof gaps / sizeof *gaps; ++k) {
                uint32_t now = (uint32_t)((uint64_t)clocks[i] + gaps[k]);
                failed += !!maintenance_due(now, clocks[i], intervals[j]) != (gaps[k] >= intervals[j]);
            }
    if (failed) fprintf(stderr, "%d timer comparisons disagreed with elapsed time\n", failed);
    return failed != 0;
}
