# Magnetic edition · UK home assembly

**Budget £116–£232 for one complete Magnetic pad** with powder-coated plates, one set of electronics and four spare bare boards. The lower-cost shopping target below is **£115.79** with locally cut steel and a DIY finish, or **£96.79** if you already have switches, caps, paste and finishing supplies. These are estimates before delivery and any additional taxes, not supplier quotes.

## Shopping list

Order five bare boards and populate one at home. The target column sets spending goals for items without a confirmed price. It assumes you already own reflow equipment and have filament and small supplies on hand.

| Purchase | Current design | Lower-cost target |
| --- | ---: | ---: |
| Five 4-layer 1.6 mm boards, about 105 × 67 mm | £10–£25 | £15 |
| One [edge electronics BOM](../production/board/pcba-edge/BOM.csv), 127 placements including all 30 LEDs | £8–£15 | £12 |
| Frameless stencil covering both faces | £6–£12 | £8 |
| Paste and flux consumed | £2–£5 | £3 |
| 1.5 mm steel top and 2 mm steel base | £45–£100 coated | £25 bare |
| Home finish | Included above | £4 |
| Translucent PETG ring and two alignment pins | £1 | £1 |
| [Waveshare OLED at The Pi Hut](https://thepihut.com/products/1-54-oled-display-module-128-x-64) | £11.30 | £11.30 |
| Alps EC11E15244G1 and 24 mm knob | £5–£10 | £6 |
| 12 Kailh sockets | £3–£6 | £4 |
| 12 MX switches and 12 XDA keycaps | £10–£25 | £12 |
| [20 N52 bars, 10 × 3 × 2 mm](https://magnetstore.co.uk/block-magnets/10mm-x-3mm-x-2mm-neodymium-block-magnet-n52-0-77kg-pull-2/), 16 used | £9.49 | £9.49 |
| Gasket pads, display foam, feet, wire, insulation, glue and optional pull-ups | £5–£12 | £5 |
| **Total** | **£115.79–£231.79** | **£115.79** |

The OLED and magnet pack are UK retail listings. The remaining figures are allowances. The low end of the coated range happens to equal the DIY target because the latter budgets more for several other items. Buying whole reels, packs, paste or a spool from scratch can cost more. The board and stencil, steel cutting, BOM availability, minimum quantities and freight need checkout prices.

## Where to save

1. **Order fabrication only.** Use the [Gerbers](../production/board/Macropad-gerbers.zip) and leave JLCPCB assembly off. That removes the previous £94–£106 assembly allowance and the second component set. Use the [placement file](../production/board/pcba-edge/CPL.csv) as a reference for home assembly.
2. **Keep the stencil.** Use the [edge stencil ZIP](../production/board/pcba-edge/stencil.zip) with both paste layers. Ask for both patterns separately on one [frameless sheet](https://jlcpcb.com/help/article/how-to-order-a-stencil) and check orientation and spacing in the preview. The board exceeds the [100 mm promotional size](https://jlcpcb.com/resources/small-stencil). Follow the [two-sided reflow guide](pcba.md).
3. **Quote both plates before buying anything else.** Ask a local laser cutter for the two DXFs in cold-rolled mild steel, deburred and uncoated. Keep the specified thicknesses. Protect bare steel against corrosion and test one switch opening after finishing. The top cutouts allow for coating. At the target prices the rest of the build costs £86.79, leaving £13.21 for finished plates to hit £100 without reusing parts.
4. **Reuse switches and caps first.** If the steel quotes are high and the magnetic mount is optional, [Glow](../production/edition-2-glow) uses the same lit board. It replaces the steel and magnets with printed parts, inserts and screws.

For an exact panel price, use [JLCCNC's sheet metal service](https://jlccnc.com/help/article/how-to-place-a-sheet-metal-order) with one each of [Top-plate.step](../production/panels/Top-plate.step) and [Base-plate-magnetic.step](../production/panels/Base-plate-magnetic.step). Check [finish and dimensions](sheet-metal.md). The above allowances are independent estimates. UK retail prices are as displayed. Add actual carriage, any VAT still due and courier charges at checkout. Tools, labour, cable and failed prints are excluded.

### Alternative under consideration

Eight Ø3 × 10 mm axially magnetised rods could replace the 16 bars **only with a redesigned ring**. [Spider Magnetics](https://www.web-magnets.co.uk/collections/discs-3mm/products/copy-of-magnets-3x10-mm-neodymium-discs-3mm-diameter-x-10mm-thick) shows £8.29 for an N35 pack. Confirm pack count before comparing cost. The quoted flush pull does not predict retention across the gasket gap and powder coating. Test both plates before switching. The budget uses bars.
