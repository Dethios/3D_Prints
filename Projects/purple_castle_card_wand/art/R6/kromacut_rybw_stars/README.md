# R6 flat star KromaCut inputs for RYBW Hyper PLA

These first-stage images follow the two star parts in `K2_04_PLA_Castle_R6_Flat_Star_Face_PLA_11h54m.gcode`, completed November 30, 2026. Import each PNG separately and set **Pixel Size (XY)** to **0.25 mm**. In Auto-paint, enable **Flat Paint** and **Face-up, no clear layer**. Both inputs use hard-edged RGB colors with binary alpha. [KromaCut image sizing](https://kromacut.com/docs/loading-images#physical-size-in-3d) · [KromaCut Flat Paint](https://kromacut.com/docs/flat-paint)

| PNG | Image size | Occupied size | SHA-256 |
| --- | ---: | ---: | --- |
| [Front star](r6_rybw_front_star.png) | 472 × 512 px | 118.00 × 128.00 mm | `7e60c09f2ec9b9c1d3368c3ff16953651dbf69fc3ab9bbc237425f39ff5c96a4` |
| [Rear star](r6_rybw_rear_star.png) | 518 × 489 px | 129.50 × 122.25 mm | `907f406fee1899253147af5d5d1405011fef4138899f33d31ca23264b3cbb3be` |

## Color targets

The current Creality Hyper PLA CFS slots are A blue `#0A2989`, B red `#C12E1F`, C white `#FFFFFF` and D yellow `#FCE300`. These are the RFID display swatches. Optical calibration for the four spools is pending. The PNG values are appearance targets for KromaCut's optical mixing. Achievable shades and layer recipes depend on the calibration.

| Artwork region | sRGB target |
| --- | --- |
| Front field and plain rear | `#F6BBD5` |
| Castle, twinkles and scrolls | `#FFFEF9` |
| Roofs | `#ADD8EE` |
| Flags and emblem | `#F2BB55` |
| Bow loops | `#E985B0` |
| Bow tails and folds | `#CA5788` |
| Bow knot | `#F0A3C4` |

## Registration and rebuild

- **Front.** Copy the previous local `art/R6/kromacut_flat/r6_kromacut_input.png` byte for byte. The source has the same hash as the front PNG above. The earlier fitted view is at `art/R6/kromacut_flat/r6_fitted_front.png`, SHA-256 `333f8128c42970d6d31f2b2404ca0917dc5ecb88b6a81cd451421d360d98a090`. Its rim is illustrative. The PNG covers the castle, scrolls, inner field and integral bow. The raised rim remains outside the mask except where the bow crosses it. The [editable R6 SVG](../castle_front.svg) has SHA-256 `9258a0a0d2347132d66720457b8056754b517fe593edc0e7e249d5b1abef8e0e`. Its assembly registration is in the [artwork review](../art_review.md).
- **Rear.** Apply the rear matrix from the [placement guide](../../../cad/R6/pink_flat_head/placement.json) to [rear_background.stl](../../../cad/R6/pink_flat_head/rear_background.stl). Select the 323 triangles on rear-print Z +3.80 mm (assembly Z −2.90 mm) facing the rear viewer, then union their XY projections. Start with a 520 × 491 cell grid at X −65.00 mm and Y +62.00 mm in rear-print XY. Color only cells completely covered by the union with opaque `#F6BBD5`, set other cells to transparent black and crop to the nonzero alpha bounds. Save as RGBA at 101.6 dpi. The lower-center notch follows the rear socket root, which spans 33.00 mm at assembly Y −46.50 mm.

For zero-based column `c` and row `r`, the pixel centers map to the following assembly coordinates in millimeters. +Y points toward the upper star point. The rear viewer's X runs opposite assembly X.

| View | Assembly X | Assembly Y | Occupied box center in assembly XY |
| --- | --- | --- | --- |
| Front, looking from +Z | `-59.00 + (c + 0.5) * 0.25` | `56.50 - (r + 0.5) * 0.25` | (0.00, −7.50) mm |
| Rear, looking from −Z | `64.75 - (c + 0.5) * 0.25` | `61.75 - (r + 0.5) * 0.25` | (0.00, +0.625) mm |

If KromaCut centers an export, measure its actual transform before applying these offsets. The rear also needs its rear-view orientation when brought into assembly coordinates.

| Mechanical reference | SHA-256 |
| --- | --- |
| [Local combined plate used for this print](../../../k2/R6_04_Pink_Flat/K2_04_PLA_Castle_R6_Flat_Star_Face.3mf) | `c91e19cc6e2cd3de0091801a85014c4b00231e9478603a2acb15885c482d6469` |
| [Rear mesh](../../../cad/R6/pink_flat_head/rear_background.stl) | `c2b95d38cced4deb0ae46bfb5802e173ecbee8de1dd9f140ef7d3ca574bcbdd9` |
| [Placement guide](../../../cad/R6/pink_flat_head/placement.json) | `514f97aa13ad057b059daea019309a81b3da48b4f1a58b96fb1fca1bbfcdaf7c` |

## Review

Both PNGs were reviewed at native pixel scale. Each opaque mask is one edge-connected region with no enclosed alpha holes. The front matched the previous registered input and its 2.12 mm flag staffs and nominal 0.80 mm scroll separation. The narrowest curl and pointed feature tips still need slicer review. The rear coverage is 9,495.19 mm² within the 9,562.74 mm² flat face. Its grid boundary differs from the continuous outline by up to 0.353 mm in the boundary check, with zero area outside the flat face or over the protruding socket. The saved plate's rear part matches the reference STL's 6,706 faces after applying the component transform, with a maximum vertex discrepancy of 0.000002 mm.

These PNGs describe the decorative surfaces. KromaCut layer recipes, CAD integration, slicer toolpaths and physical color remain pending. Mechanical provenance and the original attribution are recorded in the [R6 source notes](../../../cad/R6/README.md#rebuild-and-source).
