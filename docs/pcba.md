# Rev 6 assembly and stencil files

Use the [board Gerbers](../production/board/Macropad-gerbers.zip) for fabrication and select **one** matching assembly folder. Both require double-sided assembly. The keys-only pack omits LED13–LED30 and C15–C32. LED34 drives LED13, so this leaves the key chain intact without a jumper.

| Lighting | Files | Placements |
| --- | --- | ---: |
| Keys only | [BOM, CPL and stencil](../production/board/pcba-keys) | 103 |
| Keys + edge RGB | [BOM, CPL and stencil](../production/board/pcba-edge) | 139 |

For a factory quote, upload BOM.csv and CPL.csv from the same folder. Check [JLCPCB's parts catalogue](https://jlcpcb.com/parts) for availability and verify every match. In particular use [active-high U3](https://www.lcsc.com/product-detail/C55266.html), [R4](https://jlcpcb.com/partdetail/C25803), [U2](https://www.lcsc.com/product-detail/Buffers-Drivers_Texas-Instruments-SN74AHCT1G125DBVR_C7484.html) and [C13](https://jlcpcb.com/partdetail/97327-CL31A476MPHNNNE/C96123). No order has been placed or validated in a supplier preview.

- Coordinates are millimetres in KiCad's board datum. Check the registration of **both sides** and the supplier's rotation conventions. Compare its preview to the [top](images/pcb-top-smd.jpg) and [bottom](images/pcb-bottom-smd.jpg) renders. Those renders also show hand-fitted parts.
- Check [C34 and C35](https://www.lcsc.com/product-detail/C347552.html) have their positive bands toward J1, aligned to pad 1 and the plus signs. Verify pin 1 on U1–U7, Q1–Q2 and every LED. Check LED13–30 face outward on all four sides. Check diode stripes against cathode bars. Reject substitutions with different pinouts, current ratings or LED protocols.
- Fit SW1–16, the encoder and display harness by hand. Fit R2 and R3 only if the OLED lacks pull-ups. Match these parts against the [full build BOM](../production/board/Macropad-bom.csv).
- For home reflow, order the **stencil.zip** from the selected folder. It contains both paste layers and the outline. The full board Gerbers also include optional and socket lands. Do not use those paste layers for this partial assembly. Ask the stencil vendor to check aperture release for the narrow side LED lands. Use compatible paste and component reflow profiles. Support the first side during second-side reflow.
- Inspect the exposed fillets and test the chain before closing the case. If a pixel fails, check the preceding output as well as its own input. Follow the [assembly sequence](assembly.md) and [power checks](power.md).
