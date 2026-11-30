# R6 two-piece flat star head

Open each plate in OrcaSlicer 2.5.3 for the **K2 0.4 mm nozzle** with PLA. The main star prints flat with its bow integral to the face. The rear prints flat with the card pocket built in. The original rounded threaded grip fits the assembled head.

| Plate | Pose | OrcaSlicer estimate including purge |
| --- | --- | ---: |
| [Front star and integral bow](K2_04_PLA_Castle_R6_Flat_Star_Face.3mf) | Artwork face up | 2h 50m · 50.53 g |
| [Rear and card pocket](K2_04_PLA_Castle_R6_Flat_Rear_Card_Pocket.3mf) | Pocket opening down | 58m · 41.19 g |

![Front with deep pink rim and bow, and rear showing the open card pocket](two_pink_head_preview.png)

| CFS slot | Solid filament | Printed regions |
| --- | --- | --- |
| A | Lighter pink PLA | Star field and inner lip, rear tray, supports |
| B | Deeper pink PLA | Integral bow and raised outer star rim |
| C | White PLA | Castle, roofs, swirls and twinkles |
| D | Metallic gold PLA | Mickey and the three flags |

The preview shows representative shades. Both plates use fixed **0.20 mm layers** and the bundled K2 Standard process with the K2 chute-change start sequence. A–C use Orca's bundled K2 Generic PLA defaults, including 0.95 extrusion multiplier and 18 mm³/s cap. D retains the existing metallic gold calibration of 0.96 and 12 mm³/s on that base. The prime tower is off.

Supports use color A. The front's support zones reach the exposed tails and hidden underside of the bow. The rear support fills the accessible pocket opening and stops at Z1.60 mm, leaving a 0.20 mm release gap below the card floor. Orca's actual support toolpaths clear the protected thread regions on both plates. Remove the bow and pocket supports before dry fitting. [Support removal and assembly guide](../../cad/R6/pink_flat_head/README.md#support-access)

Both plates reopened and sliced in OrcaSlicer 2.5.3. The front has 60 CFS changes, and the rear uses only A. All gold deposition uses 0.20 mm. CAD checks found the original 55.00 × 1.80 mm card path and the original rounded-grip fit at the assembled seam. The underside of the bow retains a modeled bridge span of approximately 15 mm. Physical bridge finish, support release, bonding, printed fit and color remain to be checked. [CAD fit measurements](../../cad/R6/pink_flat_head/validation_report.json)
