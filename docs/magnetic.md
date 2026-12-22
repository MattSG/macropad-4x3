# Edition 3: magnetic gasket case

![Exploded view: keycaps, steel top plate, switches and board, foam and magnets, ring, steel base plate](images/magnetic-exploded.jpg)

The silver bars in the exploded view are magnets. The orange tabs are foam pads. Both are shown lifted out of their seats for clarity.

One translucent ring stands between two steel plates. Magnets in the ring's posts hold both plates, so there are no screws. The top plate
carries the switches, screen and board. It does not touch the ring: it rests on nine foam pads and can move 0.5 mm, which softens the
bottom of each key press and quietens it.

This is the most experimental edition. Magnet pull and foam softness decide how it feels, and only a real build can tune them.

[UK pricing and order quantities](pricing.md)

## Parts

| Qty | Part | Notes |
| --: | --- | --- |
| 1 | [`Ring.3mf`](../production/edition-3-magnetic/Ring.3mf) | Natural or clear PETG or PLA, posts down as saved, no supports |
| 1 | `Top-plate`, 1.5 mm steel | [How to order](sheet-metal.md). Must be cold rolled steel: 304 stainless is not magnetic |
| 1 | `Base-plate-magnetic`, 2 mm steel | Same |
| 16 | Magnet, 10 x 3 x 2 mm, N52 | Magnetised through the 2 mm thickness |
| 9 | Foam pad, 5 x 3 x 2 mm | **Soft** foam, such as Poron or EVA foam tape |
| 2 | Offcut of 1.75 mm printer filament, 5 mm long | Line the ring up with the base |
| 3 | OLED strips, 25, 12 and 10 mm long, 3 × 2.4 mm | Extra-soft insulating foam, no adhesive |
| 4 | Rubber feet | |

## Build

Solder and test the board first: [assembly guide](assembly.md), steps 1 to 4 and 6. Skip the heat-set inserts.

1. **Magnets.** Glue one into every pocket, eight on top and eight underneath, with superglue or epoxy. They must sit flush or below. Polarity does
   not matter, because they only ever meet steel. Keep loose magnets apart: they jump together and chip.
2. **Foam.** Stick a pad on each of the nine lower posts, the ones without a magnet.
3. **Base.** Push the two filament pins into the holes in the ring and set the base plate on them. Cover the inside of the plate under
   the RP2040 with polyimide tape, leaving the button holes open. Stick the feet underneath.
4. **Top.** Seat the OLED and three foam strips in the face-down plate as in step 6. Feed J1 and lower the PCB onto the plate. Push in the switches, corners
   first, supporting each socket from below. Solder the J1 wires.
5. **Close.** Use the Rev 5 magnetic base with its 13 mm deep USB notch. Check cable clearance through the full stroke. Put the USB-C end in first, then let the plate down onto the foam. It should sit level with the ring, with an even gap all round.

**Open it** with a fingernail in the notch inside the left edge. Unplug the cable first, because the USB socket moves with the plate.

**Swapping a switch:** lift the whole top out first. Pulling on a switch lifts the plate, and pushing one in needs a finger behind its socket.

## Could one rod replace each pair of magnets?

Eight axially magnetised Ø3 × 10 mm rods would halve the part count. The current ring takes rectangular bars. A rod version needs new bores and a way to control insertion depth. A 10 mm rod in a 10.6 mm post leaves 0.6 mm to distribute between the ends. Any recess at the top adds to the 0.5 mm gap at rest.

The rear posts are the limiting case. They extend 4.4 mm in from the outer edge, and the steel top starts 2.8 mm in. A centred 3 mm rod puts only about 1.8 mm² of its face under the steel, compared with about 14.7 mm² for the current bar. Those are overlap areas, not pull-force ratings. The [steel thickness and gap](https://www.kjmagnetics.com/magnet-vs-steel-thickness-calculator.asp) matter too.

Before changing the ring, test a rear post with the coated plates and foam. Check whether it holds the base when lifted, keeps the top seated against the foam and still allows the full 0.5 mm stroke.

## Tuning

| Problem | Try |
| --- | --- |
| The top does not hold | Softer or thinner foam, or fewer pads. Foam that is too stiff pushes the plate off the magnets |
| It feels hard, no give | Softer foam. The plate must not already rest on the magnet posts |
| It rocks or sits unevenly | A pad missing or too thick, or a magnet standing proud |
| It rattles | Thicker or firmer foam |

Keep magnetic cards, pacemakers and other implants away from the case.
