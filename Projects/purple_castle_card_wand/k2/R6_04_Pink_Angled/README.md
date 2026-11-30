# R6 soft-pink wand for the K2 0.4 mm nozzle

The [flat two-piece star head](../R6_04_Pink_Flat/README.md) has a solid two-pink palette and fits the rounded grip.

The saved Creality Print plates below are reference builds. New print generation uses [the OrcaSlicer CLI workflow](../../../../PRINT_WORKFLOW.md#generate-a-print-with-orcaslicer-cli). Recreate and verify the color recipe in Orca before generating replacements. Orca 2.5.3 lacks the dedicated Creality minimum mixed-sublayer thickness setting.

The reference plates were authored in Creality Print 7.3.3. Load PLA into CFS slots A blue, B red, C white and D metallic gold. The plates retain the registered 65° star and 55° rounded grip with their removable white cradles.

| Plate | CFS changes | Creality Print estimate including purge |
| --- | ---: | ---: |
| [Star with integral bow](K2_04_PLA_Castle_R6_Soft_Pink_Angled_Star.3mf) | 724 | 1d 14h 55m · 607.31 g |
| [Rounded threaded grip](K2_04_PLA_Castle_R6_Soft_Pink_Rounded_Grip.3mf) | 866 | 1d 18h 03m · 675.30 g |

## Preset base and job settings

The project settings start with the saved **Creality K2 - KAMP** machine and **0.20mm Standard @Creality K2 - KAMP** process. They retain 200 mm/s outer walls, 300 mm/s inner walls, 12,000 mm/s² default acceleration and the 0.4 mm profile's 0.42 mm outer-wall and 0.50 mm first-layer line widths. Creality Print can further limit effective speeds through flow and cooling settings.

| CFS slots | Filament preset | Extrusion multiplier | Maximum volumetric speed |
| --- | --- | ---: | ---: |
| A, B, C | Stock Hyper PLA @Creality K2 0.4 nozzle | 0.95 | 23 mm³/s |
| D | Saved PolyLite PLA Pro Metallic @Creality K2 0.4 nozzle | 0.96 | 12 mm³/s |

The palette keeps 20% red for the soft-pink mix and 25% blue for the roofs. All gold deposits print at **0.20 mm**. The star uses 0.08 and 0.10 mm elsewhere, and the grip also uses 0.12 mm. Both have a 0.20 mm first layer. The projects use the K2's chute-change sequence and carry their exterior support cradles. The prime tower, generated support and brim are off.

The job turns off KAMP's overhang optimization because Creality Print would regenerate the layer schedule. Combined infill and thick internal bridges are off on the grip so the gold skin and interior paths both stay at 0.20 mm. The star retains KAMP's combined infill. [Creality layer generation source](https://github.com/CrealityOfficial/CrealityPrint/blob/v7.3.3/src/libslic3r/PrintObjectSlice.cpp#L227-L240)

Both saved projects were reimported and sliced in Creality Print 7.3.3.6461. The G-code has the listed extrusion multipliers and speed limits, and every gold extrusion uses its 0.20 mm layer. Printed color, adhesion, finish and cradle release remain physical checks. [Star cradle removal](../../cad/R6/pink_angled/README.md#clipping-and-release) · [Rounded grip cradle removal](../../cad/R6/pink_rounded_grip/README.md#printing-and-release)
