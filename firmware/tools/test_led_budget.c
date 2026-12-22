#include "../macropad_4x3/led_budget.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    uint8_t frame[90], before[90];
    for (unsigned n = 0; n < 100000; n++) {
        unsigned total = 0, limited = 0;
        for (int j = 0; j < 90; j++) {
            frame[j] = n < 256 ? n : rand() % 256;
            total += frame[j];
        }
        memcpy(before, frame, sizeof frame);
        limit_led_frame(frame, sizeof frame);
        for (int j = 0; j < 90; j++) {
            limited += frame[j];
            assert(frame[j] <= before[j]);
            if (total <= LED_PWM_SUM) assert(frame[j] == before[j]);
            if (n == 255) assert(frame[j] == 35);
        }
        assert(limited <= LED_PWM_SUM);
        memcpy(before, frame, sizeof frame);
        limit_led_frame(frame, sizeof frame);
        assert(!memcmp(before, frame, sizeof frame));
    }
    puts("100000 frame budget checks passed");
}
