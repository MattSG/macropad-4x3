# Assembly guide

Both mounts use the same PCB. For Magnetic, skip step 5 and switch guides after step 6.

Parts and tools are listed in the [README](../README.md#parts). Read a step to the end before starting it.
The pictures are renders. Use the [matching stencils or PCBA files](pcba.md). Inspect any factory-fitted parts and skip those placements. Finish both reflow passes before fitting the sockets and encoder.

"Top" is the side with the keys. The controller and the edge LEDs go on the **bottom**.

The board helps you: keys are labelled K1 to K12, selected part values are printed on it, a **dot marks pin 1** of an LED
or chip, and a **bar marks the cathode** (striped end) of a diode. Look around under the screen before you cover it.

| | |
| --- | --- |
| ![Bare board, top](images/pcb-top-bare.jpg) | ![Bare board, bottom](images/pcb-bottom-bare.jpg) |

## 1. Bottom side: small parts

![Bottom of the PCB with diodes and the buffer chip](images/pcb-bottom-smd.jpg)

Inspect the 0.42 mm gap between C53 and J2 under magnification after reflow. Check USB-C contacts and shell joints before soldering the sockets.

Use every bottom-side entry in your selected CPL, including U1, U4, U6, J2, S1, S2, Y1 and their passives.

1. D1–D12, stripe towards the printed bar.
2. C14, R1 and U2. Also fit F1, C13 (47 µF), C33 (1 µF), C34 and C35 (330 µF each), U3, R4 (100 kΩ 1%) and R5 (47 kΩ) on the bottom. **C34 and C35 are polarised.** Their stripe marks positive. Match it to pad 1, on the J1 side. The diode stripes instead mark negative. U3 pin 1 faces C33 and C13. Measure R4 before fitting it. Mixing it up with R5 raises the limit.
3. **Edge lighting only** fit C15–C32 and LED13–LED30, the edge lights. The LEDs lie on their side: the lens faces **out** over the
   board edge and pin 1 goes to the dot. Use controlled reflow. Fit all or none, because the data runs through each one to the next.

For keys only, leave the C15–C32 and LED13–LED30 pads empty.

## 2. Top side: LEDs and the rest

![Top of the PCB with LEDs and capacitors](images/pcb-top-smd.jpg)

Use every top-side entry in your selected CPL, including U5, U7, Q1, Q2 and their passives.

1. LED1–LED12, pin 1 to the dot. Use controlled reflow. The contacts sit mostly under the package.
2. C1–C12.
3. After reflow, hand-fit R2 and R3 only if the OLED lacks SDA and SCL pull-ups. Both assembly packs omit them.

Turn over and solder the 12 sockets by hand. Seat the barrels in the plated holes. Hold each body flush while wetting both tabs. Inspect SW4 and the gap to S2. Keep solder out of the contacts.

## 3. Controller inspection

![Controller and USB connector](images/pcb-bottom.jpg)

U1 is a bare RP2040 soldered directly to the underside. Use factory assembly or controlled stencil reflow. Have the assembler inspect the exposed ground pad by X-ray. Check USB-C shell joints and fine-pitch contacts, flash pin 1, the 12 MHz crystal and both buttons. S1 is BOOT and S2 is RESET. No header or spacer is required.

## 4. First test

Follow the [first-power checks](power.md#first-board-test). Verify VBUS, the switched rail and 3V3 are clear of shorts. Use a current-monitored USB data connection.

1. Hold BOOT and plug in USB. A drive called `RPI-RP2` appears.
2. Copy [`macropad_4x3_vial.uf2`](../production/firmware/macropad_4x3_vial.uf2) to it. The pad restarts by itself.
3. After USB configuration all 12 key LEDs should light, and the 18 edge LEDs if fitted. If they stop part way, the fault is at the first dark LED or the one before it.
4. Push a switch into each socket from the top, or bridge the socket's two tabs with tweezers: each one should type its shortcut. (Lock really locks the PC.)

The chain is LED1 to LED12, then LED13 to LED30 around the edge. Fix anything wrong now. The LEDs and diodes are hard to reach later.

## 5. Heat-set inserts (printed mount only)

![Underside of the top part with its six insert bosses](images/top-print.jpg)

1. Lay the top part face down on something flat and heat-proof.
2. Set the iron to about 220 °C for PLA or 245 °C for PETG.
3. Rest an insert on a boss and let the heat sink it, flush with the top of the boss. Hardly push: there is only
   1.4 mm of plastic between the hole and the visible face.
4. Repeat for all six bosses. Let them cool, then check that each screw turns in freely.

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

4. Fit the encoder from above, hold it square and solder the pins and both tabs from below. Keep the iron clear of LED17. Leave off the nut and washer.
5. Cut **25, 12 and 10 mm** lengths of 3 × 2.4 mm extra-soft insulating foam without adhesive. Seat the OLED face down in the window. The glass locates it and the wider PCB rests against the plate. On steel, insulate exposed pads with thin dielectric film.
6. Viewed from the keys with USB at the top, place the 25 mm strip on the left, 12 mm lower right and 10 mm upper right. In case coordinates the lower left corners are (77,30), (99,30) and (99,56) mm. Keep the gap on the right clear for R16 and R17. Avoid components and flex. Route the five wires in one layer down the centre toward J1. Trim to fit. Never fold excess underneath.
7. Hold the stack face down. The PCB compresses the rails to 1.9 mm. If the screen rocks, the plate bows or switch clips fail to engage, stop and adjust the foam. The wires must carry no mounting load.

Check the [display clearance limits](hardware.md#display-fit) before closing.

### Optional plate foam

![Three teal strips on the underside of the steel plate](images/plate-foam.jpg)

For either mount, cut three **2.5 × 50 mm** strips from 3 mm soft nonconductive foam. Print the [SVG](../production/plate-foam/Plate-foam.svg) at 100% and verify the long edge measures 50 mm, or use the [DXF](../production/plate-foam/Plate-foam.dxf) in mm.

With the plate face down, centre one strip on each web between switch columns, centred along the three rows. Use removable adhesive on the plate side. Keep the fitted thickness below the 3.5 mm gap. Check the LED windows and switch clips stay clear. Remove the strips if the PCB bows or switches fail to latch. The OLED still needs its own three supports.

**Magnetic** carry on with [magnetic.md](magnetic.md).

## 7. Join the board and the top

[Top view with all twelve switches and the encoder fitted](images/pcb-top.jpg)

1. Feed the wires through J1 and lower the PCB onto the face-down plate, encoder through its opening. Hold the stack together to turn it over.
2. Push in the four corner switches. Keep the pins straight, and **support the socket from below with a finger** as you press. Each
   switch must click into the top part and go fully into its socket.
3. Check that the board and top are parallel, then add the other eight.
4. Solder the J1 wires from the bottom and trim them. Approach from the side away from crystal Y1. Pad 2 has thermal relief.
5. Plug in. The screen should show the key legend. If it is upside down, use **Flip** in the settings menu; if the knob
   runs backwards, use **Knob dir**.

To swap a switch later, squeeze its clips with a switch puller and pull straight up. To fit the new one, open the case so you can support the socket from below again.

## 8. Close the case

![Underside with six screws and two button holes](images/bottom.jpg)

1. Print `Top.3mf` face down. For keys only, print `Body.3mf` posts up. Its wall is integral. For edge lighting, print `Base.3mf` posts up and `Band.3mf` locator holes down. Fit the diffuser over the two pins with the USB opening at the back.
2. Lower the board and inset top together onto the ten seats. Check that the plate sits flush around the rim and the USB plug fits freely.
3. Start all six M2 × 10 mm screws from below. Four pass through the PCB mounting holes. The two above the screen and below the dial go straight through the taller posts outside the PCB. Tighten by hand in a cross pattern until snug.
   The parts should close without a gap. If not, look for a trapped wire before tightening.
4. Stick the feet in their recesses, push on the keycaps, then the knob. Leave 3 mm between its skirt and the top surface. Check the click and return.

The two small holes underneath reach the controller's BOOT and RESET buttons with a paperclip, for reflashing without
opening the case.

## Something is wrong

| Problem | Check |
| --- | --- |
| No USB drive | Charge-only cable; BOOT must be held while plugging in |
| No LEDs | Rev 5 firmware, USB configuration, U3 enable/output, R4, F1, U2, R1 and LED1 orientation; lights may be off (FN + row 3, key 2) |
| One key dead after a swap | A bent switch pin, or a cracked socket joint |
| Keys lit, edge dark | Edge lights set to Off in the menu; LED12 and LED13 joints |
| LEDs stop part way | The first dark LED or the one before it |
| Blank screen | Module links moved to I²C, DC tied to GND, SDA and SCL not swapped |
| One key dead | Its diode direction and the socket joints |
| A whole row or column dead | controller joints (pin table in [hardware.md](hardware.md)) |
