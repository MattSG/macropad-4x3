#pragma once
#include <stdint.h>
extern uint32_t emu_ms;
static inline uint16_t timer_read(void) { return (uint16_t)emu_ms; }
static inline uint32_t timer_read32(void) { return emu_ms; }
static inline uint16_t timer_elapsed(uint16_t t) { return (uint16_t)((uint16_t)emu_ms - t); }
static inline uint32_t timer_elapsed32(uint32_t t) { return emu_ms - t; }
#define timer_expired32(current, future) ((uint32_t)(current) - (uint32_t)(future) < UINT32_MAX / 2)
