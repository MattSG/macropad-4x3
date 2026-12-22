# Assembly guide

For all three [editions](../README.md). Edition 3 leaves this guide after step 6.

Parts and tools are listed in the [README](../README.md#parts). Read a step to the end before starting it.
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
2. C14, R1 and U2.
3. The 12 hot-swap sockets, before the RP2040-Zero, whose edge is close to one of them. The two barrels go into the board, the metal tabs
   on the pads. Press each socket flat while you solder it, and use plenty of solder: these joints take the force of every switch swap.
4. **Editions 2 and 3 only:** C15–C32 and LED13–LED30, the edge lights. The LEDs lie on their side: the lens faces **out** over the
   board edge and pin 1 goes to the dot. Use low heat and flux. Fit all or none, because the data runs through each one to the next.

For edition 1, leave the C15–C32 and LED13–LED30 pads empty.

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
4. Trim them flush on the top side. The OLED sits right above them.

## 4. First test

Check with a multimeter that 5V and 3V3 are not shorted to GND. Then:

1. Hold BOOT and plug in USB. A drive called `RPI-RP2` appears.
2. Copy [`macropad_4x3_vial.uf2`](../production/firmware/macropad_4x3_vial.uf2) to it. The pad restarts by itself.
3. All 12 key LEDs should light, and the 18 edge LEDs if fitted. If they stop part way, the fault is at the first dark LED or the one before it.
4. Push a switch into each socket from the top, or bridge the socket's two tabs with tweezers: each one should type its shortcut. (Lock really locks the PC.)

The chain is LED1 to LED12, then LED13 to LED30 around the edge. Fix anything wrong now. The LEDs and diodes are hard to reach later.

## 5. Heat-set inserts (editions 1 and 2)

![Underside of the top part with its four insert bosses](images/top-print.jpg)

1. Lay the top part face down on something flat and heat-proof.
2. Set the iron to about 220 °C for PLA or 245 °C for PETG.
3. Rest an insert on a boss and let the heat sink it, flush with the top of the boss. Hardly push: there is only
   1.4 mm of plastic between the hole and the visible face.
4. Let it cool, then check that a screw turns in freely.

## 6. OLED and encoder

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

4. Push the glass into the window in the top part from below, flush with the face, and tape the module's edges.
5. Solder the encoder on the top side of the board, including its two side tabs.

The case assumes glass about 1.5 mm thick. If yours differs, shim the module.

**Edition 3:** carry on with [magnetic.md](magnetic.md).

## 7. Join the board and the top

1. Feed the OLED wires through J1 from the top and lower the top part onto the PCB, encoder through its hole.
2. Push in the four corner switches. Keep the pins straight, and **support the socket from below with a finger** as you press. Each
   switch must click into the top part and go fully into its socket.
3. Check that the board and top are parallel, then add the other eight.
4. Solder the J1 wires from the bottom and trim them.
5. Plug in. The screen should show the key legend. If it is upside down, use **Flip** in the settings menu; if the knob
   runs backwards, use **Knob dir**.

To swap a switch later, squeeze its clips with a switch puller and pull straight up. To fit the new one, open the case so you can support the socket from below again.

## 8. Close the case

![Underside with four screws and two button holes](images/bottom.jpg)

1. **Edition 2:** put the translucent band on the base, USB-C notch at the back. In edition 1 the band is part of the body.
2. Lower the assembly onto it. The lips slide just inside the wall.
3. Fit the four M2 x 10 screws from below, a few turns each in a cross pattern. Finger-tight plus a little: the inserts are in plastic.
   The parts should close without a gap. If not, look for a trapped wire before tightening.
4. Stick the feet in their recesses, push on the keycaps, then the knob.

Building with a metal base or top? See [sheet-metal.md](sheet-metal.md#fit-them-editions-1-and-2).

The two small holes underneath reach the RP2040-Zero's BOOT and RESET buttons with a paperclip, for reflashing without
opening the case.

## Something is wrong

| Problem | Check |
| --- | --- |
| No USB drive | Charge-only cable; BOOT must be held while plugging in |
| No LEDs | U2 and R1 joints, F1, first LED orientation; lights may be off (FN + row 3, key 2) |
| One key dead after a swap | A bent switch pin, or a cracked socket joint |
| Keys lit, edge dark | Edge lights set to Off in the menu; LED12 and LED13 joints |
| LEDs stop part way | The first dark LED or the one before it |
| Blank screen | Module links moved to I²C, DC tied to GND, SDA and SCL not swapped |
| One key dead | Its diode direction and the socket joints |
| A whole row or column dead | RP2040-Zero joints (pin table in [hardware.md](hardware.md)) |
