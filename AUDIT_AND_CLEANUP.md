# Autodesk Fusion Design Audit & Cleanup Guide — `might-oak-nozzle.f3d`

## 1. Executive Summary & Deliverables

`might-oak-nozzle.f3d` is an inch-unit parametric Autodesk Fusion design (`f3d:manifest-3-2-0-0`, Autodesk ShapeManager `ASM 232.8.1.65535`, physical material `Steel, mill finish`) modeling a **24-jet "Mighty Oak" fountain nozzle** (3 concentric rings × 8 jets at `5.1°`, `15.0°`, and `40.0°` exit tilt angles) above a `6.000 in` (`152.40 mm`) cylindrical base and `6.500 in` (`165.10 mm`) externally threaded mounting collar.

### Branch Deliverables
| File | Purpose | Verification Status |
| :--- | :--- | :--- |
| `might-oak-nozzle.f3d` | Original parametric Fusion archive (kept bit-for-bit intact so zero parametric history is risked). | Decoded & audited (`51` timeline items, `13` sketches, `207` native parameters). |
| `might-oak-nozzle-cleaned.f3d` | Cleaned 2-body B-Rep `.f3d` archive with the stray negative-`Z` scrap sleeve (`f3d:brep:entity#59`, `Z = -19.05 .. 0 mm`) removed and the upper threaded collar (`f3d:brep:entity#58`) unhidden. | `cadmpeg check: OK (0 errors, 0 warnings)`. *(Note: holds evaluated B-Rep geometry; use `CleanupMightOakNozzle.py` on `might-oak-nozzle.f3d` for full parametric timeline edits.)* |
| `might-oak-nozzle-cleaned.step` | Clean AP242-E3 STEP export (`step:ap242-e3`) containing only the 2 valid above-bed solids (`Z = 0 .. 175.36 mm`), ready for slicing, CFD, or CAM inspection. | `cadmpeg check: OK (0 errors, 0 warnings)`. |
| `fusion_scripts/CleanupMightOakNozzle/` | One-click Autodesk Fusion Python script (`adsk.core` / `adsk.fusion`) + `.manifest` runnable via **Utilities → Scripts and Add-Ins**. | Creates `22` User Parameters, rebinds `71` `d*` parameters, deletes suppressed `Hole4`/`Hole2`/`Hole3`, deletes `Split9` & `Split10`, converts `Extrude3` to `One Side` + `Join`, fixes `Thread7` & `Extrude4`, fixes `outter*` typos, and runs `computeAll()`. |

---

## 2. Component, Body & Archive Audit

- **Component Hierarchy:** Single root component (`f3d:model:product-definition#root`), `0` subcomponents/occurrences.
- **Active Solid Bodies (`3` in `BREP.3e325d42-c07a-447f-9a86-7c8ba4d7be2c.smbh`, plus `56` historical/consumed body bindings in `BulkStream.dat`):**

| Body | Native / CADIR ID | Visible | Bounding Box (`mm`) | Faces | True Volume | Status / Issue |
| :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| **`Body1`** | `0_3022` / `f3d:brep:entity#29` (ASM `189`) | Yes | `X,Y: ±119.147`, `Z: [0.000, 175.359]` | `1,287` | `693,739 mm³` (`42.335 in³`) | Main 24-jet nozzle crown + `6.000 in` (`R = 76.200 mm`) smooth base. Missing boolean join with threaded collar. |
| **Unnamed Collar** | `0_4326` / `f3d:brep:entity#58` (ASM `190`) | **No** (Hidden) | `X,Y: ±82.382`, `Z: [0.000, 19.050]` | `11` | `44,888 mm³` (`2.739 in³`) | Created by `[43] Extrude3` as `New Body` instead of `Join`. Inner cylinder (`R = 76.200 mm`) is zero-clearance coincident with `Body1`. |
| **Unnamed Scrap Sleeve** | `0_111602` / `f3d:brep:entity#59` (ASM `191`) | **No** (Hidden) | `X,Y: ±82.382`, `Z: [-19.050, 0.000]` | `7` | `49,761 mm³` (`3.037 in³`) | **Stray dead body below `Z = 0`!** Leftover lower half of symmetric `Extrude3` after `[50] Split9` kept all bodies. Exports into STEP/STL/USD unless removed. |

---

## 3. Complete 51-Feature Timeline & Design History Audit

