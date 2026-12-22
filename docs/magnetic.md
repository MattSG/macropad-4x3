# Magnetic gasket case

![Exploded view: keycaps, steel top plate, switches and board, frame, rod magnets, steel base plate](images/magnetic-exploded.jpg)

Eight upright rod magnets hold the steel plates to the printed frame. Six silicone O-rings wrap around tabs on the top plate and rest in shallow seats. The switches carry the PCB with the plate. The loops are visible from above and replaceable without adhesive.

![Six fitted O-rings, three along each long edge](images/plate-rings.jpg)

This uses the switch-plate ring size from [RGBKB R-Mount](https://www.rgbkb.net/pages/rgbkbs-r-mount-system). The macropad has no separate PCB grommets. The [optional plate foam](assembly.md#optional-plate-foam) damps the webs between key columns and can be omitted.

**Prototype.** Check return and retention with the finished plates before carrying the case.

[UK pricing and order quantities](pricing.md)

**Plate compatibility.** The USB edge extends 2.5 mm farther back to clear the display and place the rear magnets under more steel. Use the slotted 118.9 × 76.5 mm top and 124.5 × 82.1 mm base with this ring. Pair the slotted top with the six-seat frame. The previous nine-pad frame is incompatible.

## Parts

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | [`Ring.3mf`](../production/magnetic/Ring.3mf) | Natural or clear for RGB, opaque for keys only. Print posts down. |
| 1 | `Top-plate`, 1.5 mm steel | [How to order](sheet-metal.md). Must be cold rolled steel: 304 stainless is not magnetic |
| 1 | `Base-plate-magnetic`, 2 mm steel | Same |
| 8 | N52 neodymium rod, Ø4 × 10 mm | Axially magnetised, poles on the flat ends |
| 6 | [AS568-010 silicone](https://www.canyoncomponents.com/product/si40tr20-or-010) | 6.07 mm ID × 1.78 mm section, 40 Shore A. Use a matched set |
| 2 | Offcut of 1.75 mm printer filament, 5 mm long | Line the ring up with the base |
| 3 | OLED strips, 25, 12 and 10 mm long, 3 × 2.4 mm | Extra-soft insulating foam, no adhesive |
| 4 | Rubber feet | |

## Build

Solder and test the board first: [assembly guide](assembly.md), steps 1 to 4 and 6. Skip the heat-set inserts.

![Ring from underneath with all eight rods aligned for insertion](images/magnetic-rods.jpg)

1. **Magnets.** Print the ring with the Ø4.3 mm openings on the bed. Inspect the slice at 10.4–10.6 mm above the bed. Each bore narrows to Ø3.4 mm, leaving a 0.2 mm locating lip. Use 0.1 mm layers here and check that both lip layers print. Remove first-layer flare. A Ø4 × 10 mm rod should slide in from underneath without pressure and sit 0.4 mm below the base face. Before gluing, dry-fit the bare plate with the loops from step 2 and check that it seats evenly. Remove the plate and rods. Apply a thin film of epoxy to the bore wall. Seat the rod gently against the lip, wipe off excess and let it cure. The adhesive retains the magnet. Never rely on the thin lip alone. Keep the two pin holes clear.
2. **O-rings.** Check the slot edges for burrs. Slip one loop over each tab from the edge, working both sides into the paired slots. Centre the cord 1.8 mm in from the plate edge. Check that it lies flat on both faces without twisting. Leave the loops unglued.
3. **Base.** Push the two filament pins into the holes in the ring and set the base plate on them. Cover the inside of the plate under
   the RP2040 with polyimide tape, leaving the button holes open. Stick the feet underneath.
4. **Top.** Seat the OLED and three foam strips in the face-down plate as in step 6. Fit the [optional plate foam](assembly.md#optional-plate-foam) now if desired. Feed J1 and lower the PCB onto the plate. Push in the switches, corners
   first, supporting each socket from below. Solder the J1 wires.
5. **Close.** Use the Rev 5 magnetic base with its 13 mm wide, 15.5 mm deep USB notch. Check cable clearance through the full stroke. Put the USB-C end in first, then lower each loop into its channel between the guide lips. It should sit level with the ring, with an even gap all round.

**Open it** with a fingernail in the notch inside the left edge. Unplug the cable first, because the USB socket moves with the plate.

**Swapping a switch:** lift the whole top out first. Pulling on a switch lifts the plate, and pushing one in needs a finger behind its socket.

## Retention check

The rod sits 0.7 mm below the top plate at rest and 0.2 mm below it at full stroke. The base gap is 0.4 mm. Add coating thickness to each magnetic gap. Moving the rear edge puts about 78% of each rear rod face under the top plate, up from about 23% at the display corner. These are projected areas, not pull ratings.

The nominal space beneath each tab is 1.7 mm at rest and 1.2 mm at the hard stop. The CAD model checks clearance with the rings at rest, the keycaps down 4 mm and the knob down 0.8 mm. A separate check moves the frame and base 0.5 mm relative to the electronics. Neither check predicts silicone compression, magnet force or usable travel.

With the electronics installed, press each corner and the centre gently. Check that the plate returns level, the loops stay in their channels and the USB plug moves freely. If the plate rocks, check for a twisted loop, print debris or a proud rod. If it sits on the stops or lifts away, pause assembly and check the gaps and ring hardness.

After curing, lift the complete pad by its top plate just above a padded surface. Check the display corner separately. Stop if either plate separates or a rod moves. Keep loose magnets away from children and pets.

Keep magnetic cards, pacemakers and other implants away from the case.
