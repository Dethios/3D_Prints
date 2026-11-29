# R6 pink castle card wand

The finished wand has **two pieces**. The star, closed card frame, rear wall, raised rim and bow print as one head. The threaded grip prints separately. Unscrew the grip to slide a card into the head through its lower edge. Both white print cradles are sacrificial.

The [assembled STEP](pink_castle_wand.step) retains the released R6 outer contours, card pocket, shoulder and thread axes. The bow is united to the two original broad lands. Its obsolete locating sockets are filled, and three concealed webs carry the leading edges of the loops and knot during printing. The webs stay within the existing bow outline.

## Color and registration

| Feature | Intended color |
|---|---|
| Star field, raised perimeter, bow and main grip | Soft pink |
| Mickey, three pennants and three grip bands | Gold |
| Castle façade and cornices, both twinkles and both scrolls | White |
| Three roofs | Light blue |

The meshes use the same closed-assembly coordinates as the original R6. The head has five registered print volumes. Its two white volumes retain the original shared scroll-to-castle boundaries as independently watertight shells. The grip has two. A material volume can contain several distinct decorative solids welded to the same structural piece during printing. [Exact feature assignments](feature_colors.json)

## Tilted plates

| Plate | Pose and model envelope | Cradle at the bed |
|---|---|---|
| Head | The decorated face points upward at 65° above the bed, with the upper star apex down. The model spans 130.00 × 68.99 × 130.91 mm. | The apex starts at Z1.20 on a cuttable starter strip. The external rear frame has 2,184.93 mm² of section at Z0.10. A gapped shelf supports the outside of the socket shoulder. |
| Grip | The grip axis rises 55° from the bed, pommel down and rear flat toward the cradle. The model spans 30.96 × 151.44 × 210.79 mm. | The pommel starts at Z1.20. Twin inclined rails and crossed braces reach the flat rear chord. The cradle section at Z0.10 is 1,579.16 mm². |

The downward apex places the head's card stop below the open mouth and builds the screw features near the top. The neck-down R6 arrangement starts on two thread halves and must bridge its closed card stop later. The inclined grip puts successive color layers across the long pink shaft. Its rear chord provides accessible cut sites clear of the three gold bands and male thread.

The [placement manifest](placement.json) gives the two row-major transforms. Transform all material volumes of a piece together, leave that piece's cradle in its supplied print coordinates, then translate the whole group in XY for bed placement. Keep the 1.20 mm separation between model and bed. Use the matched 0.6 mm K2 PLA plates with their configured mixed layers and physical white C for the cradle.

## Clipping and release

1. Let the plate cool and lift the part and cradle together. Support the part close to each cut. Use fine flush cutters.
2. Clip the narrowed starter beneath the apex or pommel through the two side slots. Each starter neck is 0.84 mm wide. Clip the **10 rear head contacts** or the **8 rear grip contacts**. Each touches a smooth pink rear surface on a 1.00 × 1.75 mm face.
3. The head has five pairs of contacts. In released front-view assembly coordinates `(X,Y)` in mm they are `(±4,53)`, `(±23,23)`, `(±52,13)`, `(±30,−16)` and `(±21,−47)`. Along the grip there are pairs near the pommel and cuff and four staggered contacts along the shaft. The [head cut map](head_cradle_contacts.json) and [grip cut map](grip_cradle_contacts.json) give every site and cutting envelope.
4. Hold the model steady and move the cradle directly down along print Z. Trim the clipped tips flush, then check the back surface and remove loose fragments. Test the actual card, screw action and retention by hand. Check the intended reader with the loaded wand.

The starter wings have 0.18 mm nominal vertical release gaps. The rear shoulder shelf has 0.20 mm. The confined central starter and rear contacts are intentional cut joints. Both cradles cleared the full release motion in 285 sampled positions after clipping. The head cradle clears the conservative full-width card approach by 2.00 mm and the R6.25 mm female-bore envelope by 0.413 mm. The grip cradle clears the screw and seating guard by 7.664 mm. [Head cradle measurements](head_cradle_validation.json) · [Grip cradle measurements](grip_cradle_validation.json)

## Verification and physical checks

The CAD and mesh checks reopen the seven material volumes, establish one connected printable model per piece, test 0.76 and 1.20 mm cards and move the released grip along its 3 mm pitch through 21 mm of withdrawal. The layer-section checks sampled 0.16 and 0.20 mm nominal layers. All three isolated starts on the head had cradle material below them. The grip has only its pommel start. Neither cradle had an unanchored starting region over 0.10 mm² in either test. [Part validation](parts_validation.json)

Before committing to a pair of full prints, a representative test section should include the actual tilted starter, a rear cut joint and the female thread and mating grip section. The earlier flat R6 coupons have different layer and load directions. Actual mixed colors, adhesion, cutter access, bridge sag, long-grip stability, opening torque, wear and reader performance require physical checks.

## Rebuild

Run these commands from this directory in the repository's CadQuery environment. The part generator reads the released R6 STEP, connected core, artwork labels and original registered meshes. The cradle builder reads the seven final STLs. The [R6 source notes](../README.md#rebuild-and-source) record the original maker attribution and artwork provenance.

```powershell
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build_parts.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B pose.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build_cradles.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate.py parts
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate.py head
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate.py grip
```
