# Rev 5 direct RP2040

Use the [assembly BOMs](pcba.md) and [full parts list](../production/board/Macropad-bom.csv). The controller, USB and current selection parts are common to all three cases. Do not fit a Zero, its headers or its old wiring. Use Rev 5 firmware only.

## Controller circuit

| Parts | What to verify before ordering |
| --- | --- |
| [U1 RP2040](https://jlcpcb.com/partdetail/C2040) | QFN-56, 7 mm, 0.4 mm pitch. Exposed pad 57 and TESTEN 19 go to ground. IOVDD, ADC_AVDD, USB_VDD and VREG_VIN use 3.3 V. VREG_VOUT 45 supplies DVDD 23 and 50. C36–44 are 100 nF, C45–46 are 1 µF. Seven vias connect the centre pad to ground. Inspect the pad by X-ray. |
| [U4 W25Q16JVSSIQ](https://jlcpcb.com/partdetail/C131025) | 2 MiB, 3.3 V, 208 mil SOIC-8. CS, IO1, IO2, ground, IO0, CLK, IO3, VCC in pin order. C47 bypass, R10 pull-up, S1 through R9 for BOOTSEL. S2 resets RUN with R11 and C54. TP1/2/3 are SWCLK, SWDIO and ground. |
| [Y1 Abracon ABM8-272-T3](https://abracon.com/datasheets/ABM8-272-T3.pdf) | 12 MHz, 10 pF load, 3225. R8 is 1 kΩ. C48/C49 are 15 pF each, assuming 2.5 pF stray. Check frequency and oscillator startup across voltage and temperature. |
| [U5 AP2112K-3.3](https://www.diodes.com/datasheet/download/AP2112.pdf) | SOT-23-5. IN and EN on VBUS, 2 ground, 4 open, 5 output. C50 and C51 1 µF. Check effective capacitance under bias and regulator temperature with OLED lit. |
| [J2 HRO TYPE-C-31-M-12](https://www.krhro.com/Product-Details/726.html) | Both D+ pads join, both D− pads join. R6/R7 are 27 Ω near U1. Separate 5.1 kΩ Rd on each CC, 10 kΩ series into each ADC. SBU open, shield grounded. The local STEP is an 8.94 × 7.35 × 3.16 mm shell approximation without pins or stakes. |
| [U6/U7 USBLC6-2SC6](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) | ST SOT-23-6. Channels 1/6 and 3/4 protect data and CC respectively on the two packages. Pin 2 ground and pin 5 VBUS. C52/C53 bypass. |
| [U3 TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) | DBV active high. Input, ground, enable, unused open-drain fault, ILIM, output. Q1/Q2 are 2N7002 with gate, source, drain on 1, 2, 3. See [power](power.md). |

Compare with the [Raspberry Pi reference design](https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf) and [pin list](hardware.md). Run KiCad 10 Python on `pcb/check_pins.py` to compare every electrical footprint with the expected pad nets, including the key matrix, both LED types and NC pads. The schematic is generated from the board with passive pins. ERC alone cannot validate pin function.

## Sourcing and release checks

The [Abracon crystal](https://jlcpcb.com/partdetail/AbraconLlc-ABM8_272T3/C20625731) is approved for RP2040. Use [Murata C0G capacitors](https://jlcpcb.com/partdetail/MurataElectronics-GJM1555C1H150JB01D/C88877) and [UNI-ROYAL 56 kΩ](https://www.lcsc.com/product-detail/C25796.html) for R17. The BOM uses catalogue IDs for each factory placement. Verify live quantities and preview both sides before paying. The exact side emitters, hot-swap sockets, tactile switch height, connector stakes and crystal specification deserve particular attention. Similar-looking parts can have different pinouts. The panel and printed parts are revision-specific.

Bench-test both cable orientations, flash boot and recovery, SWD, the crystal, all keys and encoder directions, display reset, USB suspend and the [power transitions](power.md). Check the actual stack-up and USB impedance with the fabricator. KiCad clearance checks do not measure signal integrity or prove USB compliance.
