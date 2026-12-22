# Magnetic edition · UK home assembly

**One home-built Magnetic pad costs an estimated £61.30–£122.30 plus eight N52 rod magnets and the two coated steel plates**, before shipping and taxes. This includes four spare bare PCBs.

## Steel plate pricing

The previous $9.66 JLCCNC estimate was for the shorter case. The 4 mm rod design extends both plates by 2.5 mm. Get a fresh [sheet metal quote](https://jlccnc.com/sheet-metal-quote) with one [top](../production/panels/Top-plate.step) and one [base](../production/panels/Base-plate-magnetic.step). Check the [dimensions and finish](sheet-metal.md) before ordering.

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
| 8 axially magnetised [Ø4 × 10 mm N52 rods](https://www.buyneomagnets.com/p/4mm-dia-x-10mm-thick-neodymium-cylinder-magnets-n52-super-strong-long-rare-earth-rod-magnet-sale-4x10mm/) | Price separately | Price separately |
| Gasket pads, display foam, feet, wire, insulation, glue and optional pull-ups | £5–£12 | £5 |
| **Subtotal excluding plates and magnets** | **£61.30–£122.30** | **£77.30** |

The small supplies allowance includes a [£3 pack of 20 × 4 mm PORON strips](https://computerorbit.com/products/gmmk-pro-poron-gasket-foam). Choose GKF-PORON-2MM. One strip covers all nine posts. The OLED price is a UK retail listing. Confirm magnet grade, pack count and retention before buying a batch. The other sterling figures are allowances. Buying full packs or a spool can cost more.

## Where to save

1. **Order fabrication only.** Use the [Gerbers](../production/board/Macropad-gerbers.zip) and leave JLCPCB assembly off. That removes the previous £94–£106 assembly allowance and the second component set. Use the [placement file](../production/board/pcba-edge/CPL.csv) as a reference for home assembly.
2. **Keep the stencil.** Use the [edge stencil ZIP](../production/board/pcba-edge/stencil.zip) with both paste layers. Ask for both patterns separately on one [frameless sheet](https://jlcpcb.com/help/article/how-to-order-a-stencil) and check orientation and spacing in the preview. The board exceeds the [100 mm promotional size](https://jlcpcb.com/resources/small-stencil). Follow the [two-sided reflow guide](pcba.md).
3. **Compare delivered costs.** Freight can exceed the steel price. The target leaves £22.70 for magnets, both finished plates and all delivery charges to stay under £100 before tax.
4. **Reuse switches and caps first.** If the steel quotes are high and the magnetic mount is optional, [the printed mount](../production/printed) uses the same lit board. It replaces the steel and magnets with printed parts, inserts and screws.

Tools, labour, cable and failed prints are excluded.
