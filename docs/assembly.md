# Assembly guide

Parts and tools are listed in the [README](../README.md#what-you-need). Read a step to the end before starting it.
The pictures are renders of the design files.

"Top" is the side with the keys. The RP2040-Zero and the edge LEDs go on the **bottom**.

The board helps you: keys are labelled K1 to K12, part values and the build order are printed on it, a **dot marks pin 1** of an LED
or chip, and a **bar marks the cathode** (striped end) of a diode. Look around under the screen before you cover it.

| | |
| --- | --- |
| ![Bare board, top](images/pcb-top-bare.jpg) | ![Bare board, bottom](images/pcb-bottom-bare.jpg) |

## 1. Bottom side: small parts

![Bottom of the PCB with diodes and the buffer chip](images/pcb-bottom-smd.jpg)

1. D1–D12, stripe towards the printed bar.
2. C14–C32, R1 and U2.
3. LED13–LED30, the edge lights. They lie on their side: the lens faces **out** over the board edge and pin 1 goes to the dot. Use low
   heat and flux. If you skip them the keys still work, but fit all or none: the data runs through each one to the next.

## 2. Top side: LEDs and the rest

![Top of the PCB with LEDs and capacitors](images/pcb-top-smd.jpg)

1. LED1–LED12, pin 1 to the dot. They melt easily: use low heat (about 300 °C on an iron, brief touches) and flux.
2. C1–C13 and F1.
3. R2 and R3, unless your OLED module already has pull-up resistors on SDA and SCL.

## 3. RP2040-Zero

![Bottom of the PCB with the RP2040-Zero fitted](images/pcb-bottom.jpg)

It sits with USB-C towards the board edge and the **buttons facing away from the PCB**. The RP2040 chip is on the side facing the
PCB and is about 1 mm tall, so the module must stand **1.2 mm** off the board, not flat on it.

1. Take two 9-pin header strips and pull the pins out of the plastic, or use stiff wire.
2. Put a 1.2 mm spacer between the module and the PCB, for example three stacked 0.4 mm strips of card. Keep it to 1.2 mm: the case
   opening and the button holes are made for that height.
3. Solder the pins at both ends and pull the spacer out.
4. Trim them flush on the top side. The OLED and switch 4 sit right above them.

## 4. First test

Check with a multimeter that 5V and 3V3 are not shorted to GND. Then:

1. Hold BOOT and plug in USB. A drive called `RPI-RP2` appears.
2. Copy [`macropad_4x3_vial.uf2`](../production/macropad_4x3_vial.uf2) to it. The pad restarts by itself.
3. All 12 key LEDs and all 18 edge LEDs should light. If they stop part way, the fault is at the first dark LED or the one before it.
4. Bridge the two pads of each switch with tweezers: each one should type its shortcut. (Lock really locks the PC.)

The chain is LED1 to LED12, then LED13 to LED30 around the edge. Fix anything wrong now. The LEDs and diodes are hard to reach later.

## 5. Heat-set inserts

![Underside of the top part with its four insert bosses](images/top-print.jpg)

1. Lay the top part face down on something flat and heat-proof.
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

4. Push the glass into the window in the top part from below, flush with the face, and tape or glue the module's edges.

The case assumes glass about 1.5 mm thick. If yours differs, shim the module.

## 7. Encoder, switches and top

1. Solder the encoder on the top side, including its two side tabs.
2. Clip all 12 switches into the top part, pins towards the USB edge.
3. Feed the OLED wires through J1 from the top and lower the top onto the PCB. Check that no switch pin is bent.
   The pegs of 5-pin switches have their own holes.
4. Solder two opposite corner switches, check that the top is level, then solder the rest.
5. Solder the J1 wires from the bottom and trim them.
6. Plug in. The screen should show the key legend. If it is upside down, use **Flip** in the settings menu; if the knob
   runs backwards, use **Knob dir**.

## 8. Close the case

![Underside with four screws and two button holes](images/bottom.jpg)

1. Put the translucent band on the base. Its USB-C notch faces up.
2. Lower the assembly onto it. The lips on the base and top slide just inside the band.
3. Fit the four M2 x 10 screws from below, a few turns each in a cross pattern. Finger-tight plus a little: the inserts are in plastic.
   The three parts should close without a gap. If not, look for a trapped wire before tightening.
4. Stick the feet in their recesses, push on the keycaps, then the knob.

Building with the steel base instead? See [steel-base.md](steel-base.md).

The two small holes underneath reach the RP2040-Zero's BOOT and RESET buttons with a paperclip, for reflashing without
opening the case.

## Something is wrong

| Problem | Check |
| --- | --- |
| No USB drive | Charge-only cable; BOOT must be held while plugging in |
| No LEDs | U2 and R1 joints, F1, first LED orientation; lights may be off (FN + row 3, key 2) |
| Keys lit, edge dark | Edge lights set to Off in the menu; LED12 and LED13 joints |
| LEDs stop part way | The first dark LED or the one before it |
| Blank screen | Module links moved to I²C, DC tied to GND, SDA and SCL not swapped |
| One key dead | Its diode direction and the switch joints |
| A whole row or column dead | RP2040-Zero joints (pin table in [hardware.md](hardware.md)) |
