# R6 flat, two-piece star head

Print one decorated front and one rear tray. The **bow and raised outer star rim are one connected accent volume** on the front. The star field and inner lip share the background material with the rear. The two-pink production palette uses white for the castle, roofs, twinkles and scrolls, and gold for Mickey and the three flags. The [STEP](flat_two_piece_star.step) retains the roof geometry as a separately assignable volume. [Placement and material roles](placement.json) · [OrcaSlicer plates and CFS colors](../../../k2/R6_04_Pink_Flat/README.md)

The front retains the integrated bow's registration lands, concealed ribs and original relief. The pocket frame is fused to the rear cover. The parts meet on the original assembly Z = +0.90 mm plane with 5,137.36 mm² of bonding land. Once assembled, they enclose the original 55.00 × 1.80 mm bottom-loading card channel. The [rounded threaded grip](../pink_rounded_grip/README.md) fits at the same seat and remains removable.

## Flat printing

| Part | Pose | What touches the bed |
|---|---|---|
| Decorated front | Artwork up. Translate all six registered material volumes by Z −0.90 mm. | The flat card-contact surface has 10,041.94 mm² of section at print Z0.10. The highest bow detail reaches 13.10 mm. |
| Rear tray | Cavity down. Rotate 180° about assembly Y, then translate by Z +0.90 mm. | The frame presents 5,137.36 mm² at Z0.10. The card floor lands at Z1.80 with removable support underneath. Total height is 7.90 mm. |

For the opposite cavity-up rear pose, the protruding socket would place the large outside skin 4.10 mm above the bed. Its initial section would be only 24.70 mm² and its overhanging horizontal skin approximately 9,559 mm². Cavity-down keeps the floor supported from below and exposes the entire recess for cleaning before bonding.

Use the configured K2 0.4 mm Orca plates and preserve each multipart object's registration. The enforcer and blocker STLs are **Orca support modifiers**, already in print coordinates. Move them with their part. Each modifier's role appears in the [placement manifest](placement.json).

## Support access

- The bow tails start at print Z6.00. Two bed-reachable support regions span 263.07 mm² beneath their exposed ends. Additional removable support may start on the hidden carrier at Z2.00 and hidden rim at Z3.80. These two transition regions span 118.77 and 30.43 mm². Their envelopes clear the bow through a 100 mm pull toward the grip end (print −Y). The masks exclude the enclosed center below the knot.
- The rear enforcer follows the open floor and the split cheeks. Its tested support envelope stops at Z1.60. The thread blocker excludes the upper thread. The open floor and tail support envelopes both clear their parts when pulled down. [Geometry and extraction measurements](support_regions.json)
- Once the parts cool, remove the supports below the exposed bow tails. Draw the transition supports toward the grip end. Lift the rear tray off its support and peel away the grid through the open face. Remove every support fragment from the floor, cheeks and thread before bringing the halves together.

## Assembly and fit

1. Dry-align the flat perimeter lands and match the two halves of the screw entrance. With the grip removed, slide a nonessential sample card to the upper stop and back out. Check gentle hand engagement of the rounded grip and verify that the seated grip retains the card.
2. Remove the card and grip. Apply a thin film of PLA-compatible adhesive to the flat perimeter lands, set back from the pocket walls, mouth and thread. Align the outline and socket halves, clamp across the lands and allow the adhesive to cure according to its instructions.
3. Check card loading and release, grip fit and retention, then try the actual reader. The bow needs no separate assembly. Support removal, the printed card floor, the bond, screw torque, reader range and color appearance require physical tests.

The [validator](validate_flat.py) checks the assembled geometry against the previous integrated pink head, verifies the front/rear bond and bow, and tests two card gauges and the actual rounded grip. [Validation report](validation_report.json) · [R6 mechanical and artwork provenance](../README.md#rebuild-and-source)

Rebuild from this directory using the repository's CadQuery environment.

```powershell
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build_head.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B support_regions.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate_flat.py
```
