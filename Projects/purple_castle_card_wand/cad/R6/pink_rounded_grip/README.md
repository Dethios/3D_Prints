# R6 rounded pink grip

This replacement grip restores the back of the pink handle and all three gold bands to their original elliptical sections. It fits the [two-piece pink R6 head](../pink_angled/README.md). The center shaft section at assembly Y = −200 mm is 23.55 mm wide and 18.85 mm deep. The widest pommel band is 30.96 × 20.24 mm. The deepest gold rear extends 2.32 mm beyond the previous flat.

The [editable generator](build_rounded.py) uses the 26 ruled-loft stations and three band intervals from the [source handle](../../build_wand.py), with the R6 axial offset of −9.35 mm. It adds the clipped portion behind the former Z = −7.80 mm plane to the released pink and gold solids. The previous rear plane occupied 2,561.13 mm² on the pink body and 454.89 mm² on the gold bands. Both planar areas now measure zero. The [registered STEP](rounded_grip.step) contains the pink core and the three rings. [Part and fit measurements](grip_validation.json)

## Printing and release

Use the corresponding Creality Print grip plate on the K2 with the 0.6 mm nozzle and PLA. Pink and gold form one printed grip. The physical slot C white truss is sacrificial. The grip axis rises 55° with the pommel starting 1.20 mm above the bed on its support. The full group occupies 46.00 × 160.52 × 211.99 mm. If importing meshes, place the [pink core](grip_pink.stl) and [gold rings](grip_gold.stl) together and apply the assembly transform once. The [cradle](grip_cradle.stl) is already in print coordinates. Translate the entire group together to place it. [Placement manifest](placement.json)

After cooling, lift the grip and truss together. Clip the 0.84 mm starter neck through the access slots under the pommel. Clip the eight narrow rear contacts where the truss meets the pink surface, then move the truss straight down in print Z. Trim the tips flush. The contacts follow the restored ellipse and clear the gold rings. The screw and seating guard has 7.66 mm clearance to the truss. [Cut positions](grip_cradle_contacts.json) · [Cradle and extraction checks](cradle_validation.json)

The fixed head and card mouth use the released R6 fit. Check the actual grip in the head by hand and confirm that a sample card loads, is retained when the grip is seated, and releases after removal. Printed color, surface finish, release force and physical screw fit still require a trial.

## Rebuild

From this directory, run the commands in the repository's CadQuery environment. The [R6 source record](../README.md#rebuild-and-source) gives the mechanical attribution and artwork provenance.

```powershell
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build_rounded.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build_support.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate_rounded.py parts
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate_rounded.py fixture
```
