# Rev 4 USB and LED power

**Use a USB data port capable of 500 mA and the matching Rev 4 UF2.** A charge-only cable cannot configure the keyboard. The controller and display run independently of the switched lighting branch.

## Where the current goes

VBUS feeds F1 (0.5 A hold PTC), then U3 ([TPS2553DBVR](https://www.ti.com/lit/ds/symlink/tps2553.pdf), pins and current-limit equations in sections 5 and 8). C33 bypasses IN. OUT feeds C13, U2 and all populated pixels via In2. Each pixel and U2 has 100 nF locally. C13 is a 47 µF nominal ceramic. Its effective capacitance falls under DC bias.

GP29 enables U3 after USB configuration. R5 holds it off at reset. USB deconfiguration and suspend switch the branch off. FAULT is an unused open-drain output. The PTC is a backup and cannot precisely limit LED current. Never bridge U3, F1 or the enable pin.

| Condition | LED branch estimate |
| --- | ---: |
| 30 unrestricted RGB pixels, white at 12 mA/channel | 1,080 mA plus idle |
| Old 80/255 setting alone, white | 339 mA plus idle |
| New frame cap, 30 white pixels at 35/255 | 148 mA plus idle |
| U3 threshold with R4 = 100 kΩ ±1% | approximately 232–306 mA |

The [key](https://www.tme.eu/Document/5fc48c8ad26fd0ea39de7670db3efc3e/SK6812MINI-012.pdf) and [edge](https://datasheet.lcsc.com/datasheet/pdf/138728e42f83d0a5f7461ae6eb415d7f.pdf?productCode=C5378737) parts use a nominal 12 mA per lit channel. The firmware sums the final 90 channel values and proportionally reduces them when the total exceeds 3,187. Dim effects pass unchanged. Bright white is deliberately dimmer than saturated colours. The common build counts all 30 positions even on Standard, so set Edge to Off there. The [test](../firmware/tools/test_led_budget.c) checks the integer bound and unchanged dim frames.

Using TI's formulas with resistance in kΩ gives 25230 / 101^1.016 at the low end and 22980 / 99^0.94 at the high end. Budget about 194 mA for everything outside the LED branch at the high threshold. This is available headroom, not a measurement of the RP2040-Zero and OLED. The switch limits the LED branch only. Its response is finite, and PWM peaks can be higher than frame averages. Neither a descriptor nor a PTC establishes whole-device USB compliance.

## First board test

1. With power disconnected, inspect both sides under magnification. Verify R4 is 100 kΩ and R5 is 47 kΩ. Check VBUS, FUSED, +5V_LED and 3V3 for shorts to ground. Inspect U3 orientation and solder bridges.
2. Use a protected, metered USB data source. Start in BOOT mode. EN should be low and the LED rail should discharge. Stop if the controller heats, the source limits or the LEDs power up unexpectedly.
3. Flash Rev 4 and check enumeration. EN should rise to about 3.3 V. Measure IN at C33 and OUT at C13. Verify normal operation before adding the display, then repeat with the display connected.
4. Test all-white keys and matching edges, maximum display brightness, animations, recording and rapid mode changes. Measure total USB current, including startup, and scope C13 and the last pixel for droop. Stop on resets, flicker, limiting, excess heating or sustained draw above 500 mA. Check the data buffer has its rated supply. Reduce the firmware budget if required. Do not reduce R4 to get more brightness.
5. Suspend, resume and unplug. Verify EN drops on suspend and lighting recovers on resume. Measure pre-configuration and suspend current separately. The controller module, onboard LED and OLED remain connected to power. These states require bench testing before claiming USB compliance.
6. Validate overload response separately on a current-limited bench fixture with a controlled load. Do not short the rail or inject a second supply into USB.

Both UF2s request 500 mA. The limiter wraps the RP2040 WS2812 flush routine and relies on the vendor driver copying the frame into its DMA buffer. Recheck the linked driver table and rerun the test if changing QMK, Vial, LTO or the LED driver.
