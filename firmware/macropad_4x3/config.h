// Copyright 2026 MattSG
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

// Double-tap RESET (pin hole in the tray floor) to enter the UF2 bootloader.
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET_TIMEOUT 500U

// Waveshare 1.54" SSD1309 OLED on I2C0 (GP4 SDA, GP5 SCL), DC tied low = 0x3C, RES# on GP28.
#define I2C_DRIVER I2CD0
#define I2C1_SDA_PIN GP4
#define I2C1_SCL_PIN GP5
#define I2C1_CLOCK_SPEED 400000 // SSD1309 fast mode: smoother animation
#define OLED_DISPLAY_128X64
#define OLED_DISPLAY_ADDRESS 0x3C
#define OLED_RESET_PIN GP28
#define OLED_BRIGHTNESS 96
#define OLED_TIMEOUT 120000     // starfield after 30 s idle, blank after 2 min (burn-in)
#define OLED_UPDATE_INTERVAL 33 // ~30 fps is plenty for the key map

// Knob push switch: GP8 to GND, read as matrix [3, 0] by matrix.c.
#define KNOB_SWITCH_PIN GP8

#define TAPPING_TERM 200

#define ENCODER_MAP_KEY_DELAY 10 // hold each knob "key" long enough for Windows to see it

#define USB_MAX_POWER_CONSUMPTION 500
