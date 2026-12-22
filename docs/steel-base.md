# Steel base option

A 2 mm steel plate in place of the printed floor. It weighs about 150 g, against about 25 g for the printed base it replaces, so the pad
stays put when you turn the knob. Everything from the band upwards is unchanged, so you can swap later.

| | |
| --- | --- |
| ![Plate, printed frame and screws](images/steel-base.jpg) | ![Underside: four countersinks, two button holes](images/steel-underside.jpg) |

## What you need

| Qty | Part | Replaces |
| --: | --- | --- |
| 1 | Steel plate, ordered as below | Printed base |
| 1 | [`Base-frame.3mf`](../production/option-steel-base/Base-frame.3mf), opaque PLA or PETG, printed as saved | Printed base |
| 4 | M2 x 12 countersunk socket screw, ISO 10642 | M2 x 10 button heads |
| – | Polyimide (Kapton) tape | – |

## Does it need threads or countersinks?

- **Threads: no.** The screws pass through the steel and grip the brass inserts in the top part, as with the printed base. Do not
  have the holes tapped: a thread in the plate as well would stop the screws from pulling the case together.
- **Countersinks: yes, four**, 4.6 mm x 90° on the **underside** only. The screw heads then sit flush, so the usual feet fit.
- **Bends, press-fit nuts, welding: none.**

## Order it from JLCPCB

Sheet metal is handled by JLCPCB's sister site [JLCCNC](https://jlccnc.com/capabilities/sheet-metal-fabrication).

1. Upload [`Steel-plate.step`](../production/option-steel-base/Steel-plate.step). It is the full 3D model, countersinks included.
2. Attach the drawing, [`Steel-plate.pdf`](../production/option-steel-base/Steel-plate.pdf). JLCCNC wants the drawing and model to share a
   name, and these do.
3. Choose:

   | Setting | Value |
   | --- | --- |
   | Material | Cold rolled steel, 2.0 mm |
   | Finish | Powder coat, black, both sides |
   | Threads, riveting, welding | None |

   Bare cold rolled steel rusts, so do not skip the coating. For a metal look, choose brushed 304 stainless, which needs none.
4. Paste this into the remarks:

   > Flat laser-cut part, no bends, no threads. 4 holes countersunk 4.6 mm x 90° on the underside, see drawing. Deburr all edges.
   > After coating, an M2 screw must pass through the four countersunk holes with its head flush.

5. Check in the quote or with support that the **countersinks are included**. Their website says they do countersinking but gives no
   size rules, and it may need a manual quote.

[`Steel-plate.dxf`](../production/option-steel-base/Steel-plate.dxf) is only the cut outline, seen from underneath. Use it at a local laser
shop; you can countersink the holes yourself with a 90° bit in a drill press.

### Checked against JLCCNC's published limits

| | Plate | Limit |
| --- | --- | --- |
| Thickness | 2.0 mm | Stock size |
| Smallest hole | 2.4 mm | At least 1 mm |
| Metal between holes | 6.6 mm | At least 1 mm |
| Hole centre to edge | 8.1 mm or more | 3 mm is their general advice |
| Cutting tolerance | Holes have 0.4 mm to spare on an M2 screw | ±0.1 mm |

Limits read in December 2026 from their [guidelines](https://jlccnc.com/help/article/sheet-metal-fabrication-guidelines),
[materials list](https://jlccnc.com/help/article/materials-supported-in-sheet-metal-fabrication) and
[design advice](https://jlccnc.com/blog/sheet-metal-design).

## Fit it

Follow the [assembly guide](assembly.md) to the end of step 7, then:

1. Check that an M2 screw drops through all four holes. Coating can narrow them: clear it with a 2.4 mm drill bit.
2. Cover the inside of the plate under the RP2040-Zero with polyimide tape, leaving the two button holes open. The USB socket is only
   0.4 mm above the plate, and coating alone can scratch through.
3. Trim any solder joint or pin under the board that sticks out more than 3 mm.
4. Lay the plate countersinks down and put the printed frame on it, posts up, USB gaps together.
5. Add the band and the assembly as in [step 8](assembly.md#8-close-the-case), and fit the M2 x 12 screws in a cross pattern.
6. Stick the feet straight onto the steel, in the corners and clear of the screws.