### Timeline Inventory (`[0]`–`[50]`)
| Ord | Feature Name | Type | Inputs / Key Parameters | Audit Finding |
| :-: | :--- | :--- | :--- | :--- |
| `0` | `bottom` (`Sketch1`) | Sketch | XY plane (`Z = 0`); `d1=6 in`, `d316=6.5 in`, `d2=0.75 in`, `d3=1.75 in`, `d5=2.25 deg`, `d7=d9=2.6 in`, `d8=13.75 deg`, `d10=8.5 deg` | Master inlet layout. `d7` and `d9` duplicate `2.6 in`; inner/middle/outer angles are slightly asymmetric within the `45°` sector (see Section 5.2). |
| `1` | `outter` (`WorkPlane1`) | Plane | `d12 = 90 deg` through outer radial line (`13.75°`) | Typo in name (`outter`). |
| `2` | `outter-tube` (`Sketch2`) | Sketch | On `outter`; `d13=1 in`, `d18=0.5 in`, `d19=180 deg`, `d20=1.5 in`, `d22=1.5 in`, `d24=140 deg`, `d36=90 deg`, `d57=1.5 in` | Typo in name (`outter-tube`). `1.5 in` repeated 3× as unlinked literals. |
| `3` | `outter-ring` (`Sketch8`) | Sketch | On `outter`; projects `outter-tube`; `d169=0.03 in`, `d170=-d169`, `d173=d169*2` | Typo (`outter-ring`) and inconsistent naming vs `inner-rib` / `middle-rib`. |
| `4` | `Sweep4` | Sweep | `New Body`; profile from `bottom` (`0.75 in`), path `outter-tube` | Default feature name. |
| `5` | `Revolve1` | Revolve | `New Body`; profile `outter-ring`, `d174 = 360 deg` around Z | **Inefficient:** revolves full `360°` only to have `315°` split & discarded in `[17]–[18]`. Revolving `45 deg` (or `sector_angle`) avoids `Split2` + `RemoveBody`. |
| `6` | `inner` (`WorkPlane2`) | Plane | `d25 = 90 deg` through inner radial line (`2.25°`) | Clean. |
| `7` | `inner-tube` (`Sketch3`) | Sketch | On `inner`; `d64=1 in`, `d65=2 in`, `d66=165 deg`, `d67=1.5 in`, `d68=1.5 in`, `d69=160 deg`, `d70=1 in`, `d181=7.25 in` | Clean sweep trajectory (`8` dims, `6` geom constraints). |
| `8` | `inner-rib` (`Sketch12`) | Sketch | On `inner`; `33` dimensions (`d185..d232`) | **Fragile duplication:** Instead of projecting `inner-tube` and offsetting `±0.03 in` (like `outter-ring`), `inner-rib` manually redraws and re-dimensions the entire `inner-tube` trajectory twice (`1 in`, `2 in`, `165 deg`, `1.5 in`, `160 deg`, `7.25 in`, `0.03 in` ×8). Editing `inner-tube` alone desynchronizes `Revolve2`! |
| `9` | `Sweep5` | Sweep | `New Body`; profile from `bottom` (`0.75 in`), path `inner-tube` | Default feature name. |
| `10` | `Revolve2` | Revolve | `New Body`; profile `inner-rib`, `d233 = 360 deg` | Same `360°` revolve + split waste as `Revolve1`; top rim (`Z = 174.537 mm`) grazes `inner-tube` exit rim (`Z = 174.53 mm`), creating micro-slivers. |
| `11` | `middle` (`WorkPlane3`) | Plane | `d31 = 90 deg` through middle radial line (`-8.5°`) | Clean. |
| `12` | `middle-tube` (`Sketch4`) | Sketch | On `middle`; `d77=0.5 in`, `d78=2 in`, `d79=165 deg`, `d80=1.5 in`, `d81=1.5 in`, `d82=150 deg`, `d83=1 in` | `1` fewer constraint/dim than `inner-tube` (missing explicit upper guide arc radius dimension). |
| `13` | `middle-rib` (`Sketch13`) | Sketch | On `middle`; `d234=0.03 in`, `d235=-d234`, `d236=0.06 in`, `d237=2.595 in`, `d238=0.06 in`, `d239=6.2877903864 in` | **Under-constrained (`6` dims, `4` geom constraints for `10` free curves)** and contains 10-decimal magic number `d239 = 6.2877903864 in`. |
| `14` | `Sweep6` | Sweep | `New Body`; profile from `bottom`, path `middle-tube` | Default feature name. |
| `15` | `Revolve3` | Revolve | `New Body`; profile `middle-rib`, `d240 = 360 deg` | Same `360°` revolve + split waste as `Revolve1`. |
| `16` | `bottom-2` (`Sketch5`) | Sketch | XY plane; `17` dims (`22.5 deg` ×4, `1.75 in` ×3, `2.625 in` ×3, `0.04 in` ×6, `2.665 in`) | Heavy literal repetition (`16` repeated numbers). |
| `17` | `Split2` | Split Body | Splits `Revolve1..3` (`entity#4, #6, #2`) using `bottom-2` | Only needed because `Revolve1..3` used `360°` instead of `45°`. |
| `18`–`20` | `RemoveBody-outter-rib (1)`, `-inner-rib (1)`, `-middle-rib (1)` | Remove Body | Discards the `315°` remainder bodies from `Split2` | Typo `outter` in `[18]`; eliminated if `Revolve1..3` use `45°` spans. |
| `21` | `side-rib` (`Sketch14`) | Sketch | `-22.5°` radial plane; **`264` entities (`72` free curves, `38` projected curves), `18` dims, `70` constraints** | **Monolithic under-constrained mega-sketch** driving 4 separate features (`Extrude1`, `Revolve4..6`), with 23 unprofiled curves. |
| `22` | `Extrude1` | Extrude | `New Body`; **One-Sided** `d245 = -0.075 in` (`-1.905 mm`) | **Geometric asymmetry bug:** Extruding one-sided off the `-22.5°` sector boundary plane shifts all 8 radial ribs by `0.9525 mm` (`0.0375 in`) off centerline, creating a pinwheel offset at `R = 0` and unequal tube clearances. Should be **Symmetric** (`0.075 in` total = `±0.0375 in`). |
| `23` | `outter-rib-hole` (`Sketch17`) | Sketch | YZ plane; `13` free curves, **`3` dims** (`d32=-0.15 in`, `d33=0.95 in`, `d51=-2.5 in`), `11` constraints | Typo `outter`; under-constrained Gothic arch cutout (`2` `null_locus` linear dimension anchors). |
| `24` | `Extrude6` | Extrude | `Cut`, `Through All` (+X) into `Revolve1` (`entity#2`) | Cuts outer canopy Gothic arch. |
| `25` | `Sketch18` | Sketch | YZ plane; `15` free curves, **`4` dims** (`d35=0.2 in`, `d37=-1 in`, `d38=-1.75 in`, `d97=0.8430705902 in`), `11` constraints | **Unnamed sketch**, under-constrained, contains 10-decimal floating constant `d97 = 0.8430705902 in`. |
| `26` | `Extrude7` | Extrude | `Cut`, `Through All` (+X) into **`entity#6` (`Revolve3`) AND `entity#1` (`Sweep4` / `outter-tube`)** | **Accidental target body selection!** Auto-Select included `Sweep4` (`outter-tube`) in `Objects to Cut`, shaving the outer wall of the 8 outer nozzle tubes down to **`1.257 mm`** near `Z = 60 mm` (nominal wall is `1.588 mm`). Remove `Sweep4` from `Extrude7`'s `Objects to Cut`! |
| `27`–`29` | `Revolve4`, `Revolve5`, `Revolve6` | Revolve | `3× New Body`, `-45 deg` (`d251..d253`) from `side-rib` | **Fragmented chain:** All 3 revolve adjacent profiles from `side-rib` by `-45°` around Z and immediately join in `Combine1`. Consolidate into a single `-45°` `Revolve`. |
| `30` | `Combine1` | Combine | `Join` 7 wedge/rib bodies into 1 sector body | Clean (merges shroud wedges, radial rib, and base wedge). |
| `31` | `Combine2` | Combine | `Cut` (`Keep Tools`) subtracting `Sweep4..6` (`entity#1, #5, #3`) from sector body | Trims ribs/base around the 3 solid `0.75 in` tubes before boring. |
| `32`–`34` | **`Hole4`, `Hole2`, `Hole3`** | Hole | **`suppressed = yes`** (`0.375 in` / `M11x1.5` straight tapped holes, `15` dead params `d274..d292`) | **Dead suppressed features:** Abandoned attempt to drill straight holes into curved tubes; superseded by `Pipe1..3`. **Delete all three.** |
| `35`–`37` | `Pipe1`, `Pipe2`, `Pipe3` | Pipe | `Cut`, circular `0.625 in` (`d257, d261, d265`) along `outter-tube`, `middle-tube`, `inner-tube` | Cleanly bores all 3 curved tubes (`1.5875 mm` nominal wall). Unlinked `0.625 in` ×3. |
| `38`–`39` | `Extrude2`, `Chamfer4` | Extrude / Chamfer | `Cut` `d297 = (-1/24)*1 in` (`-1.058 mm`) × `0.75 in` OD counterbores at `Z=0` + `0.0625 in` (`d108`) 45° chamfer | Leaves only **`0.635 mm` (`0.025 in`)** outer wall on `Body1` until `Extrude3` collar is joined! |
| `40` | **`Split10`** | Split Body | Splits seed wedge across horizontal plane `Z = 5.08 mm` (`kept = all`) | **100% Redundant!** Splits 1 body into 2 right before `C-Pattern1`, inflating `Combine3` from 28 bodies to **44 bodies** and leaving permanent split-face seams at `Z = 5.08 mm` before joining everything right back together in `[42] Combine3`! **Delete `Split10`.** |
| `41` | `C-Pattern1` | Circular Pattern | `d249 = 8` × `d250 = 360 deg` | Patterns seed features/bodies into 44 bodies. *(Tip: combining the 3 tubes with the sector wedge before `C-Pattern1` reduces `Combine3` from 44 bodies to just **8 bodies**!)* |
| `42` | `Combine3` | Combine | `Join` all `44` patterned bodies into `Body1` (`entity#29`) | Clean once `Split10` is removed. |
| `43` | **`Extrude3`** | Extrude | **`Symmetric` (`±0.75 in` per side) + `New Body`** from `bottom` (`6.0..6.5 in` ring) | **Root cause of 3 major defects:** (1) `New Body` left collar `entity#58` unjoined from `Body1`; (2) `Symmetric` extruded `-0.75 in` below `Z = 0`, necessitating `Split9` and leaving scrap body `entity#59`; (3) left `Body1`'s `0.635 mm` inlet ligament unreinforced. Fix: **`One Side` (`+0.75 in`) + `Join`**. |
| `44` | **`Thread7`** | Thread | Modeled **ANSI Metric `M165x3` Class `6g`, LEFT-HAND**, blind length `d14 = 1.2 in` (`30.48 mm`) | **3 critical thread issues:** (1) **Left-hand thread (`hand = left`)** — verify if intentional; (2) **Metric `M165x3` on an inch `6.500 in` (`165.10 mm`) blank** (Fusion's ANSI Unified table stops at `6.0 in`, so Fusion defaulted to Metric `M165x3`); (3) `1.2 in` thread length overran `Z = 0` into `-Z`. |
| `45`–`46` | `alignment-pin` (`Sketch15`), `Extrude4` | Sketch / Extrude | `d370 = 5.075 mm` dia @ `(R = 58.016 mm, θ = 2.53°)` on `Z = 0`; `Symmetric` cut `d371 = 20.5 mm` | **Mixed metric units (`mm`) in an inch file**, positioned via construction chord midpoints (`1` dim, `12` geom constraints), and `Symmetric` `20.5 mm` wastes half the cut in `-Z` air (`+10.25 mm` actual blind hole depth). Switch `Extrude4` to **`One Side` (`+10.25 mm`)**. |
| `47` | `Chamfer1` | Chamfer | Two-distance `d15 = 0.24 in` × `d16 = 0.20 in` on collar top outer edge (`Z = 19.05 mm`) | Takes `0.20 in` radially out of a `0.25 in` collar wall, leaving a narrow `0.050 in` (`1.27 mm`) flat top rim. |
| `48`–`49` | `Sketch19`, `Revolve7` | Sketch / Revolve | `360 deg` `Cut` into `entity#58` (`d52 = 0.05 in` high × `d53 = 0.075 in` deep at `Z = 11.43 mm`) | **Unnamed sketch (`Sketch19`)** + **90° unprintable horizontal overhang shelf (`506.7 mm²`)** at `Z = 11.43 mm` (`0.45 in`). Adding a `45°` lower bevel to `Sketch19` makes the relief groove 100% self-supporting for 3D printing. |
| `50` | **`Split9`** | Split Body | Splits `entity#58` at `Z = 0` using **`187` individual faces of `Body1`** (`kept = all`) | **Broken/brittle feature:** Emits decode warning `f3d/feature.split-tool-face-unresolved` (`1` unresolved face pick), leaves `-Z` scrap body `entity#59` in the model, and slices across fitted helical BSpline thread surfaces producing **4 non-invertible faces** (`entity#370, #7370` on `entity#58`; `entity#2471, #924` on `entity#59`) that fail tessellation! **Delete `Split9`.** |

---

## 4. Sketch & Parameter Audit

### 4.1 Sketch Constraint Completeness (`13` Sketches)
| Sketch (Timeline Name) | Feature ID | Free Curves | Free Points | Projected Entities | Dimensions | Geom Constraints | Audit Assessment |
| :--- | :--- | :-: | :-: | :-: | :-: | :-: | :--- |
| `bottom` | `Sketch1` | `9` | `13` | `0` | `9` | `11` | Well-constrained master layout (`d7`/`d9` duplicate `2.6 in`). |
| `outter-tube` | `Sketch2` | `6` | `9` | `3` | `8` | `5` | Well-constrained sweep path; typo in name. |
| `outter-ring` | `Sketch8` | `10` | `18` | `5` | `9` | `8` | Clean projected-offset shroud profile; typo in name. |
| `inner-tube` | `Sketch3` | `7` | `10` | `2` | `8` | `6` | Clean sweep path. |
| `inner-rib` | `Sketch12` | `17` | `26` | `5` | `33` | `12` | Over-manualized: redraws `inner-tube` twice instead of projecting `inner-tube` + `Offset`. |
| `middle-tube` | `Sketch4` | `7` | `10` | `2` | `6` | `7` | Missing upper arc radius dimension (unlike `inner-tube`'s `d181 = 7.25 in`). |
| `middle-rib` | `Sketch13` | `10` | `23` | `5` | `6` | `4` | **Under-constrained** (`4` geom constraints); floating 10-decimal `d239 = 6.2877903864 in`. |
| `bottom-2` | `Sketch5` | `8` | `40` | `7` | `17` | `32` | `16` repeated literal dimensions; unneeded if `Revolve1..3` use `45°`. |
| `side-rib` | `Sketch14` | **`72`** | **`154`** | **`38`** | **`18`** | **`70`** | **Severely under-constrained mega-sketch** (`264` entities driving 4 features). Split into (a) base wedge revolve sketch and (b) radial fin profile sketch. |
| `outter-rib-hole` | `Sketch17` | `13` | `28` | `6` | `3` | `11` | **Under-constrained** (`3` dims for `13` free curves); typo in name. |
| `Sketch18` | `Sketch18` | `15` | `31` | `8` | `4` | `11` | **Unnamed & under-constrained**; floating 10-decimal `d97 = 0.8430705902 in`. |
| `alignment-pin` | `Sketch15` | `7` | `11` | `3` | `1` | `12` | Mixed metric (`d370 = 5.075 mm`); located implicitly by chord midpoints rather than polar `(R, θ)`. |
| `Sketch19` | `Sketch19` | `3` | `6` | `1` | `2` | `4` | **Unnamed**; rectangular groove creates `90°` downward overhang ledge. |

### 4.2 Recommended User Parameters (`0` Currently Defined → `22` Automated by Script)
`might-oak-nozzle.f3d` currently defines **`0` User Parameters** (`207` auto-numbered `d1`..`d372`, with `1.5 in` repeated 15×, `1 in` repeated 14×, `0.03 in` repeated 10×, `0.04 in` repeated 6×, `2 in` repeated 6×). `CleanupMightOakNozzle.py` creates `22` named User Parameters (`base_od`, `collar_od`, `collar_height`, `tube_od`, `tube_bore_id`, `inlet_cbore_depth`, `inlet_cbore_chamfer`, `inner_pitch_r`, `outer_pitch_r`, `outer_split_r`, `split_clearance`, `sector_count`, `sector_angle`, `sector_half_angle`, `shroud_half_thick`, `shroud_thick`, `radial_rib_thick`, `inner_tube_arc_r`, `relief_groove_width`, `relief_groove_depth`, `alignment_pin_dia`, `alignment_pin_depth`) and rebinds `71` model parameters automatically.

---

## 5. Nozzle Geometry, Flow-Path, Printability & Machinability Audit

### 5.1 Solid B-Rep Validity & Micro-Slivers
- **Closed Manifold Check:** All 3 active B-Rep solids pass OpenCASCADE `BRepCheck_Analyzer` and `cadmpeg check` (`0` open shells, `0` non-manifold edges, `0` self-intersections within individual bodies).
- **Zero-Clearance Coincident Overlap (`R = 76.200 mm`):** `Body1` (`entity#29`) and the hidden threaded collar (`entity#58`) share an exact `R = 76.200 mm` (`D = 6.000 in`), `Z = 0 .. 19.05 mm` cylindrical interface without being boolean-joined (`Extrude3` used `New Body`). Slicers and CAM/FEA meshing tools treat unjoined zero-clearance shells as overlapping/double walls unless merged.
- **64 Micro-Sliver Faces & 56 Knife Edges at Crown Tip (`Z = 174.50 .. 174.54 mm`):**
  - `Body1` contains **`64` faces `< 0.1 mm²`** (smallest: `8` conical faces of `0.00024 mm²` and `8` planar faces of `0.00138 mm²` at `R = 26.21 mm, Z = 174.50 mm`) and **`56` micro-edges `< 0.05 mm`** (smallest: `8` edges of **`0.00426 mm` / `4.26 µm`** at `Z = 174.54 mm`), causing `35` tessellation-exhausted faces in `cadmpeg measure --mesh`.
  - **Root cause:** Both `inner-rib` (`Revolve2`, `Z_max = 174.537 mm`) and `side-rib` (`Extrude1`, `Z_max = 174.537 mm`) terminate almost tangentially against the `5.1°`-tilted exit rim of the 8 `inner-tube` nozzles (`Z = 174.53 mm`). Lowering the upper termination of `inner-rib` and `side-rib` by **`1.5–2.0 mm`** (`0.06–0.08 in`) below the inner nozzle exit plane eliminates all 64 sliver faces.
- **4 Non-Invertible Split-Helix Faces on `entity#58` & `entity#59`:** Caused by `Split9` slicing across fitted BSpline helical flanks of `Thread7` at `Z = 0` (`f3d:brep:entity#370, #7370, #2471, #924`). Eliminated completely when `Split9` is deleted and `Extrude3` uses `One Side (+0.75 in)`.

### 5.2 Flow-Path Continuity & Concentricity Across All 24 Jets
2D Z-plane cross-sectioning across `Z = 0.5 .. 170 mm` confirms **all 24 water-jet bores (`ID = 0.625 in = 15.875 mm`, cross-sectional area `197.9 mm²`) are 100% continuous, unobstructed, and leak-free** from the `Z = 0` inlet plenum to their exits:

| Jet Ring | Count | Inlet Pitch Radius (`Z = 0`) | Inlet Azimuths (`k = 0..7`) | Exit Elevation (`Z`) | Exit Radius (`R`) | Exit Jet Tilt | Nominal Wall | Minimum Measured Wall |
| :--- | :-: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Inner Ring** | `8` | `1.750 in` (`44.45 mm`) | `2.25° + k·45°` | `173.1 .. 174.5 mm` | `26.98 mm` | **`5.1°`** | `1.588 mm` | `1.19 mm` (`Z ≈ 90 mm`, pocket interface) |
| **Middle Ring** | `8` | `2.600 in` (`66.04 mm`) | `36.50° + k·45°` (`-8.50°`) | `155.8 .. 159.9 mm` | `59.47 mm` | **`15.0°`** | `1.588 mm` | **`0.635 mm`** at `Z = 0` counterbore (`5.09 mm` once collar joined); `0.996 mm` at `Z = 45 mm` pocket |
| **Outer Ring** | `8` | `2.600 in` (`66.04 mm`) | `13.75° + k·45°` | `124.4 .. 134.6 mm` | `115.02 mm` | **`40.0°`** | `1.588 mm` | **`0.635 mm`** at `Z = 0` counterbore (`5.09 mm` once collar joined); **`1.257 mm`** at `Z = 60 mm` (`Extrude7` nick!) |

- **Azimuthal Asymmetry Note:** Within each `45°` sector (`22.5°` to `67.5°`, bisector `45.0°`):
  1. The **inner jet** sits at `47.25°` (**`+2.25°` off the `45°` sector centerline**).
  2. The **16 middle & outer inlets** on the shared `R = 2.600 in` pitch circle alternate between **`22.25°`** (`58.75° - 36.50°`) and **`22.75°`** (`81.50° - 58.75°`) instead of uniform `22.50°` (`360° / 16`), placing the outer tube `8.75°` from one radial rib while the middle tube is `14.00°` from the opposite radial rib. If uniform rotational symmetry was intended, set `d5 = 0 deg` (on the `45°` bisector), `d8 = 11.25 deg`, and `d10 = 11.25 deg`.

### 5.3 Wall Thickness, Overhangs, Printability & Thread/Sealing Surfaces
1. **Critical `0.635 mm` (`0.025 in`) Base Outer Wall (`Z = 0 .. 1.058 mm`):** The 16 outer/middle `0.750 in` (`R = 9.525 mm`) inlet counterbores (`Extrude2`) at `R = 66.040 mm` reach `R = 75.565 mm`, leaving just **`0.635 mm`** (`0.381 mm` tessellated chord) to `Body1`'s `R = 76.200 mm` outer wall. Joining `Extrude3` (`R_minor = 80.659 mm`) onto `Body1` immediately thickens this wall to **`5.094 mm`** (`0.201 in`).
2. **Canopy Shrouds (`0.060 in` / `1.524 mm`) & `Z = 45 mm` Bore-to-Pocket Wall (`0.996 mm`):** Printable on LPBF/DMLS, SLS/MJF, SLA, and 0.4 mm-nozzle FDM (3–4 perimeters), though `shroud_half_thick = 0.04 in` (`2.03 mm` total shroud) is recommended if printing in brittle resin or casting/machining in metal.
3. **3D-Printing Overhangs (`Z`-up Build Orientation on Flat `Z = 0` Base):**
   - **`Body1` (`entity#29`) is exceptionally self-supporting:** Only **`0.12%` (`743.8 mm²` of `603,509 mm²`)** exceeds `45°` from vertical (`20.1 mm²` blind `alignment-pin` ceiling at `Z = 10.25 mm` — add a `118°` drill-point cone or teardrop top — and `51.6 mm²` tiny internal pocket apex bridges at `Z = 20.25 mm`). All Gothic arches and `5.1°–40.0°` swept tubes print **support-free**.
   - **Collar Thread-Relief Groove (`Revolve7` / `Sketch19`):** Creates a **`506.7 mm²` flat `90°` downward-facing horizontal overhang ledge** around the entire perimeter at `Z = 11.43 mm` (`0.45 in`). Adding a `45°` lower chamfer edge to `Sketch19` makes the collar 100% support-free.
4. **Mating Threads & Sealing Surface:**
   - **Thread mismatch:** `Thread7` models a **Left-Hand Metric `M165x3` (`6g`)** thread on a `6.500 in` (`165.10 mm`) blank because Fusion's standard ANSI Unified table stops at `6.0 in`. Confirm the mating riser/header specification: if mating US fountain plumbing, replace with **`6" NPT` / `6" NPSM`** (`OD = 6.625 in`) or custom **`6-1/2"-8 UN` Right-Hand**; if mating a custom CNC/printed female flange nut, switch `Thread7` to **Right-Hand** unless reverse-rotation water-torque locking requires Left-Hand.
   - **Sealing surface:** The `Z = 0` bottom annulus between the `R = 80.66 mm` thread root and `R = 75.57 mm` inlet counterbores is only `5.09 mm` wide (interrupted if unjoined at `R = 76.20 mm`), and there is no O-ring gland. With `Extrude3` joined and `Sketch19` acting as an O-ring / gasket undercut above the threads (or adding a face O-ring groove on `Z = 0` if inlets are moved inward by `0.10 in`), sealing reliability improves dramatically.

---

## 6. Ordered Timeline Cleanup & Fix Checklist

### Part A — Automated Parametric Fixes (Run `CleanupMightOakNozzle.py` in Fusion)
1. Open `might-oak-nozzle.f3d` in Autodesk Fusion and save a milestone version or copy.
2. Open **Utilities → Scripts and Add-Ins** (`Shift+S`), click **`+`** next to *My Scripts*, select `fusion_scripts/CleanupMightOakNozzle`, and click **Run**:
   - [x] Creates **`22` named User Parameters** (`base_od`, `collar_od`, `collar_height`, `tube_od`, `tube_bore_id`, `inner_pitch_r`, `outer_pitch_r`, `sector_count`, `sector_angle`, `shroud_half_thick`, `radial_rib_thick`, etc.) and rebinds **`71` `d*` model parameters**, including linking `inner-rib` (`Sketch12`) trajectory dimensions (`d187..d230`) directly to `inner-tube` (`Sketch3`, `d64..d70`, `d181`).
   - [x] Deletes the **3 suppressed dead `Hole` features** (`[32] Hole4`, `[33] Hole2`, `[34] Hole3`).
   - [x] Deletes **`[50] Split9`** (removing the stray `-Z` scrap sleeve `entity#59`, the unresolved 187-face split tool warning, and the 4 broken split-helix faces).
   - [x] Deletes redundant **`[40] Split10`** (`Z = 5.08 mm` horizontal split) and refreshes `[42] Combine3` tool bodies.
   - [x] Prompts to center **`[22] Extrude1` (`Extrude-side-rib`)** to **`Symmetric` (`radial_rib_thick` = `±0.0375 in`)** on the `-22.5°` sector plane.
   - [x] Converts **`[43] Extrude3` (`Extrude-threaded-collar`)** from `Symmetric` + `New Body` to **`One Side (+collar_height)` + `Join`**, unifying the nozzle into **1 closed solid body (`mighty-oak-nozzle`)** and increasing the `Z = 0` outer inlet wall from `0.635 mm` to `5.09 mm`.
   - [x] Adjusts **`[44] Thread7` (`Thread-collar-M165x3`)** length (`d14`) to `collar_height - 0.05 in` so it stays above `Z = 0`, and prompts to flip **Left-Hand → Right-Hand**.
   - [x] Converts **`[46] Extrude4` (`Cut-alignment-pin`)** from `Symmetric (20.5 mm)` to **`One Side (+alignment_pin_depth = 10.25 mm)`**.
   - [x] Renames all `outter*` typos, `Sketch18` (`middle-rib-hole`), `Sketch19` (`thread-relief-groove`), `Body1` (`mighty-oak-nozzle`), and `22` modeling features, then runs **Compute All** and verifies `FeatureHealthStates`.

### Part B — Manual Timeline & Sketch Refinements in Fusion (5 Minutes)
After running `CleanupMightOakNozzle.py`, perform these five targeted geometric edits in the Fusion UI (which require interactive sketch/profile re-picking):

1. **Remove `Sweep-outer-tube` (`Sweep4`) from `[26] Cut-middle-arch` (`Extrude7`) Targets:**
   - Right-click **`Cut-middle-arch` (`Extrude7`)** → **Edit Feature** → expand **Objects to Cut** → **uncheck `Sweep-outer-tube` (`Body1` / `entity#1`)** so the arch cutout only cuts `Revolve-middle-shroud` (`Revolve3`) and stops shaving `0.33 mm` off the outer nozzle tube wall at `Z = 60 mm`.
2. **Eliminate the 64 Crown Micro-Sliver Faces (`Z = 174.53 mm`):**
   - Edit **`inner-rib` (`Sketch12`)** and **`side-rib` (`Sketch14`)**: lower the top termination edge at `R ≈ 26.2 mm` by **`0.06 in` (`1.5 mm`)** below the angled top exit face of `Sweep-inner-tube` (`Z = 174.53 mm → ~173.0 mm`) so `Combine2` cuts a clean intersection instead of `4.26 µm` tangent sliver triangles.
3. **Make the Thread-Relief Groove (`thread-relief-groove` / `Sketch19`) Self-Supporting for 3D Printing:**
   - Edit **`thread-relief-groove` (`Sketch19`)**: replace the flat horizontal lower step at `Z = 0.45 in` (`11.43 mm`) with a **`45°` downward bevel line** (`0.075 in × 0.075 in`) into the `0.05 in` relief flat. This eliminates the `506.7 mm²` `90°` unsupported overhang ledge.
4. **Optional Timeline Simplification (Eliminate `Split2`, `3× RemoveBody`, and `2` of `Revolve4..6`):**
   - Edit **`Revolve-outer-shroud` (`Revolve1`)**, **`Revolve-inner-shroud` (`Revolve2`)**, and **`Revolve-middle-shroud` (`Revolve3`)** from `360 deg` to **`Symmetric` (`sector_half_angle` = `22.5 deg` per side, or `Two Sides` matching your `22.5°..67.5°` sector)**, then delete `bottom-2`, `Split2`, and `RemoveBody-outer/inner/middle-rib (1)`.
   - Edit **`Revolve4`**: hold `Ctrl`/`Cmd` to select all **3 adjacent base-wedge profile regions** in `side-rib` (`Sketch14`) in one feature, then delete `Revolve5` and `Revolve6`.
   - Move **`Combine1` + tube boolean join** *before* **`Pattern-8x-sectors` (`C-Pattern1`)** so `C-Pattern1` patterns **1 unified `45°` sector body × 8 = 8 bodies** instead of `28–44` separate tube/wedge bodies.
5. **Fully Constrain Remaining Under-Constrained Sketches (`outer-rib-hole`, `middle-rib-hole`, `middle-rib`, `alignment-pin`):**
   - Replace floating 10-decimal dimensions `d97 = 0.8430705902 in` (in `middle-rib-hole` / `Sketch18`) and `d239 = 6.2877903864 in` (in `middle-rib` / `Sketch13`) with clean tangent/coincident constraints or rounded parametric expressions.
   - In **`alignment-pin` (`Sketch15`)**, add explicit polar dimensions from the origin (`R = 2.284 in` / `58.0 mm` and angle `2.53 deg` or `sector_half_angle`) and add a `118°` drill-tip cone (or `Hole` feature) if 3D printing without a flat blind ceiling.
