# K2 0.4 mm angled CFS swatch

The saved Creality Print plates below are reference builds. New print generation uses [the OrcaSlicer CLI workflow](../../../../PRINT_WORKFLOW.md#generate-a-print-with-orcaslicer-cli). Recreate and verify the color recipe in Orca before generating replacements. Orca 2.5.3 lacks the dedicated Creality minimum mixed-sublayer thickness setting.

The [calibration 3MF](K2_04_PLA_R6_Angled_CFS_and_Pink_Swatch.3mf) was authored in Creality Print 7.3.3. Fit the 0.4 mm nozzle and load the same PLA spools planned for the wand. A is blue, B is red, C is white, and D is metallic gold.

Both rows have 60° test faces. The front row is four pink chips. The rear wedge starts its dedicated color-change sequence after the pink chips finish. It prints red to white twice, then blue to white twice, then gold to white twice.

| Front row from the left | Red cadence | Red share of deposited height above the white first layer |
| --- | --- | ---: |
| 1 | 1 in 8 layers | 12.5% |
| 2 | 1 in 6 layers | 17.0% |
| 3 | 1 in 5 layers, the wand recipe | 20.0% |
| 4 | 1 in 4 layers | 25.0% |

Compare the **angled faces** of the pink chips. Each has a white top layer. For carryover, look for outgoing color on the first part of each following white band on the rear wedge. For extrusion restart, look for thin or missing lines immediately after each swap. The rear wedge labels below use the first white layer in each verified pair.

| Transition | First white layers |
| --- | --- |
| B red → C white | Z 4.70 and 5.60 mm |
| A blue → C white | Z 6.50 and 7.40 mm |
| D gold → C white | Z 8.30 and 9.20 mm |

Creality Print 7.3.3.6461 reimported and sliced the project at a 0.20 mm first layer and adaptive 0.08, 0.10 and 0.12 mm model layers. The prime tower is off. The exported K2 firmware tool changes use the same chute and wiper sequence as the wand. The slice has 100 layers and 44 changes. Creality Print estimates 3 h 52 min and 39.79 g including purge. Printed shades, carryover, restart quality and actual purge use remain physical checks. Swaps on the 0.6 mm wand nozzle may behave differently. [Soft-pink wand guide](../R6_06_Pink_Angled/README.md)

The [editable swatch generator](../../cad/R6/cfs_swatch/build_swatch.py) creates the wedges and their registered color boundaries. Run it from the repository root with `--output` set to a scratch directory to regenerate the eight meshes and placement manifest.
