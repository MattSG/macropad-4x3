# Sheet metal panels

Three flat steel parts, all in [`production/panels`](../production/panels). Each has a STEP model, a DXF cut line and a PDF order drawing.

| Part | For | Sheet | Holes | Weight |
| --- | --- | --- | --- | --- |
| `Base-plate` | Editions 1 and 2, optional | 2.0 mm | 4 countersunk screw holes, 2 button holes | About 150 g |
| `Top-plate` | Editions 1 and 2, optional. Edition 3 | 1.5 mm | Switches, lights, screen, knob | About 60 g |
| `Base-plate-magnetic` | Edition 3 | 2.0 mm | 2 button holes, 2 pin holes | About 150 g |

| | |
| --- | --- |
| ![Metal panels and their printed frames](images/panels-exploded.jpg) | ![Base plate underside: four countersinks, two button holes](images/base-plate-underside.jpg) |

## Threads, countersinks, bends

- **Threads: none.** Screws pass through the base and grip the brass inserts in the top part. Do not have the holes tapped: a second
  thread would stop the screws from pulling the case together.
- **Countersinks: `Base-plate` only.** Four, 4.6 mm x 90°, on the **underside**, so M2 heads sit flush.
- **Bends, press-fit nuts, welding: none.**

## Order from JLCPCB

Sheet metal is handled by JLCPCB's sister site [JLCCNC](https://jlccnc.com/capabilities/sheet-metal-fabrication).

1. Upload the `.step` file. It is the full 3D model, countersinks included.
2. Attach the `.pdf` drawing with the same name. JLCCNC asks for matching names.
3. Choose:

   | Setting | Value |
   | --- | --- |
   | Material | **Cold rolled steel**, 2.0 mm for a base, 1.5 mm for the top |
   | Finish | Powder coat, black, both sides |
   | Threads, riveting, welding | None |

4. Paste into the remarks:

   > Flat laser-cut part, no bends, no threads. Deburr all edges. See drawing.

   and for `Base-plate` add:

   > 4 holes countersunk 4.6 mm x 90° on the underside. After coating, an M2 screw must pass through with its head flush.

5. For `Base-plate`, check in the quote or with support that the **countersinks are included**. Their website says they do countersinking but
   gives no size rules, and it may need a manual quote.

**Other materials.** Bare cold rolled steel rusts, so do not skip the coating. Brushed 304 stainless needs none and is fine for editions 1
and 2, but **304 is not magnetic**, so it cannot be used for edition 3. Neither can aluminium.

**Coating and switch fit.** The switch openings are cut at 14.1 mm, because powder coat narrows them by roughly 0.1 mm. If a switch is tight,
file the coating off the inside edges. Do not order the top in 2 mm: switches only clip into 1.5 mm.

The `.dxf` files are just the cut lines, for a local laser shop. The base plates are drawn from below, the top plate from above.

### Checked against JLCCNC's published limits

| | Tightest value here | Limit |
| --- | --- | --- |
| Thickness | 1.5 and 2.0 mm | Both are stock sizes |
| Smallest cutout | 1.5 mm slot, 2.0 mm hole | At least 1 mm |
| Metal between cutouts | 1.2 mm (light slot to switch opening) | At least 1 mm |
| Cutting tolerance | Allowed for | ±0.1 mm |

Limits read in December 2026 from their [guidelines](https://jlccnc.com/help/article/sheet-metal-fabrication-guidelines) and
[materials list](https://jlccnc.com/help/article/materials-supported-in-sheet-metal-fabrication).

## Circuit-board top plate

For editions 1 and 2 there is a cheap alternative to the steel top: [`Top-plate-fr4-gerbers.zip`](../production/panels/Top-plate-fr4-gerbers.zip).
Order it as an ordinary 2-layer, 1.6 mm board in any colour. It has no copper, so it is not magnetic and does not work in edition 3.
It stands 0.1 mm proud of the frame.

## Fit them (editions 1 and 2)

Print the matching `...-for-metal-plate.3mf` parts. The top frame needs supports under its ledge.

**Top plate.** Do this before [step 6 of the assembly guide](assembly.md#6-oled-and-encoder).

1. Melt the four inserts into the frame as in step 5.
2. Test the plate in its recess, then bond it to the ledge and the four bosses with epoxy, or with double-sided tape no thicker than 0.2 mm.
   Epoxy is better: pulling a switch out also pulls on the plate.
3. Let it cure under a weight, then treat frame and plate as one part.

**Base plate.** Do this at [step 8](assembly.md#8-close-the-case).

1. Check that an M2 screw drops through all four holes. If the coating narrowed them, clear them with a 2.4 mm drill bit.
2. Cover the inside of the plate under the RP2040-Zero with polyimide tape, leaving the two button holes open. The USB socket is only
   0.4 mm above the plate, and coating alone can scratch through.
3. Trim any solder joint or pin under the board that sticks out more than 3 mm.
4. Lay the plate countersinks down and put the printed frame on it, posts up, USB gaps together.
5. Add the band (edition 2) and the assembly, and fit the **M2 x 12 countersunk** screws in a cross pattern.
6. Stick the feet straight onto the steel, in the corners and clear of the screws.
