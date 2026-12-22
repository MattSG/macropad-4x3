# Magnetic gasket case

![Exploded view: keycaps, steel top plate, switches and board, foam, ring, rod magnets, steel base plate](images/magnetic-exploded.jpg)

The eight cylinders below the ring are magnets. The nine charcoal pads sit on the shorter posts.

One printed ring stands between two steel plates. Magnets in the ring's posts hold both plates, so there are no screws. The top plate
carries the switches, screen and board. It does not touch the ring: it rests on nine foam pads and can move 0.5 mm, which softens the
bottom of each key press and quietens it.

**Prototype.** Test retention with the finished steel and foam before trusting the magnets to hold the case together.

[UK pricing and order quantities](pricing.md)

**Plate compatibility.** The USB edge extends 2.5 mm farther back to clear the display and place the rear magnets under more steel. Use the 118.9 × 76.5 mm top and 124.5 × 82.1 mm base with this ring. The earlier plates do not fit.

## Parts

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | [`Ring.3mf`](../production/magnetic/Ring.3mf) | Natural or clear for RGB, opaque for keys only. Print posts down. |
| 1 | `Top-plate`, 1.5 mm steel | [How to order](sheet-metal.md). Must be cold rolled steel: 304 stainless is not magnetic |
| 1 | `Base-plate-magnetic`, 2 mm steel | Same |
| 8 | N52 neodymium rod, Ø4 × 10 mm | Axially magnetised, poles on the flat ends |
| 9 | PORON 4701-30-20, 4 × 2 × 2 mm | [Rogers very soft foam](https://www.rogerscorp.com/elastomeric-material-solutions/poron-industrial-polyurethanes/poron-4701-30), include adhesive in the 2 mm thickness |
| 2 | Offcut of 1.75 mm printer filament, 5 mm long | Line the ring up with the base |
| 3 | OLED strips, 25, 12 and 10 mm long, 3 × 2.4 mm | Extra-soft insulating foam, no adhesive |
| 4 | Rubber feet | |

## Build

Solder and test the board first: [assembly guide](assembly.md), steps 1 to 4 and 6. Skip the heat-set inserts.

![Ring from underneath with all eight rods aligned for insertion](images/magnetic-rods.jpg)

1. **Magnets.** Print the ring with the Ø4.3 mm openings on the bed. Inspect the slice at 10.4–10.6 mm above the bed. Each bore narrows to Ø3.4 mm, leaving a 0.2 mm locating lip. Use 0.1 mm layers here and check that both lip layers print. Remove first-layer flare. A Ø4 × 10 mm rod should slide in from underneath without pressure and sit 0.4 mm below the base face. Apply a thin film of epoxy to the bore wall. Seat the rod gently against the lip, wipe off excess and let it cure. The adhesive retains the magnet. Never rely on the thin lip alone. Keep the two pin holes clear.
2. **Foam.** Cut nine 4 × 2 mm pads. Place one on each shorter post with the long edge parallel to the wall. Keep adhesive off the magnet stops.
3. **Base.** Push the two filament pins into the holes in the ring and set the base plate on them. Cover the inside of the plate under
   the RP2040 with polyimide tape, leaving the button holes open. Stick the feet underneath.
4. **Top.** Seat the OLED and three foam strips in the face-down plate as in step 6. Feed J1 and lower the PCB onto the plate. Push in the switches, corners
   first, supporting each socket from below. Solder the J1 wires.
5. **Close.** Use the Rev 5 magnetic base with its 13 mm wide, 15.5 mm deep USB notch. Check cable clearance through the full stroke. Put the USB-C end in first, then let the plate down onto the foam. It should sit level with the ring, with an even gap all round.

**Open it** with a fingernail in the notch inside the left edge. Unplug the cable first, because the USB socket moves with the plate.

**Swapping a switch:** lift the whole top out first. Pulling on a switch lifts the plate, and pushing one in needs a finger behind its socket.

## Retention check

The rod sits 0.7 mm below the top plate at rest and 0.2 mm below it at full stroke. The base gap is 0.4 mm. Add coating thickness to each magnetic gap. Moving the rear edge puts about 78% of each rear rod face under the top plate, up from about 23% at the display corner. These are projected areas, not pull ratings.

The nine pads have 72 mm² combined area. At the nominal 1.5 mm installed gap, 2 mm foam compresses 25%. The [4701-30-20 data sheet](https://rogerscorp.com/-/media/project/rogerscorp/documents/elastomeric-material-solutions/poron/english/data-sheets/17-006-poron-4701-30-very-soft.pdf) gives 21–55 kPa at that compression, equivalent to roughly 1.5–4.0 N across all nine pads. Check the actual foam and adhesive stack. Compression reaches 50% at the stop.

Over a padded surface, lift the complete pad just clear of the surface by the top plate. Check that the base stays attached, the top seats evenly against the foam and the plate returns after a 0.5 mm press. Check the display corner separately. A flush-contact magnet rating cannot predict this fit. Stop if a rod moves or either plate lifts. Keep loose magnets away from children and pets.

## Tuning

| Problem | Try |
| --- | --- |
| The top does not hold | Softer or thinner foam, or fewer pads. Foam that is too stiff pushes the plate off the magnets |
| It feels hard, no give | Softer foam. The plate must not already rest on the magnet posts |
| It rocks or sits unevenly | A pad missing or too thick, or a magnet standing proud |
| It rattles | Thicker or firmer foam |

Keep magnetic cards, pacemakers and other implants away from the case.
