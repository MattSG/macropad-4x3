# Magnetic gasket case

![Exploded view: keycaps, steel top plate, switches and board, foam, ring, rod magnets, steel base plate](images/magnetic-exploded.jpg)

The eight cylinders below the ring are magnets. The nine orange pads sit above it.

One printed ring stands between two steel plates. Magnets in the ring's posts hold both plates, so there are no screws. The top plate
carries the switches, screen and board. It does not touch the ring: it rests on nine foam pads and can move 0.5 mm, which softens the
bottom of each key press and quietens it.

**Prototype.** Test retention with the finished steel and foam before trusting the magnets to hold the case together.

[UK pricing and order quantities](pricing.md)

## Parts

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | [`Ring.3mf`](../production/magnetic/Ring.3mf) | Natural or clear for RGB, opaque for keys only. Print posts down. |
| 1 | `Top-plate`, 1.5 mm steel | [How to order](sheet-metal.md). Must be cold rolled steel: 304 stainless is not magnetic |
| 1 | `Base-plate-magnetic`, 2 mm steel | Same |
| 8 | Neodymium rod, Ø3 × 10 mm | Axially magnetised, poles on the flat ends |
| 9 | Foam pads, 2 mm thick | **Soft** foam, such as Poron or EVA foam tape |
| 2 | Offcut of 1.75 mm printer filament, 5 mm long | Line the ring up with the base |
| 3 | OLED strips, 25, 12 and 10 mm long, 3 × 2.4 mm | Extra-soft insulating foam, no adhesive |
| 4 | Rubber feet | |

## Build

Solder and test the board first: [assembly guide](assembly.md), steps 1 to 4 and 6. Skip the heat-set inserts.

![Ring from underneath with all eight rods aligned for insertion](images/magnetic-rods.jpg)

1. **Magnets.** Print with the large holes facing the bed. Use 0.2 mm layers and check that the two layers closing each bore are intact. Remove first-layer flare. Test one Ø3 × 10 mm rod in a Ø3.3 mm bore. It should slide in without pressure and sit about 0.2 mm below the base. Use a thin film of epoxy on the bore wall, seat the rod against the closed end and wipe off any excess. Repeat for all eight and let the adhesive cure fully. Keep the two small pin holes clear.
2. **Foam.** Place one pad on each of the nine shorter supports on the top face. Cut five 5 × 3 mm pads and four narrower 5 × 1.4 mm pads for the USB edge. Keep them clear of the board.
3. **Base.** Push the two filament pins into the holes in the ring and set the base plate on them. Cover the inside of the plate under
   the RP2040 with polyimide tape, leaving the button holes open. Stick the feet underneath.
4. **Top.** Seat the OLED and three foam strips in the face-down plate as in step 6. Feed J1 and lower the PCB onto the plate. Push in the switches, corners
   first, supporting each socket from below. Solder the J1 wires.
5. **Close.** Use the Rev 5 magnetic base with its 13 mm deep USB notch. Check cable clearance through the full stroke. Put the USB-C end in first, then let the plate down onto the foam. It should sit level with the ring, with an even gap all round.

**Open it** with a fingernail in the notch inside the left edge. Unplug the cable first, because the USB socket moves with the plate.

**Swapping a switch:** lift the whole top out first. Pulling on a switch lifts the plate, and pushing one in needs a finger behind its socket.

## Retention check

Each 10.6 mm post has a 10.2 mm blind bore and a 0.4 mm roof. At nominal dimensions the steel sits 0.9 mm above the magnet at rest and 0.4 mm above it at full stroke, before allowing for coating. The rear-right post is narrower to clear the OLED. Its rod overlaps less steel than the others.

Over a padded surface, check that the base stays attached, the top seats evenly against the foam and the plate returns after a 0.5 mm press. Check the display corner separately. A flush-contact magnet rating cannot predict this fit. Stop if a rod moves or either plate lifts. Keep loose magnets away from children and pets.

## Tuning

| Problem | Try |
| --- | --- |
| The top does not hold | Softer or thinner foam, or fewer pads. Foam that is too stiff pushes the plate off the magnets |
| It feels hard, no give | Softer foam. The plate must not already rest on the magnet posts |
| It rocks or sits unevenly | A pad missing or too thick, or a magnet standing proud |
| It rattles | Thicker or firmer foam |

Keep magnetic cards, pacemakers and other implants away from the case.
