# Magnetic edition · UK build budget

Allow **£210–£364 for one finished pad and spare boards**, before delivery and any additional taxes. This is a planning range using public prices and explicit allowances. No files were uploaded for a supplier quote. The largest uncertainties are the two finished steel plates and component availability.

## Board order · £120–£161

Assume five bare boards and [two assembled](https://jlcpcb.com/blog/build-first-custom-pcba/) at JLCPCB's advertised starting SMT quantity. Confirm the selectable minimum for this double-sided design at checkout. This leaves one spare assembly and three bare boards. At about 105 × 67 mm the outline exceeds the [100 × 100 mm promotion](https://jlcpcb.com/ads/pcb-prototype).

| Item | Batch budget |
| --- | ---: |
| Five 4-layer, 1.6 mm PCBs, quote required | £10–£25 |
| Standard double-sided assembly service, calculated below | £94–£106 |
| Two sets of [edge BOM](../production/board/pcba-edge/BOM.csv) parts including 60 LEDs, allowance pending live BOM match | £16–£30 |

[Published JLCPCB fees](https://jlcpcb.com/help/article/pcb-assembly-price) at a planning conversion of £0.80 per US dollar. Setup $51.12 plus stencil $16.42, 31–36 feeder loads at $1.53, roughly 824 joints at $0.0016, packing about $0.50 and up to four X-ray inspections at $1.64. The [placement file](../production/board/pcba-edge/CPL.csv) has 40 top and 87 bottom placements per board, 31 distinct parts and 36 part/side combinations. If JLCPCB adds two rigid-board fixtures, allow another $16.42 (about £13) per batch. Actual feeder counts, X-ray, process extras, attrition and purchase minimums may change the price. If five assemblies are required, allow roughly £26–£55 extra for three more sets of parts, joints and inspection.

## Finish one unit · £90–£203

| Item | Budget | Basis |
| --- | ---: | --- |
| 1.5 mm cold-rolled steel top | £20–£45 | Allowance including black powder coating |
| 2 mm magnetic steel base | £25–£55 | Same finish, allowance |
| Clear PETG ring and two alignment pins | £1 | Home print, about 20 g solid plus waste, excludes buying a spool |
| Waveshare 1.54 inch OLED | £11.30 | [Pi Hut listing](https://thepihut.com/products/1-54-oled-display-module-128-x-64), confirm stock |
| Alps EC11E15244G1 and 24 mm knob | £5–£10 | Allowance |
| 12 Kailh sockets | £3–£6 | Hand-fitted, excluded from factory BOM |
| 12 MX switches and 12 XDA caps | £10–£25 | Allowance for loose parts |
| 16 N52 bars, 10 × 3 × 2 mm | £10–£37 | [Magnet Store](https://magnetstore.co.uk/block-magnets/10mm-x-3mm-x-2mm-neodymium-block-magnet-n52-0-77kg-pull-2/) lists packs from £9.11. Check the 20-pack price. Four smallest packs at that starting price would cost £36.44 |
| Nine gaskets, three OLED foam strips, feet, wire, insulation, glue and optional pull-ups | £5–£12 | Small quantities from workshop stock |

For an exact panel price, use [JLCCNC's sheet metal service](https://jlccnc.com/help/article/how-to-place-a-sheet-metal-order) with one each of [Top-plate.step](../production/panels/Top-plate.step) and [Base-plate-magnetic.step](../production/panels/Base-plate-magnetic.step). Check [finish and dimensions](sheet-metal.md). The above allowances are independent estimates. UK retail prices are as displayed. Add actual carriage, any VAT still due and courier charges at checkout. Tools, labour, cable and failed prints are excluded.

### Alternative under consideration

Eight Ø3 × 10 mm axially magnetised rods could replace the 16 bars **only with a redesigned ring**. [Spider Magnetics](https://www.web-magnets.co.uk/collections/discs-3mm/products/copy-of-magnets-3x10-mm-neodymium-discs-3mm-diameter-x-10mm-thick) shows £8.29 for an N35 pack. Confirm pack count before comparing cost. The quoted flush pull does not predict retention across the gasket gap and powder coating. Test both plates before switching. The budget uses bars.
