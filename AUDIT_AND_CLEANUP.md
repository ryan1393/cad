# Autodesk Fusion 3D-Printing Audit & Cleanup Guide — `might-oak-nozzle.f3d`

## 1. Executive Summary & 3D-Printing Verdict

`might-oak-nozzle.f3d` is an inch-unit parametric Autodesk Fusion design (`f3d:manifest-3-2-0-0`, Autodesk ShapeManager `ASM 232.8.1.65535`) modeling a **3D-printed 24-jet "Mighty Oak" fountain nozzle** (3 concentric rings × 8 jets at `5.1°`, `15.0°`, and `40.0°` exit tilt angles) above a `6.000 in` (`152.40 mm`) cylindrical base and an optional `6.500 in` (`165.10 mm`) `M165x3` externally threaded mounting collar.

### Why It Already Printed Well (Double-Check Confirmation)
- **99.88% Self-Supporting Nozzle Crown (`Body1`):** Across `603,509 mm²` of surface area on `Body1`, only **`0.12%` (`743.8 mm²`)** exceeds `45°` from vertical, and only **`20.1 mm²`** is horizontal (`88°–90°`) — solely the `5.075 mm` circular ceiling of the `alignment-pin` blind hole (`Z = 10.25 mm`), which bridges cleanly in `< 5 mm` with **zero supports required**.
- **Support-Free `M165x3` Collar & Beveled Thread Termination:** Watertight B-Rep tessellation confirms **`0.00%` (`0.0 mm²`)** of the `M165x3` collar exceeds `62°` from vertical: all downward ISO thread flanks sit at `60°` (`1.72 mm` radial depth, easily printed at `0.16–0.20 mm` layer height), and `Sketch19` (`Revolve7`) is already drawn as a **right-triangle thread-termination bevel** (`0.075 in` deep × `0.050 in` tall = `56.3°` overhang, tunable to `51.3°` via `d52 = 0.06 in`).
- **Zero Trapped Resin / Powder / Support Cavities:** All central and inter-shroud lightening pockets vent continuously from `Z = 0` up through the open central crown, and **all 24 water-jet bores (`0.625 in` / `15.875 mm` ID)** are 100% continuous and unobstructed from inlet to exit.
- **Large Flat `Z = 0` Build-Plate Footprint:** `86.3 cm²` on `Body1` alone (`112.6 cm²` with the collar) provides strong bed adhesion without a brim or raft, and the `alignment-pin` (`5.075 mm × 10.25 mm`) is properly sized for a metric **`M5 × 20 mm` dowel pin** (`+0.075 mm` XY shrinkage clearance, `+0.25 mm` Z clearance).

### Key 3D-Printing Adjustments & Fixes Needed
1. **Restore Full 4-Perimeter Outer Tube Wall (`[26] Extrude7` Gouge):** `Extrude7` (`Sketch18` arch cut) accidentally includes `Sweep4` (`outter-tube`) in *Objects to Cut*, shaving the 8 outer nozzle walls from **`1.588 mm` (`4 × 0.40 mm` walls)** down to **`1.257 mm` (`~3` walls)** at `Z = 60 mm`, risking inter-layer weeping under water pressure. *(Automated in `CleanupMightOakNozzle.py`.)*
2. **Eliminate the Stray `-Z` Below-Bed Scrap Body (`entity#59`) & `R = 3.0 in` Slicer Seam (`Extrude3` / `Split9`):**
   - `Split9` leaves a hidden `7`-face sleeve (`Z = -19.05 .. 0 mm`) **below the `Z = 0` build plate** that exports into `.step`/mesh files if "Only Visible Bodies" is unchecked.
   - If you print the `M165x3` collar *with* the nozzle, leaving `Extrude3` as `New Body` instead of `Join` creates a **zero-clearance coincident seam at `R = 76.200 mm`** (causing slicers to print separate inner/outer wall loops instead of continuous infill, leaving a **`0.635 mm` / 1.5-line thin wall** around the 16 outer/middle `Z = 0` inlet counterbores instead of a solid **`5.09 mm`** collar wall). *(Automated in `CleanupMightOakNozzle.py`, with a Yes/No prompt in case you print the smooth `6.000 in` base without the hidden collar.)*
