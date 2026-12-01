# R6 layered-pink wand

Open [the sliced build plate](K2_04_PLA_Castle_R6_Stacked_Pink_KAMP_0p10.3mf) in **OrcaSlicer 2.5.3** for the **Creality K2 with 0.4 mm nozzle**. The plate has four independent objects. The star front and rear lie flat, the bow prints separately, and the shortened grip lies on its side. The source is the user-supplied R6 flat face project with SHA-256 `c91e19cc6e2cd3de0091801a85014c4b00231e9478603a2acb15885c482d6469`. [Editable CAD and assembly](../../cad/R6/stacked_pink/README.md)

| Region | Buried color | White cover |
| --- | --- | --- |
| Outer star rim and separate bow | One 0.10 mm red face layer | Five 0.10 mm layers |
| Inner star background | One 0.10 mm red face layer | Three 0.10 mm layers |
| Three castle roofs | One 0.10 mm blue face layer | Three 0.10 mm layers |
| Pink exterior walls and bottoms | Red sublayer | Nominal 0.50 mm skin |

The castle walls, curls and accents use the solid white and gold artwork from the source. The bottom thickness includes the 0.20 mm first layer. The grip is 190.18 mm long and 15.60 mm in diameter, with the original mating thread and seating surface. The original bow sockets locate the separate bow.

The plate uses the saved `0.20mm Standard @Creality K2 - KAMP` preset, which has an actual 0.10 mm regular layer height. It uses a 0.20 mm first layer and the K2 chute with the prime tower disabled. The attached source's extrusion multipliers and flow caps are preserved. OrcaSlicer 2.5.3 rejects the inherited 30 mm cutter-retraction value, so the plate uses the project launcher's compatible 18 mm value.

| CFS slot | Filament | Flow ratio | Max volumetric speed |
| --- | --- | ---: | ---: |
| A / T0 | Creality Hyper PLA blue | 0.95 | 23 mm³/s |
| B / T1 | Creality Hyper PLA red | 0.95 | 23 mm³/s |
| C / T2 | Creality Hyper PLA white | 0.95 | 23 mm³/s |
| D / T3 | Polymaker Panchroma Silk Gold PLA | 0.98 | 12 mm³/s |

OrcaSlicer estimates **13h 40m and 108.40 g**, with 326 physical filament changes. The slicer verified 155 model layers and the expected filament sequence at 17 sampled columns, including the rim, field, all three roofs, the bow, and the handle. The rear pocket support ends at Z1.60 mm and clears the threads. Remove the pocket and grip supports before assembly. Physical color, bonding and printed fit remain untested. [Slicer preflight](preflight.json) · [Fit and shell verification](../../cad/R6/stacked_pink/validation.json) · [KromaCut layered color workflow](https://kromacut.com/docs/flat-paint)
