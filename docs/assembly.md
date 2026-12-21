# Assembly guide

Parts and tools are listed in the [README](../README.md#what-you-need). Read a step to the end before starting it.
The pictures are renders of the design files.

"Top" is the side with the keys and LEDs. The RP2040-Zero goes on the **bottom**.

## 1. Bottom side: small parts

![Bottom of the PCB with diodes and the buffer chip](images/pcb-bottom-smd.jpg)

1. D1–D12. All 12 face the same way: stripe (cathode) as in the picture, where the USB edge is at the top.
   The board has no polarity marks yet, so check before soldering.
2. C14, R1 and U2. U2 only fits one way round.

## 2. Top side: LEDs and the rest

![Top of the PCB with LEDs and capacitors](images/pcb-top-smd.jpg)

1. LED1–LED12. The four pads are different sizes, which fixes the orientation: pin 1 is DIN, see the
   datasheet drawing. They melt easily: use low heat (about 300 °C
   on an iron, brief touches) and flux.
2. C1–C13 and F1.
3. R2 and R3, unless your OLED module already has pull-up resistors on SDA and SCL.

## 3. RP2040-Zero

![Bottom of the PCB with the RP2040-Zero fitted](images/pcb-bottom.jpg)

1. Lay it flat on the bottom side, USB-C towards the board edge, **buttons facing away from the PCB**.
2. Solder it with short pieces of wire or bare pins through the holes, no header.
3. Trim the top side to under 1.5 mm. The OLED sits just above it.

## 4. First test

Check with a multimeter that 5V and 3V3 are not shorted to GND. Then:

1. Hold BOOT and plug in USB. A drive called `RPI-RP2` appears.
2. Copy [`macropad_4x3_vial.uf2`](../production/macropad_4x3_vial.uf2) to it. The pad restarts by itself.
3. All 12 LEDs should light. If they stop part way, the fault is at the first dark LED or the one before it.
4. Bridge the two pads of each switch with tweezers: each one should type its shortcut. (Lock really locks the PC.)

Fix anything wrong now. The LEDs and diodes are hard to reach later.

## 5. Heat-set inserts

![Underside of the plate with its four insert bosses](images/plate-print.jpg)

1. Lay the plate face down on something flat and heat-proof.
2. Set the iron to about 220 °C for PLA or 245 °C for PETG.
3. Rest an insert on a boss and let the heat sink it, flush with the top of the boss. Hardly push: there is only
   1.4 mm of plastic between the hole and the visible face.
4. Let it cool, then check that a screw turns in freely.

## 6. OLED

1. On the module, move the two 0 Ω links to the I²C position, connect **DC to GND**, and leave CS unconnected.
2. Remove the white connector on its back so it fits above the PCB.
3. Solder on five 60 mm wires:

   | J1 pad | Module pin |
   | --- | --- |
   | 1 (square) | RST |
   | 2 | GND |
   | 3 | VCC (3.3 V) |
   | 4 | SDA (DIN) |
   | 5 | SCL (CLK) |

4. Push the glass into the plate window from below, flush with the face, and tape or glue the module's edges.

The case assumes glass about 1.5 mm thick. If yours differs, shim the module.

## 7. Encoder, switches and plate

1. Solder the encoder on the top side, including its two side tabs.
2. Clip all 12 switches into the plate, pins towards the USB edge.
3. Feed the OLED wires through J1 from the top and lower the plate onto the PCB. Check that no switch pin is bent.
4. Solder two opposite corner switches, check that the plate is level, then solder the rest.
5. Solder the J1 wires from the bottom and trim them.
6. Plug in. The screen should show the key legend. If it is upside down, use **Flip** in the settings menu; if the knob
   runs backwards, use **Knob dir**.

## 8. Close the case

![Underside with four screws and two button holes](images/bottom.jpg)

1. Lower the assembly into the tray, USB-C end first.
2. Fit the four M2 x 10 screws from below. Finger-tight plus a little: the inserts are in plastic.
3. Stick the feet in their recesses, push on the keycaps, then the knob.

The two small holes underneath reach the RP2040-Zero's BOOT and RESET buttons with a paperclip, for reflashing without
opening the case.

## Something is wrong

| Problem | Check |
| --- | --- |
| No USB drive | Charge-only cable; BOOT must be held while plugging in |
| No LEDs | U2 and R1 joints, F1, first LED orientation; lights may be off (FN + row 3, key 2) |
| LEDs stop part way | The first dark LED or the one before it |
| Blank screen | Module links moved to I²C, DC tied to GND, SDA and SCL not swapped |
| One key dead | Its diode direction and the switch joints |
| A whole row or column dead | RP2040-Zero joints (pin table in [hardware.md](hardware.md)) |
