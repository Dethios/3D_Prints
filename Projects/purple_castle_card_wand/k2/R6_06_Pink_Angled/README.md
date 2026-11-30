# R6 soft pink angled wand for Creality Print

The saved Creality Print plates below are reference builds. New print generation uses [the OrcaSlicer CLI workflow](../../../../PRINT_WORKFLOW.md#generate-a-print-with-orcaslicer-cli). Recreate and verify the color recipe in Orca before generating replacements. Orca 2.5.3 lacks the dedicated Creality minimum mixed-sublayer thickness setting.

For the current 0.4 mm nozzle setup, open the [K2 KAMP production plates](../R6_04_Pink_Angled/README.md).

The reference 3MFs were authored in Creality Print 7.3.3. Use the K2 0.6 mm nozzle and PLA. The finished wand has two pieces. The pink bow is part of the star head, and the removable grip screws into the original R6 socket to close the card entry.

| Project | Print orientation | CFS changes | Creality Print estimate including purge |
| --- | --- | ---: | --- |
| [Star with integral bow](K2_06_PLA_Castle_R6_Soft_Pink_Angled_Star.3mf) | 65° face-up, apex down | 958 | 2d 21h 33m · 688.48 g |
| [Rounded threaded grip](K2_06_PLA_Castle_R6_Soft_Pink_Rounded_Grip.3mf) | 55°, pommel down | 1,079 | 2d 17h 44m · 717.01 g |

![Star and grip in their two angled print orientations with the removable cradles highlighted](print_pose_preview.png)

## Filaments and layer settings

| Slot | Filament | Role |
| --- | --- | --- |
| A / T0 | Creality Hyper PLA Blue | One in four light-blue roof layers |
| B / T1 | Creality Hyper PLA Red | One in five soft-pink layers |
| C / T2 | Creality Hyper PLA White | Remaining mixed layers, castle, swirls, twinkles and cradles |
| D / T3 | Polymaker PolyLite PLA Pro Metallic Gold | Mickey, the three flags and the three grip bands |

The star rim, star body, integral bow and grip body share the soft-pink recipe. The two whole-layer mixes use 20% red with 80% white and 25% blue with 75% white. Both projects have a 0.20 mm first layer. The star uses 0.08 and 0.10 mm adaptive model layers, and the grip uses 0.08, 0.10 and 0.12 mm. The colors in the preview represent the target palette. The finished shade depends on the loaded filaments, lighting and viewing distance.

The user-supplied `codex-clipboard-0bbb90d0-08de-4221-aa92-a15d8f0641ad.png` served as the palette guide. Its SHA-256 is `db4807795031d2c9224501f6c7fc7bd5bca128b418a505e8ddcd913054bbeb0c`. The STL and STEP use the released R6 silhouette and relief geometry. [R6 source and attribution notes](../../cad/R6/README.md#rebuild-and-source)

## Supports and verification

The angled star builds the closed end of the card pocket first and leaves the entry and threaded socket near the top. Three concealed webs under the bow support its lips and knot. The rounded grip restores the elliptical rear and wraps each gold band around it. Its original twin-rail brace uses eight conformal rear tabs plus the pommel starter. Both cradles print in white. Clip the starter neck and the marked rear tabs after cooling, then slide the cradle down in print Z. [Star clip locations](../../cad/R6/pink_angled/README.md#clipping-and-release) · [Rounded grip clip locations](../../cad/R6/pink_rounded_grip/README.md)

Creality Print 7.3.3.6461 reimported and sliced each project with its exterior cradle and the verified K2 line-purge sequence. The physical toolpaths preserve the 0.08 mm minimum and the assigned color regions. The card loading and grip fit passed digital checks. The cuff has an 8.21 mm slicer-marked overhang path where the model remains attached. Printed color, pommel and cuff finish, adhesion, release and fit remain to be checked physically.
