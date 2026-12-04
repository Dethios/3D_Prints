# CAD and Print Workflow

## Choose the source of truth

| Work | Design pathway |
| --- | --- |
| Existing crab or sorcerer ears, parameter changes, repeated variants | Edit the CadQuery generator and its inputs. Rebuild the matching STEP/STL set and run its validator. Preserve the reference meshes, mounting family and multipart coordinates. |
| New mechanical parts, interactive assembly or imported STEP inspection | Use Autodesk Fusion MCP. Start by listing open documents and confirm the target design and units. Use read-only inspection for dimensions and fit. For authorized edits, use a dedicated design, check the resulting features and bodies, and save when requested. Retain the editable Fusion design reference alongside the STEP exchange and print exports. |
| Standalone STL or 3MF with no planned geometry change | Inspect dimensions and mesh in OrcaSlicer and proceed to layer preview. For fit-critical changes, obtain the editable source or rebuild the affected feature in CAD. |

For Fusion-owned designs, verify the exported mesh independently. Use a project validator only when its geometry assumptions match the part. Check units, overall dimensions, expected body count and manifoldness. Keep intentional multipart bodies aligned. Record the target fit and critical dimensions in millimeters.

## Rebuild and preview

Blender is optional and currently uninstalled. Use Fusion for CAD and assembly inspection and OrcaSlicer for layer review. Install Blender when rendered assembly images or the existing automated preview scripts are needed. The Blender commands below require that installation.

Use Python 3.12 and a dedicated virtual environment. From the workspace root, `uv venv --python 3.12 .venv` and `uv pip install --python .venv/Scripts/python.exe -r Projects/sorcerer_ears_CAD_STL_v2/CAD/requirements.txt` prepare the pinned sorcerer environment. The requirements also include the crab project's documented CadQuery 2.7 and SciPy dependencies. Activate the environment or use its Python by absolute path. If the configured uv cache is inaccessible, use `uv --no-cache`.

Run each row from its project directory. Builds, validators and preview scripts can update files in that project. Use a scratch copy for comparisons or trial runs.

| Project | Build and validate in order | Render the exported geometry |
| --- | --- | --- |
| Earlier crab ears (`magnetic_treasure_crab_ears_v3/`) | `python cad/build_crab_v3.py`, then `python analysis/validate_v3.py` | `blender --background --python-exit-code 1 --python analysis/render_v3.py` |
| [NX3 crab ears](Projects/magnetic_treasure_crab_ears_NX3/README.md) | `python cad/build_crab_nx3.py` with the approved Sorcerer project beside it. Review the generated `validation_report.json` and check the layer preview after slicing. | Review the finished-kit render and the assembly together. |
| Sorcerer ears (`Projects/sorcerer_ears_CAD_STL_v2/`) | `python CAD/build_reference_mounts.py`, then `python CAD/check_and_position.py` | `blender --background --python-exit-code 1 --python CAD/render_reference_previews.py` |

For printer rewiring, choose the PUG gland and mount independently for the intended location and hardware. The [rewiring index](Printer/rewiring/README.md) records the local options and maker pages.

Use the full path to `blender.exe` if it is outside PATH. For a new Fusion design, import the exported print mesh in Blender when a visual review would help. Review decorative silhouettes, assembly clearances and orientation. Use the slicer for actual toolpaths.

## Generate a print with OrcaSlicer CLI

Use [tools/orca_slice.py](tools/orca_slice.py) for local G-code and native Orca 3MF on both printers. The Windows default is `C:\Program Files\OrcaSlicer\orca-slicer.exe`. Supply `--orca` for another installation. Open the resulting project in OrcaSlicer for layer review.

```powershell
python tools/orca_slice.py model.stl --printer k2 --nozzle 0.4 --material PLA --out .coordination/print/model-k2.3mf
python tools/orca_slice.py model.stl --printer voron --nozzle 0.5 --material ASA --out .coordination/print/model-voron.3mf
python tools/orca_slice.py reviewed.3mf --native --printer k2 --nozzle 0.4 --out .coordination/print/reviewed-k2.3mf
```

