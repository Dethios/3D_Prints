# R6 stacked-color castle wand

Print four pieces from the registered material groups in [placement.json](placement.json). Each STL is in its own group’s print coordinates in millimeters. Apply the same XY move to every material volume in a group. The stored assembly-to-print transform has already been applied to the meshes. Its inverse returns each piece to the common assembly coordinates.

| Piece | Geometry and orientation |
| --- | --- |
| Front | Decorated face up, with the original flat bonding surface on the bed. The raised outer star and its inner lip have a 0.50 mm white cap over red. The exposed castle field has a 0.30 mm white cap over red. |
| Rear | Original pocket and split socket. Print cavity down with the source rear open-floor support enforcer and thread blocker. The exterior back and sidewalls have white over red. |
| Bow | Independent, relief up. A 0.50 mm white cap covers one 0.10 mm red stratum on the upper artwork. The underside and walls also use the exterior treatment. |
| Grip | Lay the shortened shaft horizontally in the supplied pose. The shaft, three flush gold bands and retained cuff fit a 15.60 mm diameter envelope. The original male thread and clearance recess register to the same seat. |

The three curved roofs each have a single 0.10 mm blue stratum under 0.30 mm of white at their broad crowns. The standing castle, scrolls and star details use their source white geometry. Mickey and the three flags use their source gold geometry. Use 0.10 mm regular layers. A 0.50 mm bottom viewed through a 0.20 mm first layer comprises that layer and three subsequent 0.10 mm layers. Vertical walls use 0.50 mm of white radially with a 0.45 mm red backing, sized for the K2’s 0.4 mm nozzle. The 16-direction construction allows up to 0.010 mm additional white on a flat vertical wall.

## Assembly and fit

Dry-fit the bow over the two molded locating ribs on the front before applying adhesive. Its sockets restore the R6 design’s nominal 0.20 mm side clearance and 0.23 mm headroom. The broad planar loop lands support the bond. Apply a thin layer of PLA-compatible adhesive on those lands and keep the tails free. The bow installs straight toward the front along assembly −Z.

Align the front and rear perimeter lands at assembly Z +0.90 mm. Keep adhesive out of the 55.00 × 1.80 mm card channel, loading mouth and split female thread. Verify card passage and gentle thread engagement with the actual mating parts during dry assembly. The original [R6 interface and fit coupons](../README.md) provide a physical check of the card channel, screw and cuff. Optical shade depends on the selected red, white and blue spools.

## Rebuild and inspect

[build.py](build.py) is the editable generator. It verifies the released input files, recovers the original detachable bow and rim, forms the buried color volumes and generates the shortened grip. The binary STLs contain the fabrication geometry. Their NPZ counterparts preserve indexed vertices and triangles for direct 3MF packaging. The white material includes the structural core beneath the single color stratum. Interior cavity faces carry inward winding.

From this directory, run the following with the workspace Python environment.

```powershell
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B build.py
& 'D:/Build/3D Prints/.venv/Scripts/python.exe' -B validate.py
```

The validator reads the selected three-object 3MF, checks the registered source triangles, reloads the 14 material STLs, and measures 14 vertical optical columns and four sidewalls. It also checks the protected grip area, component envelopes and material contact residuals. The source plate SHA-256, exact coordinates and measured values are in [validation.json](validation.json). The generator can reproduce the solid geometry from the recorded release inputs when the original user-edited plate is unavailable. Repeating the source-plate comparison requires that exact 3MF.
