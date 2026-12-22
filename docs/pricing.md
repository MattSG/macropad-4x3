# Magnetic edition · UK home assembly

**One home-built Magnetic pad costs an estimated £70.79–£131.79 plus US$9.66 for the coated steel pair**, before shipping and taxes. This includes four spare bare PCBs.

## JLCCNC online quote · 22 December 2026

The [sheet metal calculator](https://jlccnc.com/sheet-metal-quote) priced one of each uploaded STEP in cold-rolled steel with matte black powder coating and a four-day standard build.

| Part | Detected size (mm) | USD |
| --- | --- | ---: |
| [Top](../production/panels/Top-plate.step) | 118.9 × 74 × 1.5 | $4.99 |
| [Magnetic base](../production/panels/Base-plate-magnetic.step) | 124.5 × 79.6 × 2 | $4.67 |
| **Pair** | | **$9.66** |

The calculator also showed $25.68 for UPS Express Saver DDP at 0.4 kg. The destination was unverified. Check UK delivery and taxes at checkout. This is a preliminary online quote. Confirm deburring, coating coverage and finished openings against the [drawings](sheet-metal.md) before ordering.

## Shopping list

Order five bare boards and populate one at home. The target column sets spending goals for items without a confirmed price. It assumes you already own reflow equipment and have filament and small supplies on hand.

| Purchase | Current design | Lower-cost target |
| --- | ---: | ---: |
| Five 4-layer 1.6 mm boards, about 105 × 67 mm | £10–£25 | £15 |
| One [edge electronics BOM](../production/board/pcba-edge/BOM.csv), 127 placements including all 30 LEDs | £8–£15 | £12 |
| Frameless stencil covering both faces | £6–£12 | £8 |
| Paste and flux consumed | £2–£5 | £3 |
| Translucent PETG ring and two alignment pins | £1 | £1 |
| [Waveshare OLED at The Pi Hut](https://thepihut.com/products/1-54-oled-display-module-128-x-64) | £11.30 | £11.30 |
| Alps EC11E15244G1 and 24 mm knob | £5–£10 | £6 |
| 12 Kailh sockets | £3–£6 | £4 |
| 12 MX switches and 12 XDA keycaps | £10–£25 | £12 |
| [20 N52 bars, 10 × 3 × 2 mm](https://magnetstore.co.uk/block-magnets/10mm-x-3mm-x-2mm-neodymium-block-magnet-n52-0-77kg-pull-2/), 16 used | £9.49 | £9.49 |
| Gasket pads, display foam, feet, wire, insulation, glue and optional pull-ups | £5–£12 | £5 |
| **Subtotal excluding plates** | **£70.79–£131.79** | **£86.79** |

The OLED and magnet pack are UK retail listings. The other sterling figures are allowances. Buying full packs or a spool can cost more.

## Where to save

1. **Order fabrication only.** Use the [Gerbers](../production/board/Macropad-gerbers.zip) and leave JLCPCB assembly off. That removes the previous £94–£106 assembly allowance and the second component set. Use the [placement file](../production/board/pcba-edge/CPL.csv) as a reference for home assembly.
2. **Keep the stencil.** Use the [edge stencil ZIP](../production/board/pcba-edge/stencil.zip) with both paste layers. Ask for both patterns separately on one [frameless sheet](https://jlcpcb.com/help/article/how-to-order-a-stencil) and check orientation and spacing in the preview. The board exceeds the [100 mm promotional size](https://jlcpcb.com/resources/small-stencil). Follow the [two-sided reflow guide](pcba.md).
3. **Compare delivered costs.** Freight can exceed the steel price. The target leaves £13.21 for both finished plates and all delivery charges to stay under £100 before tax.
4. **Reuse switches and caps first.** If the steel quotes are high and the magnetic mount is optional, [Glow](../production/edition-2-glow) uses the same lit board. It replaces the steel and magnets with printed parts, inserts and screws.

Tools, labour, cable and failed prints are excluded.

### Alternative under consideration

Eight Ø3 × 10 mm axially magnetised rods could replace the 16 bars **only with a redesigned ring**. [Spider Magnetics](https://www.web-magnets.co.uk/collections/discs-3mm/products/copy-of-magnets-3x10-mm-neodymium-discs-3mm-diameter-x-10mm-thick) shows £8.29 for an N35 pack. Confirm pack count before comparing cost. The quoted flush pull does not predict retention across the gasket gap and powder coating. Test both plates before switching. The budget uses bars.