3. **First-Layer Thread Feather-Edge / Elephant's-Foot Protection (`Z = 0`):** Because `Thread7` starts flush with `Z = 0`, the first helical thread turn begins as a `0.01 mm`-thick feather wedge on the build plate (`202` triangles in `Z = 0 .. 0.4 mm`), which curls or binds from first-layer elephant's foot unless given a **`1.8–2.0 mm × 45°` (`0.075 in`) bottom outer chamfer** (or `0.25 mm` elephant's-foot compensation in the slicer).
4. **Crown Tip Micro-Slivers (`Z = 174.53 mm`) & Center Hub Pinwheel Offset (`Extrude1`):** `Extrude1` (`-0.075 in` one-sided) offsets the 8 radial spokes at `R = 0`, and `inner-rib`/`side-rib` graze the `Z = 174.53 mm` inner nozzle exit rim (`64` micro-faces `< 0.1 mm²` down to `4.26 µm`, which can cause tiny top-layer slicer blobs/dots right on the inner nozzle lips).

### Branch Deliverables
| File | Purpose | Verification Status |
| :--- | :--- | :--- |
| `might-oak-nozzle.f3d` | Original parametric Fusion archive (kept bit-for-bit intact so zero parametric history is risked). | Decoded & audited (`51` timeline items, `13` sketches, `207` native parameters). |
| `might-oak-nozzle-cleaned.f3d` | Cleaned 2-body B-Rep `.f3d` archive with the below-bed `-Z` scrap sleeve (`f3d:brep:entity#59`) removed. | `cadmpeg check: OK (0 errors, 0 warnings)`. |
| `might-oak-nozzle-cleaned.step` | Clean AP242-E3 STEP export (`step:ap242-e3`) with only the 2 above-bed solids (`Z = 0 .. 175.36 mm`). | `cadmpeg check: OK (0 errors, 0 warnings)`. |
| `fusion_scripts/CleanupMightOakNozzle/` | One-click Autodesk Fusion Python script (`adsk.core` / `adsk.fusion`) + `.manifest` (**3D-Print Edition**) runnable via **Utilities → Scripts and Add-Ins**. | Creates `26` User Parameters (including XY/Z print clearances), rebinds `71` `d*` parameters, removes `Sweep4` from `Extrude7`, deletes `Hole4`/`Hole2`/`Hole3`/`Split9`/`Split10`, fixes `Extrude3`/`Thread7`/`Extrude4`, assigns polymer material (`PETG`/`ABS`/`PLA`), and runs `computeAll()`. |

---

## 2. Component, Body & Mass Properties Audit (3D-Printed Polymer vs Default Steel)

- **Stored Physical Material Issue:** The file currently assigns Fusion's default `"Steel, mill finish"` (`7.85 g/cm³`), reporting an erroneous `5.80 kg` (`12.8 lb`) mass.
- **Actual 3D-Printed Volume & Filament Mass (`PETG` @ `1.27 g/cm³` / `ASA` @ `1.07 g/cm³`):**

| Body | Native / CADIR ID | Visible in `.f3d` | Z Bounds (`mm`) | Solid Volume | 100% Solid PETG | Est. Print Mass (4 Walls + 25% Gyroid) | Status / Slicer Impact |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **`Body1` (Main Nozzle)** | `0_3022` / `entity#29` | **Yes** (Shown in preview) | `0.000 .. 175.359` | `693.7 cm³` (`42.34 in³`) | `881 g` | `~540–630 g` | Prints cleanly; `0.635 mm` thin wall at `Z=0` counterbores unless joined to collar. |
| **Threaded Collar (`M165x3`)** | `0_4326` / `entity#58` | **No** (Hidden) | `0.000 .. +19.050` | `44.9 cm³` (`2.74 in³`) | `57 g` | `~42–48 g` | Coincident `R = 76.200 mm` cylinder with `Body1`; boolean `Join` if printing with threads! |
| **Below-Bed Scrap Sleeve** | `0_111602` / `entity#59` | **No** (Hidden) | **`-19.050 .. 0.000`** | `49.8 cm³` (`3.04 in³`) | *(Scrap)* | *(Scrap)* | **Dead body below `Z = 0`!** Shifts print `Z_min` to `-19.05 mm` if exported accidentally. |

---

## 3. Complete 51-Feature Timeline & Design History Audit

| Ord | Feature Name | Type | Inputs / Key Parameters | 3D-Printing & Timeline Finding |
| :-: | :--- | :--- | :--- | :--- |
| `0` | `bottom` (`Sketch1`) | Sketch | XY (`Z = 0`); `d1=6 in`, `d316=6.5 in`, `d2=0.75 in`, `d3=1.75 in`, `d5=2.25 deg`, `d7=d9=2.6 in`, `d8=13.75 deg`, `d10=8.5 deg` | Master inlet layout. `d7` and `d9` duplicate `2.6 in`; slight azimuthal offset within `45°` sector (Section 5.2). |
| `1`–`3` | `outter`, `outter-tube`, `outter-ring` | Plane / Sketches | `d12=90 deg`; `d169=0.03 in`, `d173=d169*2` (`0.06 in` = `1.524 mm` shroud) | Typo `outter*`. `1.524 mm` shroud = `3.8` lines @ `0.40 mm` (use **Arachne** slicer engine to avoid gap-fill vibration). |
| `4`–`5` | `Sweep4`, `Revolve1` | Sweep / Revolve | `0.75 in` OD outer tube; `360 deg` outer shroud | `Revolve1` revolves `360°` then splits/deletes `315°` in `[17]–[18]` instead of revolving `45°`. |
| `6`–`10` | `inner`, `inner-tube`, `inner-rib`, `Sweep5`, `Revolve2` | Plane / Sketches / Sweep / Revolve | `33` dims in `inner-rib` (`d185..d232`), `d181=7.25 in` | `inner-rib` manually re-dimensions `inner-tube` twice (`CleanupMightOakNozzle.py` links them). Top rim (`Z = 174.537 mm`) grazes `inner-tube` exit (`Z = 174.53 mm`), creating `64` micro-slivers. |
| `11`–`15` | `middle`, `middle-tube`, `middle-rib`, `Sweep6`, `Revolve3` | Plane / Sketches / Sweep / Revolve | `d234=0.03 in`, floating `d239=6.2877903864 in` | `middle-rib` is under-constrained (`6` dims, `4` geom constraints for `10` free curves). |
| `16`–`20` | `bottom-2`, `Split2`, `3× RemoveBody` | Sketch / Split / Remove | `16` repeated literals (`22.5 deg` ×4, `1.75 in` ×3, `2.625 in` ×3, `0.04 in` ×6) | Rebound to User Parameters by script; removable if `Revolve1..3` use `45°`. |
| `21`–`22` | `side-rib` (`Sketch14`), `Extrude1` | Sketch / Extrude | `264`-entity mega-sketch; **One-Sided** `d245 = -0.075 in` (`1.905 mm`) | One-sided extrude creates visible pinwheel offset at top center hub (`R = 0`) and uneven tube clearances. Script prompts to switch to **`Symmetric` (`±0.0375 in`)**. |
| `23`–`24` | `outter-rib-hole`, `Extrude6` | Sketch / Extrude | `3` dims; `Through All` Gothic arch cut into `Revolve1` | Pointed Gothic arch apex peaks at `70.7°` over `< 2 mm` span — prints cleanly without supports! |
| `25`–`26` | `Sketch18`, **`Extrude7`** | Sketch / Extrude | Unnamed sketch (`d97=0.8430705902 in`); `Through All` cut into **`Revolve3` AND `Sweep4`** | **3D-Print Wall Defect:** `Extrude7` cuts into `Sweep4` (`outter-tube`), thinning the outer nozzle wall from `1.588 mm` (4 walls) to `1.257 mm` (3 walls) near `Z = 60 mm`. **Script automatically removes `Sweep4` from `Extrude7.participantBodies`!** |
| `27`–`31` | `Revolve4..6`, `Combine1`, `Combine2` | Revolve / Combine | `3× -45 deg` base wedge revolves + boolean joins/cuts | `Revolve4..6` can be consolidated; vaulted internal arch (`Z = 18.6..20.3 mm`) prints support-free (`1.1 mm` apex bridge). |
| `32`–`34` | **`Hole4`, `Hole2`, `Hole3`** | Hole | **`suppressed = yes`** (`15` dead params `d274..d292`) | Abandoned straight tapped holes; **deleted by script**. |
| `35`–`37` | `Pipe1`, `Pipe2`, `Pipe3` | Pipe | `Cut` `0.625 in` (`15.875 mm`) bores along all 3 tubes | Leaves uniform **`1.5875 mm` (`0.0625 in` = `4 × 0.40 mm` perimeters)** watertight tube walls. |
| `38`–`39` | `Extrude2`, `Chamfer4` | Extrude / Chamfer | `0.750 in` OD × `1.058 mm` deep inlet counterbores at `Z = 0` + `45°` `0.0625 in` chamfer | `45°` `Chamfer4` transitions smoothly from `0.750 in` to `0.625 in` with zero overhang; outer wall at `Z = 0` is `0.635 mm` until `Extrude3` is joined. |
| `40`–`42` | **`Split10`**, `C-Pattern1`, `Combine3` | Split / Pattern / Combine | `Split10` slices horizontally at `Z = 5.08 mm` before `8×` pattern + `44`-body join | `Split10` is 100% redundant (inflates `Combine3` by `+16` bodies). **Deleted by script.** |
| `43` | **`Extrude3`** | Extrude | `Symmetric (±0.75 in)` + `New Body` (`6.0..6.5 in` collar) | Extruded `-0.75 in` below build plate and left unjoined. Script converts to **`One Side (+0.75 in)`** and prompts to **`Join`** into `Body1`. |
| `44` | **`Thread7`** | Thread | Modeled **ANSI Metric `M165x3` (`6g`), Left-Hand**, `d14 = 1.2 in` | Coarse `3 mm` pitch + `60°` flank is well-suited to 3D printing (`6g` already provides `~0.17 mm` radial backoff). **Keep Left-Handed if mating an existing printed base!** Script sets `d14 = 0.45 in` (`11.43 mm` above `Z = 0`). |
| `45`–`46` | `alignment-pin`, `Extrude4` | Sketch / Extrude | `d370 = 5.075 mm` dia, `Symmetric` `d371 = 20.5 mm` (`10.25 mm` blind depth) | Sized for an **`M5 × 20 mm` dowel pin** with `+0.075 mm` XY and `+0.25 mm` Z print clearances. Script exposes explicit clearance parameters and switches `Extrude4` to **`One Side (+10.25 mm)`**. |
| `47` | `Chamfer1` | Chamfer | `0.24 in × 0.20 in` top outer collar bevel (`Z = 12.95..19.05 mm`) | Leaves `1.27 mm` (`3`-wall) top flat rim; prints cleanly. |
| `48`–`49` | `Sketch19`, `Revolve7` | Sketch / Revolve | Right-triangle thread-relief bevel at `Z = 11.43 mm` (`d52=0.05 in` rise × `d53=0.075 in` depth) | Already a print-friendly triangular bevel (`56.3°` overhang, `0.0 mm²` horizontal). Script sets `d52 = 0.06 in` (`1.524 mm`), softening the overhang to **`51.3°`** right up to `Chamfer1` (`Z = 12.954 mm`). |
| `50` | **`Split9`** | Split Body | `187`-face split at `Z = 0` (`kept = all`) | Created below-bed scrap sleeve `entity#59` and `4` broken split-helix faces. **Deleted by script.** |

---

## 4. Sketch & Parameter Audit (`0` → `26` User Parameters)

### Sketch Health Summary
- **Well-constrained (`5`):** `bottom` (`9` dims / `11` constraints), `outter-tube` (`8`/`5`), `outter-ring` (`9`/`8`), `inner-tube` (`8`/`6`), `Sketch19` (`2`/`4` triangular bevel).
- **Over-duplicated (`2`):** `inner-rib` (`33` dims manually duplicating `inner-tube`), `bottom-2` (`17` dims repeating `22.5 deg`, `1.75 in`, `2.625 in`, `0.04 in`).
- **Under-constrained (`6`):** `side-rib` (`264` entities / `72` free curves / only `18` dims), `outter-rib-hole` (`13` free curves / `3` dims), `Sketch18` (`15` free curves / `4` dims, floating `d97 = 0.8430705902 in`), `middle-rib` (`10` free curves / `6` dims / `4` constraints, floating `d239 = 6.2877903864 in`), `middle-tube` (missing upper guide-arc radius dim), `alignment-pin` (located implicitly via construction chord midpoints).

`CleanupMightOakNozzle.py` defines **`26` named User Parameters** (including `pin_nominal_dia`, `pin_xy_print_clearance`, `alignment_pin_dia`, `pin_half_length`, `pin_z_clearance`, `alignment_pin_depth`, `tube_od`, `tube_bore_id`, `shroud_half_thick`, `radial_rib_thick`, `collar_od`, `collar_height`, `sector_count`) and rebinds **`71` `d*` parameters** automatically.

---

## 5. 3D-Printing Slicer, Wall-Thickness & Flow-Path Double-Check

### 5.1 Wall Thickness vs Slicer Perimeter Count (`0.40 mm` Nozzle)
| Region | Thickness (`mm` / `in`) | Perimeters @ `0.40 mm` | 3D-Printing Assessment & Adjustment |
| :--- | :--- | :---: | :--- |
| **24 Swept Nozzle Tubes** (`Sweep4..6` minus `Pipe1..3`) | `1.588 mm` (`0.0625 in`) | **Exact `4` walls** | Ideal watertight pressure wall — **once `Sweep4` is removed from `Extrude7`** (which currently thins the 8 outer tubes to `1.257 mm` / `3` walls at `Z = 60 mm`). |
| **3 Canopy Shrouds** (`Revolve1..3`) | `1.524 mm` (`0.0600 in`) | `3.8` walls | Enable **Arachne** wall generator so `4` variable-width walls (`0.38 mm`) print smoothly with zero gap-fill chatter (or set `shroud_half_thick = 0.0315 in` for exact `1.60 mm`). |
| **8 Radial Spokes** (`Extrude1`) | `1.905 mm` (`0.0750 in`) | `4.5` walls | Rigid structural bracing; center with `Symmetric` (`±0.0375 in`). |
| **Middle Bore to Base Pocket** (`Z = 45 mm`) | `0.996 mm` (`0.0392 in`) | `2.5` walls | Narrowest internal ligament above base; keep **4+ wall loops** enabled in slicer so this bridge zone prints `100%` solid perimeters. |
| **16 Outer/Middle Inlet Counterbores** (`Z = 0 .. 1.06 mm`) | **`0.635 mm`** unjoined → **`5.094 mm`** joined | **`1.5` walls** → **`12+` walls** | If printing with the `M165x3` collar, **boolean-Join `Extrude3` into `Body1`**! If printing the smooth `6.000 in` slip-fit base without the collar, consider reducing `Extrude2` counterbore diameter from `0.750 in` to `0.700 in` (`1.27 mm` = `3` outer walls). |
| **Collar Top Flat Rim** (`Z = 19.05 mm` after `Chamfer1`) | `1.270 mm` (`0.0500 in`) | `3` walls | Clean top termination. |

### 5.2 Overhang & First-Layer Thread Summary (Watertight B-Rep Mesh)
| Feature / Zone | Elevation (`Z`) | Overhang Angle (from Vertical) | Area / Span | Slicer / CAD Recommendation |
| :--- | :--- | :---: | :--- | :--- |
| **All 24 Nozzle Tubes** | `0 .. 174.5 mm` | `5.1°` (inner), `15.0°` (mid), `40.0°` (outer) | Continuous | **100% support-free.** Use `<= 0.20 mm` layer height so `40°` outer tube interiors stay smooth for laminar jet flow. |
| **Gothic Canopy Arch Cutouts** (`Extrude6`, `Extrude7`) | `60 .. 143.3 mm` | `45° → 70.7°` pointed apex | `< 2.0 mm` tip | **100% support-free** (pointed Gothic arch self-bridges). |
| **Vaulted Base Windows** (`Revolve5..6`) | `18.6 .. 20.3 mm` | `58.5° → 85.5°` apex | `1.09 mm` apex | **100% support-free.** |
| **`alignment-pin` Blind Ceiling** (`Extrude4`) | `10.25 mm` | `90.0°` (flat circle) | `5.075 mm` dia (`20.1 mm²`) | Bridges cleanly as-is (`+0.25 mm` extra depth already accounts for first bridge layer); optional `118°` drill-point cone eliminates bridging completely. |
| **`M165x3` Thread Flanks** (`Thread7`) | `0 .. 11.43 mm` | **`60.0°`** (`0.0 mm² > 62°`) | `1.72 mm` radial depth | Print at **`0.16–0.20 mm` layer height** with **Outer-after-Inner** wall order. If thread fit is snug, apply `-0.10 mm` *Offset Face* to both helical thread flanks in Fusion. |
| **Thread-Relief Bevel** (`Sketch19` / `Revolve7`) | `11.43 .. 12.95 mm` | `56.3°` → **`51.3°`** (`d52 = 0.06 in`) | `1.905 mm` radial depth | Script softens `d52` from `0.05 in` to `0.06 in` (`51.3°`), meeting `Chamfer1` cleanly with zero supports. |
| **`Z = 0` Helical Thread Start** | `0.00 .. 0.40 mm` | Feather wedge (`0.01 mm` tip) | `1` thread start | Add a **`0.075 in` (`1.9 mm`) × `45°` chamfer** to the bottom `Z = 0` outer edge of the collar (or enable `0.25 mm` Elephant's Foot Compensation in slicer) so the first thread turn never curls or binds. |

### 5.3 Azimuthal Jet Symmetry Check (`bottom` / `Sketch1`)
All 24 bores have identical `0.625 in` (`15.875 mm`) ID (`197.9 mm²` flow area each; `4,750 mm²` total exit area), **but** within each `45°` sector (`22.5°..67.5°`, bisector `45.0°`):
- Inner jet (`d5 = 2.25 deg`) sits `+2.25°` off the `45°` sector bisector (`47.25°`).
- Middle (`36.50°`, `d10 = 8.5 deg`) and Outer (`58.75°`, `d8 = 13.75 deg`) inlets on `R = 2.600 in` alternate **`22.25°` and `22.75°`** spacing around the circle. Since the spray pattern already performs well, leave these angles unchanged unless exact `22.50°` uniformity (`d5 = 0 deg`, `d8 = 11.25 deg`, `d10 = 11.25 deg`) is desired on a future revision.

---

## 6. Ordered Timeline Cleanup & 3D-Print Fix Checklist

### Part A — Automated Parametric Fixes (Run `CleanupMightOakNozzle.py` in Fusion)
1. Open `might-oak-nozzle.f3d` in Autodesk Fusion and save a backup version.
2. Open **Utilities → Scripts and Add-Ins** (`Shift+S`), click **`+`** next to *My Scripts*, select `fusion_scripts/CleanupMightOakNozzle`, and click **Run**:
   - [x] Creates **`26` named User Parameters** (including explicit `M5 × 20 mm` dowel-pin XY/Z 3D-print clearance parameters) and rebinds **`71` `d*` model parameters**, linking `inner-rib` (`Sketch12`) directly to `inner-tube` (`Sketch3`).
   - [x] **Automatically removes `Sweep4` (`outer-tube`) from `[26] Extrude7.participantBodies`**, restoring all 8 outer nozzle tubes to full **`1.588 mm` (4-perimeter)** watertight wall thickness.
   - [x] Softens **`Sketch19` (`relief_groove_width`, `d52`)** from `0.05 in` (`56.3°`) to **`0.06 in` (`51.3°` overhang)** so the upper thread termination prints even cleaner.
   - [x] Deletes the **3 suppressed dead `Hole` features** (`[32] Hole4`, `[33] Hole2`, `[34] Hole3`), **`[50] Split9`** (below-bed `-Z` scrap sleeve), and redundant **`[40] Split10`** (`Z = 5.08 mm` split).
   - [x] Converts **`[43] Extrude3`** to **`One Side (+collar_height)`** above `Z = 0` and prompts whether to **`Join`** it into `Body1` (Yes for 1-piece threaded prints; No if printing the smooth `6.000 in` slip-fit base without the hidden collar).
   - [x] Sets **`[44] Thread7` (`d14`)** to `0.45 in` (`11.43 mm` above `Z = 0`), **preserving Left-Handed `M165x3` by default** if you click *No* so existing printed mating bases remain 100% compatible.
   - [x] Converts **`[46] Extrude4` (`alignment-pin`)** to **`One Side (+10.25 mm)`**, prompts to center **`[22] Extrude1` (`Symmetric ±0.0375 in`)**, updates physical material from `"Steel, mill finish"` to **`PETG Plastic` / `ABS` / `PLA`**, fixes `outter*` / `Sketch18` / `Sketch19` / `Body1` names, and runs **Compute All**.

### Part B — Optional 3-Minute Manual 3D-Print Polish in Fusion & Slicer Settings
1. **Add a Bottom Thread Lead-In Chamfer (`Z = 0`, if printing the `M165x3` Collar):**
   - Roll the timeline marker right *before* **`Thread-collar-M165x3` (`Thread7`)** (or right after it), add a **`0.075 in` (`1.9 mm`) × `45°` Chamfer** on the bottom `Z = 0` outer circular edge (`R = 3.25 in`) to eliminate the razor-thin helical feather edge on layer 1.
2. **Trim the Crown Tip `1.5 mm` Lower (`Z = 174.53 mm` → `173.0 mm`):**
   - In **`inner-rib` (`Sketch12`)** and **`side-rib` (`Sketch14`)**, lower the top point at `R ≈ 26.2 mm` by `0.06 in` (`1.5 mm`) so the ribs stop cleanly just below the inner nozzle exit lips instead of generating `64` micro-sliver triangles (`4.26 µm`) on the final 2 print layers.
3. **Recommended Slicer Settings (Bambu Studio / OrcaSlicer / PrusaSlicer):**
   - **Export format:** Export **3MF** or **high-refinement STL** directly from Fusion after running `CleanupMightOakNozzle.py` (ensures 1 single boolean-joined watertight mesh with no internal `R = 3.0 in` seam).
   - **Wall generator:** **Arachne** (`4` wall loops, **Inner/Outer** wall order) — prints the `1.588 mm` tubes and `1.524 mm` shrouds as continuous solid perimeters with zero gap-fill vibration.
   - **Seam position:** **Random** or **Scarf Joint Seam** — prevents a vertical Z-seam ridge inside the `15.875 mm` water bores from disturbing laminar fountain jets.
   - **Layer height & material:** **`0.16 mm` or `0.20 mm`** (variable layer height `0.16 mm` on `Z = 0..13 mm` threads, `0.20 mm` on `Z = 13..175 mm` crown), **zero supports**, `0.20–0.25 mm` elephant's-foot compensation, in **PETG** or **ASA** (`4` top/bottom shells, `25%` Gyroid infill) for UV and continuous water-immersion durability.
