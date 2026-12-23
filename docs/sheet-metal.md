# Sheet metal panels

Only the magnetic mount needs metal. Order one of each from [production/panels](../production/panels). Both are flat ferromagnetic steel, without threads, countersinks or bends.

| Part | Size | Features |
| --- | --- | --- |
| Top-plate | 129.90 × 95.86 × 1.5 mm | Switches, lights, display, knob and six O-ring tabs |
| Base-plate-magnetic | 135.50 × 101.46 × 2 mm | Two button holes, two alignment holes and a 13 × 14.475 mm USB notch |

Use the slotted top with the matching six-seat ring. Each 8.4 mm tab has two 2.6 × 3.6 mm edge slots with R0.5 roots. Request smooth deburred edges before coating. Check for sharp corners and coating build-up before fitting silicone.

## Order from JLCPCB

Sheet metal is handled by JLCPCB's sister site [JLCCNC](https://jlccnc.com/capabilities/sheet-metal-fabrication).

1. Upload the `.step` file. It is the full 3D model, including all cutouts.
2. Attach the `.pdf` drawing with the same name. JLCCNC asks for matching names.
3. Choose:

   | Setting | Value |
   | --- | --- |
   | Material | **Cold rolled steel**, 2.0 mm for a base, 1.5 mm for the top |
   | Finish | Powder coat, black, both sides |
   | Threads, riveting, welding | None |

4. Paste into the remarks:

   > Flat laser-cut part, no bends, no threads. Deburr all edges. See drawing.

Avoid aluminium and 304 stainless. The magnets need ferromagnetic plates.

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
