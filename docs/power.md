# Rev 6 USB-C and RGB power

Use a USB **data** port. Both builds request 500 mA. GP2 keeps the lighting off until configuration, waits 40 ms for the reservoir and cuts power on suspend. A charger alone cannot configure the keyboard. This is 5 V Type-C current detection without USB PD.

| Advertised source | GP0 / GP1 | ILIM network | Approximate switch threshold | RGB dynamic budget | All 34 white at maximum request |
|---|---|---|---|---|---|
| Default or ambiguous | low / low | 100 kΩ | 232–306 mA | 150 mA | 31/255 |
| 1.5 A | high / low | 100 ∥ 33 kΩ | 956–1134 mA | 750 mA | 156/255 |
| 3 A | high / high | 100 ∥ 33 ∥ 56 kΩ | 1388–1600 mA | 1080 mA | 225/255 |

The firmware scales each frame before DMA, including Vial writes. Default mode also caps each channel at 80. Selected brightness, colour, active pixel count and the diffuser all affect appearance. Values above assume 12 mA per channel and exclude idle current. They are estimates. PWM peak current can exceed frame averages.

R12/R13 terminate CC1/CC2 separately. GP26 and GP27 sample through R14/R15. The [Type-C specification](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019_0.pdf) defines the source advertisements. Firmware accepts 720–1180 mV and 1350–2150 mV only with the other line at or below 150 mV. It requires 150 ms stable before raising the limit and drops on the next sample. The target sample interval is 5 ms. Check actual latency under display and USB traffic and verify ADC reference, leakage and transition margins on hardware.

F1 is a 1.5 A hold resettable fuse on the lighting branch. U3 is an active-high [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) current-limited switch with thermal protection. There is no whole-board eFuse. U5 supplies the MCU, flash and display directly from VBUS. R5, R18 and R19 hold enable and the selector gates low during reset. R4 sets the default limit. Q1 and Q2 add R16 and R17 in parallel. Threshold estimates use TI's equations with 1% resistors. A possible 1.6 A trip threshold does not increase the 1.5 A continuous rating. Do not use the switch as a brightness regulator.

C33 bypasses U3 input. C13 and the two 330 µF polymer capacitors are downstream of U3. Check inrush and pulsed loads on the actual cable. U2 requires at least 4.5 V. Measure both ends of the lighting plane, including changes from dark to full white.

## First board test

1. With power disconnected, inspect both sides under magnification. Verify the positive bands on C34 and C35 face J1. Verify R4 is 100 kΩ and R5 is 47 kΩ. Check VBUS, FUSED, +5V_LED and 3V3 for shorts to ground. Inspect U3 orientation and solder bridges.
2. Use a protected, metered USB data source. Start in BOOT mode. EN should be low and the LED rail should discharge. Stop if the controller heats, the source limits or the LEDs power up unexpectedly.
3. Flash Rev 6 and check enumeration. EN should rise to about 3.3 V. Measure IN at C33 and OUT at C13. Verify normal operation before adding the display, then repeat with the display connected.
4. Test all-white keys and matching edges, maximum display brightness, animations, recording and rapid mode changes. Measure total USB current, including startup, and scope C13 and the last pixel for droop. Stop on resets, flicker, limiting, excess heating or sustained draw above the advertised limit (500 mA on default ports). Check the data buffer has its rated supply. Reduce the firmware budget if required. Do not reduce R4 to get more brightness.
5. Suspend, resume and unplug. Verify EN drops on suspend and lighting recovers on resume. Measure pre-configuration and suspend current separately. The controller and OLED remain connected to power. These states require bench testing before claiming USB compliance.
6. Start at USB default. Repeat in both orientations on 1.5 A and 3 A data ports. Monitor GP0 and GP1, test a falling advertisement under load and verify that suspended and reset states return to low.
7. Validate overload response separately on a current-limited bench fixture with a controlled load. Do not short the rail or inject a second supply into USB.

Both UF2s request 500 mA. The limiter wraps the RP2040 WS2812 flush routine and relies on the vendor driver copying the frame into its DMA buffer. Recheck the linked driver table and rerun the test if changing QMK, Vial, LTO or the LED driver.
