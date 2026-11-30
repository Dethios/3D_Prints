# R6 upright star with removable cradle

The saved Creality Print plates below are reference builds. New print generation uses [the OrcaSlicer CLI workflow](../../../../PRINT_WORKFLOW.md#generate-a-print-with-orcaslicer-cli). Recreate and verify the color recipe in Orca before generating replacements. Orca 2.5.3 lacks the dedicated Creality minimum mixed-sublayer thickness setting.

## One-piece upright head for Creality Print

The [one-piece upright head](K2_06_PLA_Castle_R6_One_Piece_Upright.3mf) was authored in Creality Print 7.3.3. The front, rear and card-slot frame share one continuous body with the original relief colors and a removable blue cradle. The head stands 140.29 mm high with the threaded opening toward the bed. The pink bow and threaded grip attach after the cradle comes off. [Connected CAD and cradle removal](../../cad/R6/connected_upright/README.md)

Use the K2 0.6 mm nozzle with PLA loaded A blue, B red, C white and D metallic gold. The 0.20 mm first layer prints directly under both halves of the socket and under the cradle. The saved adaptive profile uses 0.16 and 0.20 mm model layers. Purple sublayers measure 0.08 or 0.10 mm. The castle roof uses 0.08 mm blue and 0.12 mm white.

Creality Print 7.3.3.6461 sliced the project as one object with 802 nominal layers and 2,600 CFS changes. The cradle provides the exterior support, and the card path stays clear of brim and generated support. The pocket roof bridges across 1.80 mm and the longest thread bridge path is 13.02 mm. The slicer estimates 5 days 23 hours and 1.76 kg including purge. Adhesion at the two socket halves, gold point finish, cradle release, color and card and grip fit remain physical checks.

## Earlier three-piece adaptive plate

The [combined adaptive plate](K2_06_PLA_Castle_R6_Combined_Adaptive.3mf) was authored in Creality Print 7.3.3. It fits the upright star front with its removable cradle, the flat rear shell and the flat card-slot frame on one K2 plate. The three pieces print separately for the [R6 dry fit and assembly](../../cad/R6/README.md). Use the 0.6 mm nozzle with A blue, B red, C white and D metallic gold PLA.

The 0.20 mm nominal and first layers use a saved adaptive profile with 0.16 mm in finer regions. The sliced blue/red walls use 0.08 + 0.08 mm or 0.10 + 0.10 mm sublayers. The roof region stays at 0.20 mm, so the 0.08 mm floor gives the roofs 0.08 mm blue and 0.12 mm white. The horizontal rear and frame can show the upper red band on top. The printed color depends on the actual spools and lighting. [Creality sublayer minimum](https://github.com/CrealityOfficial/CrealityPrint/releases/tag/v7.3.2#minimum-thickness-for-color-mixing-sublayers)

Creality Print 7.3.3.6461 sliced all three parts with 802 nominal layers, a 0.08 mm minimum deposited color sublayer and 2,600 physical tool changes. It estimated 5 days 22 hours and 1.76 kg including CFS changes and purge. The toolpaths stay on the bed and the checked support paths clear the card-contact and thread areas. The K2 start sequence selects the first tool and waits for temperature before `LINE_PURGE`. Print time, purge consumption, color, cradle release and card fit remain to be confirmed on the printer.

## Earlier PrusaSlicer trials

This local 0.6 mm PLA trial rotates the four unchanged star-face meshes 90° and prints them together with one disposable blue cradle. Six thin ties brace the star on its outer purple edges. Gapped supports catch the lower star points and curl undersides. The native project adds a small amount of slicer support below the star and blocks support at the threaded throat. The actual support toolpaths clear the card-contact and thread keepouts.

| Project | Purpose | PrusaSlicer toolpath estimate | CFS swaps |
| --- | --- | --- | ---: |
| [Cradle removal coupon](K2_06_PLA_Castle_R6_Upright_Cradle_Release_Coupon.3mf) | Test an actual lower point, gold rim and removable tie | 1 h 10 min | 356 |
| [Upright star trial](K2_06_PLA_Castle_R6_Upright_Star_Trial.3mf) | Four-color front at 90° | 10 h 18 min | 2,266 |
| [Flat star baseline](../R6_06_PLA/K2_06_PLA_Castle_R6_Star_Face.3mf) | Original face-up orientation | 3 h 23 min | 95 |

Both new projects contain gold and require the 0.6 mm nozzle. Open them with **File → Open Project**. Use 0.12 mm model layers and a 0.20 mm first layer. Keep the established load order A blue, B red, C white, D metallic gold. The coupon uses A, B and D. The full star uses all four. These time estimates do not include measured CFS cutting, loading and purge time.

Print the removal coupon at the workbench first. Let it cool, support the shell close to the tie and snip the tie with flush cutters. Lift off the cradle and remove the light separate support and any burrs. Check whether the gold point peels cleanly and whether the purple edge cracks or marks. The full plate repeats six purple-edge ties. Its central neck has about 13 mm² of direct bed contact, separate from the cradle and brim. Watch the first layers of the full star for neck adhesion. The coupon verifies local release and has a different foot. Discard all cradle fragments. The physical release force, final finish and actual color remain untested.

The sampled upright field shows blue and red on consecutive visible 0.12 mm layers. The flat field remains mostly red at the top. Upright printing exposes both colors, and the perceived color depends on the spools and lighting. The lower face bond, card slot and threads keep their original geometry. Before assembly, dry-fit the actual mixed-nozzle covers and grip and check the slot, bond and retention. Keep the prototype away from the child until those physical checks are complete.

[Split-nozzle plate guide](../R6_04_PLA/README.md) · [Cradle CAD and removal detail](../../cad/R6/upright_fixture/README.md) · [Upright toolpath audit](upright_audit.json) · [Coupon toolpath audit](coupon_audit.json)
