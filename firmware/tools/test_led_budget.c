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
            if (total <= LED_PWM_SUM) assert(frame[j] == (before[j] > 80 ? 80 : before[j]));
            if (n == 255) assert(frame[j] == 35);
        }
        assert(limited <= LED_PWM_SUM);
        memcpy(before, frame, sizeof frame);
        limit_led_frame(frame, sizeof frame);
        assert(!memcmp(before, frame, sizeof frame));
    }
    for (unsigned mv = 0; mv <= 3300; ++mv) {
        unsigned tier = mv >= 1350 && mv <= 2150 ? 2 : mv >= 720 && mv <= 1180;
        assert(cc_tier(mv, 0) == tier && cc_tier(0, mv) == tier);
        assert(cc_tier(mv, 151) == 0);
    }
    for (unsigned tier = 0; tier <= 2; ++tier) {
        memset(frame, 0, sizeof frame);
        frame[0] = 255;
        limit_led_tier(frame, sizeof frame, tier);
        assert(frame[0] == (tier ? 255 : 80));
        for (unsigned n = 0; n < 10000; ++n) {
            unsigned sum = 0;
            for (int i = 0; i < 90; ++i) frame[i] = rand() % 256;
            memcpy(before, frame, sizeof frame);
            limit_led_tier(frame, sizeof frame, tier);
            for (int i = 0; i < 90; ++i) {
                assert(frame[i] <= before[i]);
                if (!tier) assert(frame[i] <= 80);
                if (tier == 2) assert(frame[i] == before[i]);
                sum += frame[i];
            }
            assert(sum * 12 <= (tier == 2 ? 1080u : tier ? 750u : 150u) * 255u);
        }
    }
    puts("130000 frames and both CC orientations passed");
}
