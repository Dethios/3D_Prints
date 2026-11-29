# R6 one-piece upright card head

The purple star front, pocket frame and closed rear form one continuous solid. Import the [connected core](connected_head_purple.stl) with the released [gold, cream and blue head meshes](../print_parts/) as four aligned material volumes in one head. The [STEP assembly](connected_head.step) contains the same four groups at their original positions in millimeters. The existing pink bow mounts on the two front ribs after printing. The separate threaded grip closes the card entrance.

## Placement

Apply the same transform to all four head meshes. An assembly point `(x, y, z)` becomes `(x, −z, y + 78.35)` on the build plate. The screw axis then points straight up through print X = Y = 0 and the artwork faces negative print Y. Leave the [blue-A cradle](connected_cradle_blue_A.stl) in its supplied print orientation and translate all five volumes together. The combined pre-placement envelope is 143.60 × 37.00 × 140.288 mm.

The cradle was designed for K2 PLA with a 0.6 mm nozzle, 0.20 mm first layer and adaptive 0.16/0.20 mm nominal layers. The combs support the undersides of the front and rear skins. Each lower wing has a full-depth starter shelf outside the card width. The structural teeth and concealed bow-pad contacts have 0.20 mm nominal vertical clearance. The gold rim and curl catches have 0.24 mm. Six exterior cuttable ties brace the star. The [contact layout](cradle_layout.json) gives their positions and the model-to-print transform.

Use the external cradle with generated supports off. The 55.00 × 1.80 mm card channel closes at print Z106.25. Its roof must bridge the short span across print Y. The complete threaded throat also has a bridge near Z20.6. Inspect the slot and thread in the actual material before using the full assembly.

## Release and fit

1. Allow the assembly to cool. Lift the head and its cradle together. Support the star while clipping the three blue ties on each side, at print Z30.35, 54.35 and 87.00 mm.
2. Move the cradle 28 mm toward the decorated face while lowering it 7 mm relative to the star. Constrain the motion to roughly 4 mm forward for each 1 mm down. Cut any stuck tooth individually. Trim the six remnants flush and inspect the tips and screw entrance.
3. With the grip removed, pass the actual card through the full channel. Check the top stop, hand-seat the grip, then test retention and release. Dry-fit the pink bow on its two lands before bonding it. The printed head needs no assembly adhesive between its front, frame and rear.
4. Before a full production print, use an upright test section of the joined neck and card mouth to evaluate the two socket halves, bridge finish, screw seating and card clearance with the actual PLA, nozzle and process. The earlier R6 flat stack and front-only cradle coupon use different print geometries. Full connected-head bow fit, physical cradle release, repeated card and screw operation, drops and reader performance still require physical checks.

## Verification and source

The [generator](build_connected_head.py) fuses the three structural groups in the [frozen R6 STEP](../purple_castle_card_wand_R6.step). The [cradle generator](build_connected_cradle.py) rebuilds the original front fixture with revised gaps, adds the rear combs and wing shelves, opens the rear crossbar and clears the complete card and screw approach. The [cradle STEP](connected_cradle_blue_A.step) is already in print coordinates. The original maker and artwork provenance are recorded in the [R6 source notes](../README.md#rebuild-and-source).

The [validator](validate_connected.py) reloads STEP and STL, compares the new core with the three released mesh volumes, checks decorative contacts, sweeps two card gauges and the original grip, and verifies the modeled fixture can be removed. At print Z17.70, each emerging wing covers 6.045 mm². Of that area, 5.353 mm² lies directly above fixture at Z17.45. The fixed fixture clears the full-width card access envelope by 0.300 mm and the conservative thread envelope by 0.350 mm. The 281 sampled extraction poses after tie cutting had zero measured interference. [Measured results](validation_report.json)

Run the following from this directory in the repository's CadQuery environment.

```powershell
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build_connected_head.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build_connected_cradle.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate_connected.py
```