The bundled-profile route fetches and caches OrcaSlicer 2.5.3 profile JSON from the [upstream release tree](https://github.com/OrcaSlicer/OrcaSlicer/tree/v2.5.3/resources/profiles) on first use. It resolves inherited settings, arranges standalone STLs and preserves saved transforms in supported legacy plates. Use a distinct output path. The CLI emits G-code and a log beside the output project. For a multicolor legacy K2 plate, repeat `--material` in physical CFS order, including any positions needed to reach the last used slot. A native project uses its embedded settings. Review its presets, colors and custom G-code. The launcher rejects embedded post-processing scripts.

Old Prusa projects remain useful as source layouts. The converter handles mesh parts, paint and static ColorMix recipes used by the scripted layouts. Recheck variable layer heights, per-layer commands and any overrides specific to the old slicer. A Creality project with a custom mix or gradient needs an explicit Orca recipe. Orca 2.5.3 lacks Creality's dedicated minimum mixed-sublayer thickness control. Recreate and review the mix in Orca before using the native CLI route, and use a coupon to check the shade and layer pattern.

## Slice for the Voron 2

Select the Orca Voron 2.4 350 machine and process for the installed 0.4, 0.5 or 0.6 mm nozzle. The CLI uses the factory starting profiles and the workspace's 350 × 350 × 320 mm configured envelope, Klipper start and end macros, and layer-state reporting. Confirm the installed nozzle and usable volume before slicing.

The rebuilt toolhead will need a fresh tune before production. Confirm toolhead and probe clearances, Z offset, mesh and startup purge, then establish thermal and motion limits, input shaping, retraction, pressure advance and filament-specific flow. The old PrusaSlicer PIF and VictorCustom values are historical reference for that retune. Use the Orca starting profiles for digital preflight until the rebuilt machine is verified.

Inspect first-layer contact, wall continuity, islands, bridges, supports and blind magnet bores. Use a fit coupon or mount test strip in the intended material and orientation for tolerance-critical work. Save the reviewed Orca 3MF with revision and fit evidence. Transfer and print start are separate actions.

The printer's SSH endpoint is `192.168.1.37`. Use the `voron` alias once verified. Keep physical-printer credentials out of design bundles.

### Ellis 45° Voron layout

Ellis rotates parts 45° in the bed plane mainly to make rear seam placement more predictable across a plate. A straight move at 45° on a CoreXY printer uses one motor, which can improve the finish of some straight walls. Use the angle as a starting point and judge it against the actual seam preview, part shape and available bed space. [Ellis's 45° profile notes](https://github.com/AndrewEllis93/Ellis-SuperSlicer-Profiles/blob/master/README.md#45-degree-profile-vs-standard-profile)

1. Choose the print face for strength, surface finish, overhangs and magnet-pocket access. Apply +45° around Z in the slicer with the part flat on its chosen face and at 100% scale.
2. Arrange the rotated parts with room for brims and airflow. After auto-arranging, recheck rotations, spacing and bed bounds. [Ellis's part spacing notes](https://github.com/AndrewEllis93/Ellis-SuperSlicer-Profiles/blob/master/README.md#part-spacing--plating)
3. Check seam locations and layer paths. If using rear seams, aim a suitable edge toward the back of the plate and check where the slicer actually places the seam. Keep the tuned printer and filament settings. Treat the infill angle as a separate setting and review the resulting solid fill and bridges.
4. Save the 3MF with the selected settings. Reopen and slice it to confirm the final layout, first-layer adhesion features and pocket bridges.

The NX3 crab plate used +45° on all eight parts, 0° base infill angle, and 4 mm outer brims on the five mount pieces. Those settings were checked together in PrusaSlicer. Choose brim and infill settings for each future plate.

## Slice and print on the Creality K2 with CFS

The K2 has stock Costco hardware, one four-slot CFS and four bundled Unicorn nozzle sizes. Use Orca's `Creality K2 … nozzle` machine and the matching bundled Standard process by default. Keep bundled speed, acceleration, extrusion widths, flow ratio and volumetric limits as the production baseline. Set the intended material and keep required project-specific layer, support, brim, and color settings explicit. See [LAN access and installed software](Printer/README.md#creality-k2).

The 0.2 mm machine points to a missing Standard process in the 2.5.3 bundle, so use its bundled 0.10 mm HighDetail process. The launcher uses the repository's K2 start and purge sequence and keeps the prime tower off. Orca's 2.5.3 CLI rejects the factory 30 mm cutter-retraction field, so the launcher limits that field to the accepted 18 mm maximum where necessary. Check the first CFS swap on the actual printer.

### Prepare the plate and assign colors

1. Confirm the installed nozzle and select the corresponding printer and print presets. Use K2 presets and review any settings brought in by an imported 3MF. The profiles use a 260 × 260 × 260 mm print envelope.
2. Check that the CFS is connected and enabled. Load the intended spools, check that their material and color are correct on the printer, and assign a suitable slicer filament preset to each used slot. For a first multicolor check, use different colors of the same CFS-compatible filament type.
3. Import aligned STLs for each multicolor part together as a single multipart object, or open a 3MF and verify alignment and assignments. Assign each part to the intended extruder. Use multi-material painting for regions on a single mesh. [Importing multipart models](https://help.prusa3d.com/article/importing-multi-material-model_121191) · [Multi-material painting](https://help.prusa3d.com/article/multi-material-painting_262620)
4. Use the following mapping when the CFS shows the default slot assignments. For a single-color plate, assign all parts to whichever loaded slot you intend to use.

| Orca physical filament | G-code tool | CFS slot |
| --- | --- | --- |
| 1 | `T0` | 1 / A (`T1A`) |
| 2 | `T1` | 2 / B (`T1B`) |
| 3 | `T2` | 3 / C (`T1C`) |
| 4 | `T3` | 4 / D (`T1D`) |

### Review, transfer and print

1. Slice and preview by tool. Verify that each color appears in the right place, inspect thin details and color boundaries, and check the first layer, supports, bridges and any support or brim tool assignments. Save the configured project as 3MF and export the reviewed G-code.
2. The repository launcher disables the Orca prime tower for the K2 chute workflow. The K2 performs CFS swaps and flushes at its chute. When checking the G-code, confirm that firmware object polygons precede `START_PRINT`, the initial tool and temperature wait come before `LINE_PURGE`, `G92 E0` follows the purge before first-layer moves, and the file calls `END_PRINT`. The K2's `START_PRINT` already runs the adaptive mesh. [KAMP-K2](https://bbraeu.github.io/Creality-Helper-Script-Wiki-K2/helper-script/klipper-adaptive-meshing-and-purging-k2/) · [K2 CFS tool changes](https://bbraeu.github.io/Creality-Helper-Script-Wiki-K2/helper-script/cfs-k2/)
3. With authorization to transfer, upload the reviewed G-code to the K2 through Orca's CrealityPrint connection or the Mainsail file panel. Review Orca's native CFS mapping in its Send dialog. For raw G-code sent outside that dialog, verify the physical slots and the printer's mapping at start. Before starting, confirm the file, nozzle, clear build plate and purge chute, and physical CFS slot order. Match the spools to the tool numbers already encoded in the file. If starting from the Creality touchscreen, confirm CFS is enabled and review any filament mapping shown before starting. [Creality K2 user manual](https://wiki.creality.com/products/fully-enclosed/k2/%E5%A4%9A%E8%AF%AD%E7%A7%8D%E8%AF%B4%E6%98%8E%E4%B9%A6/k2-sm-001_%E8%AF%B4%E6%98%8E%E4%B9%A6%28%E8%8B%B1%E6%96%87%29.pdf)
4. Start only when authorized. For a new nozzle, filament or color combination, use a small test and watch the first layer and first change. Record whether the cut, retract, load and flush succeed and whether color carryover remains before committing to a full plate.

In the historical PrusaSlicer workflow, on November 22, 2026, all four presets passed local G-code checks on a four-slot test plate, a slot-1-only plate and a slot-4-only plate. The 12 exports verified the tool IDs and startup and shutdown sequence. Transfer, physical swaps, purge quality and printed results remain unverified by this check.
