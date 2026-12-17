# Autodesk Fusion 3D-Printing Audit, Cleanup & Captive Union System — `might-oak-nozzle.f3d` + `upper-shroud.f3d`

## 1. Executive Summary & 3D-Printing Verdict

`might-oak-nozzle.f3d` (`Z = 0.00 .. +175.36 mm`) and `upper-shroud.f3d` (`Z = -152.40 .. 0.00 mm`) form a **3D-printed 24-jet "Mighty Oak" fountain nozzle assembly** (3 concentric rings × 8 jets at `5.1°`, `15.0°`, and `40.0°` exit tilt angles) mated across the `Z = 0.000 mm` 24-port plane with an `M5 × 20 mm` alignment dowel pin and clamped together via a **Slide-Up Captive Plumbing Union Nut** (`captive-union-nut`).

### Why It Already Printed Well (Double-Check Confirmation)
- **99.88% Self-Supporting Nozzle Crown (`Body1`):** Across `603,509 mm²` of surface area on `Body1`, only **`0.12%` (`743.8 mm²`)** exceeds `45°` from vertical, and only **`20.1 mm²`** is horizontal (`88°–90°`) — solely the `5.075 mm` circular ceiling of the `alignment-pin` blind hole (`Z = 10.25 mm`), which bridges cleanly in `< 5 mm` with **zero supports required**.
- **100% Support-Free Slide-Up Captive Union System:** Watertight B-Rep tessellation confirms **`0.00%` (`0.0 mm²`)** of `captive-union-nut`, `upper-shroud-cleaned`, and `might-oak-nozzle-cleaned`'s union collar exceeds `61.5°` from vertical in print orientation (`45.0°` self-centering conical union seat, `60.0°` ISO `M165x3` Right-Handed thread flanks, `45°`-ramped exterior hand-grip ribs, and `45°` thread-relief / anti-elephant's-foot bevels).
- **Zero Trapped Resin / Powder / Support Cavities:** All central and inter-shroud lightening pockets vent continuously from `Z = 0` up through the open central crown, and **all 24 water-jet bores (`0.625 in` / `15.875 mm` ID)** align across `Z = 0.000 mm` with **`0.0000 mm` XY error** and unobstructed flow from inlet to exit.
- **Large Flat `Z = 0` Build-Plate Footprints:** `112.6 cm²` on `might-oak-nozzle-cleaned` (printed upright on `Z = 0`), `137.4 cm²` on `upper-shroud-cleaned` (flipped `180°` with `Z = 0` flat on the bed), and `52.0 cm²` on `captive-union-nut` (printed upright on `Z = 0`) give rock-solid bed adhesion without brims or rafts.

#### Key 3D-Printing & Mechanical Upgrades Delivered
1. **Qidi Plus 4 Modular `10.5"` Slide-On Buoyancy Float System (`float-core-ring-10.5in` + `float-addon-pie-section` + `float-dovetail-lock-pin`, Expandable `10.5" → 16.0"` OD):**
   - **1-Piece `10.50 in` (`266.70 mm`) Core Float Ring** sized specifically for the **Qidi Plus 4 (`305 × 305 × 280 mm`)** build plate (`38.3 mm` XY margin, `0` supports inside or out). Slides up from the bottom of `upper-shroud` over the `M110x3` threads (`111.20 mm` slip bore) to self-center on `upper-shroud`'s `17.10°` cone (`Z = -128.00 .. -16.00 mm`), leaving **both** the top `captive-union-nut` and bottom Left-Handed `M110x3` threads 100% accessible.
   - **`8×` Sealed `45°`-Vaulted Lifeboat Air Chambers (`3,104 cm³` trapped air, `4,655 cm³` displacement):** Delivers **`+3.00 kg` (`+6.61 lb`) net upward lift in ASA** (`+2.69 kg / +5.93 lb` in PETG) on the `10.5"` core ring alone — easily floating the entire Mighty Oak head + union + shroud with `+4.2–5.4 lb` of reserve lift!
   - **Expandable `45°` Add-On Buoyancy Pie Sections (`1` to `8` pies → `16.00 in / 406.4 mm` OD) with Outward-Angled Pie-Deck `45°` Drop-In Locking Pins:** `8×` blind-top `45°` dovetail sockets let you slide on `1` to `8` modular `45°` pie sections from below (`+1.32 lb` extra net lift per pie in ASA, up to **`+17.18 lb` total net lift** with all `8` pies!). Every pie is locked from **outside & above** via an **Outward-Angled Pie-Deck `45°` Drop-In Locking Pin** (`float-dovetail-lock-pin` entering the wide-open pie top deck at `R = 155.00 mm` and angling `45°` **inward-and-downward** into the core ring's dovetail boss—so pulling/inserting a pin moves **upward-and-outward away from the nozzle crown and union nut** with `0.000000 mm³` interference along a `500 mm` extraction ray!).
2. **Slide-Up Captive Plumbing Union Nut System (`captive-union-nut` + `160 mm / 45°` Shroud Flange + Right-Handed `M165x3` Nozzle Collar):**
   - Replaces the zero-preload split external thread across `Z = 0` with a true **1-piece Slide-Up Captive Union Nut** that slides up effortlessly from `upper-shroud`'s narrow `110 mm` bottom (`153.60 mm` lower lip bore = `+0.70 to +1.20 mm` slip clearance), seats against an **`OD = 160.00 mm`, `45.0°` self-centering conical flange** on `upper-shroud` (`22.3 cm²` bearing area), and threads onto **Right-Handed `M165x3`** external threads on `might-oak-nozzle` (`4.4–4.5` full turns with `+0.39 mm` radial / `+0.78 mm` diametral 3D-print flank clearance) to pull both dowel-pinned faces tightly together like a screw jack!
   - Preserves `upper-shroud`'s bottom **Left-Handed `M110x3`** inlet thread so it still screws directly onto your existing printed fountain riser base.
   - Includes an optional **`1.50 mm`-thick 95A TPU 24-Port Face Gasket** (`tpu-24-port-face-gasket.{step,stl}`) for high-pressure inter-port sealing.
3. **Restore Full 4-Perimeter Outer Tube Wall (`[26] Extrude7` Gouge):** `Extrude7` (`Sketch18` arch cut) accidentally included `Sweep4` (`outter-tube`) in *Objects to Cut*, shaving the 8 outer nozzle walls from **`1.588 mm` (`4 × 0.40 mm` walls)** down to **`1.257 mm` (`~3` walls)** at `Z = 60 mm`. *(Automated in `CleanupMightOakNozzle.py`.)*
4. **Eliminate Stray `-Z` Scrap Body (`entity#59`), Degenerate Spindle-Torus Shrouds, Unjoined Body Seams & `Z = 0` Thread Feather Edges:**
   - Removes the below-bed `-Z` scrap sleeve (`entity#59`) from `might-oak-nozzle`, rebuilds all `56` self-intersecting spindle-torus (`R_major < R_minor`) shroud faces as exact non-periodic rational NURBS patches (`Z_min = 0.00 mm`), converts the collar to a **Right-Handed `M165x3`** `Z = 0 .. +19.05 mm` collar with a **`1.84 mm × 45°` bottom `Z = 0` thread lead-in chamfer**, and unifies `upper-shroud`'s solids + new captive flange.
5. **Crown Tip Micro-Slivers (`Z = 174.53 mm`) & Center Hub Pinwheel Offset (`Extrude1`):** `Extrude1` (`-0.075 in` one-sided) offsets the 8 radial spokes at `R = 0`, and `inner-rib`/`side-rib` graze the `Z = 174.53 mm` inner nozzle exit rim (`64` micro-faces `< 0.1 mm²`).

### Branch Deliverables
| File | Purpose | Verification Status |
| :--- | :--- | :--- |
| `mighty-oak-complete-assembly.f3d` / `.step` | **Complete 22-Component Full `16.0"` Floating Fountain Assembly** (`mighty-oak-nozzle`, phase-matched `captive-union-nut`, `tpu-24-port-face-gasket`, `m5x20-alignment-dowel-pin`, `upper-shroud`, `float-core-ring-10.5in`, all `8×` `float-addon-pie-section` modules forming the full `16.0"` circle, and all `8×` seated outward-angled `float-dovetail-lock-pin` retainers). | `cadmpeg check: OK (0 errors, 0 warnings)`; `24` closed solids, `0` sheet bodies; `0.000 mm³` boolean & `500 mm` insertion-ray interference. |
| `float-core-ring-10.5in.f3d` / `.step` / `.stl` | **1-Piece Qidi Plus 4 `10.50 in` (`266.70 mm` OD × `112.0 mm`) Slide-On Core Buoyancy Float Ring** (`8` sealed `45°`-vaulted air chambers, `17.1°` shroud cradle, `8×` blind-top `45°` dovetail sockets + `8×` `9.5 mm`-deep `45°` blind locking-pin sockets). | `cadmpeg check: OK (0 errors, 0 warnings)`; `1` closed solid, `0` sheet bodies; STL `watertight=True`. |
| `float-addon-pie-section.f3d` / `.step` / `.stl` | **Modular `45°` Add-On Buoyancy Pie Section** (`10.5" → 16.0" / 406.4 mm` OD, `2` sealed `45°`-vaulted air cells, slide-up male `45°` dovetail tongue with `0.34 mm` clearance + **Outward-Angled Pie-Deck `45°` Drop-In Pin Bore** at `R = 155 mm`; print `1–8` pies). | `cadmpeg check: OK (0 errors, 0 warnings)`; `1` closed solid, `0` sheet bodies; STL `watertight=True`. |
| `float-dovetail-lock-pin.f3d` / `.step` / `.stl` | **3D-Printable Outward-Angled `45°` Finger-Knob Locking Pin** (`68.9 mm` length, `Ø 4.76 mm` shaft in `Ø 5.20 mm` bore, `Ø 11.0 mm` finger pull-knob pointing up-and-outward away from the nozzle; print `1` per pie upright on `Z = 0` with `0` supports). | `cadmpeg check: OK (0 errors, 0 warnings)`; `1` closed solid, `0` sheet bodies; STL `watertight=True`. |
| `might-oak-nozzle.f3d` & `upper-shroud.f3d` | Original parametric Fusion archives (kept **bit-for-bit untouched** vs `main`). | Decoded & audited (`51` + `21` timeline items). |
| `captive-union-nut.f3d` / `.step` / `.stl` | **1-Piece Slide-Up Captive Plumbing Union Nut** (`153.6 mm` lower bore, `45°` conical seat, `162.2 mm` flange bore, Right-Handed `M165x3` internal thread, `16×` `45°`-ramped grip ribs to `181.6 mm` OD). | `cadmpeg check: OK (0 errors, 0 warnings)`; `1` closed solid (`134.2 cm³`); STL `watertight=True`. |
| `upper-shroud-cleaned.f3d` / `.step` | Cleaned `upper-shroud` upgraded with the **`OD = 160.0 mm`, `45.0°` Captive Union Flange Collar** (`Z = -12.05 .. 0.00 mm` + `0.6 mm` `Z = 0` chamfer), preserving the bottom **Left-Handed `M110x3`** thread. | `cadmpeg check: OK (0 errors, 0 warnings)`; `3` closed solids (`830.3 cm³`). |
| `might-oak-nozzle-cleaned.f3d` / `.step` | Cleaned `1`-solid `might-oak-nozzle` with `-Z` scrap removed, spindle-torus shroud surfaces converted to non-periodic rational NURBS, and **Right-Handed `M165x3`** external collar (`Z = 0 .. +19.05 mm`) + `1.84 mm × 45°` `Z = 0` lead-in chamfer. | `cadmpeg check: OK (0 errors, 0 warnings)`; `1` closed solid (`743.0 cm³`, `Z_min = 0.00 mm`). |
| `tpu-24-port-face-gasket.step` / `.stl` | Optional **`1.50 mm`-thick 95A TPU 24-Port + Dowel-Pin Face Gasket** (`OD = 159.2 mm`, `ID = 64.5 mm`, `24 × 16.50 mm` ports, `5.25 mm` pin hole). | `cadmpeg check: OK (0 errors, 0 warnings)`; STL `watertight=True` (`17.2 cm³`). |
| `fusion_scripts/BuildCompleteAssembly/` | **Full-Timeline Fusion Complete Assembly Builder** — imports original `upper-shroud.f3d` + `might-oak-nozzle.f3d` with native timelines, upgrades both, builds parametric union nut, gasket, dowel pin, `10.5"` core float + all `8` linked pie & `8` outward lock-pin modules (`22` components), and adds live **As-Built Joints**. | AST, manifest & mock `adsk` dry-run verified. |
| `fusion_scripts/CreateModularFloat/` | Parametric Fusion generator creating `float-core-ring-10.5in`, `float-addon-pie-section`, and outward `float-dovetail-lock-pin` natively in any empty Fusion Design (`6` User Parameters). | AST, manifest & mock `adsk` dry-run verified. |
| `fusion_scripts/CreateCaptiveUnionNut/` | Parametric Fusion generator creating `captive-union-nut` natively in any empty Fusion Design (`9` User Parameters). | AST & manifest verified. |
| `fusion_scripts/CleanupUpperShroud/` | Parametric Fusion upgrader adding `21` User Parameters, creating the native `160 mm / 45°` Captive Union Flange (`Revolve Join`), and unifying all shroud bodies into `1` solid. | AST & manifest verified. |
| `fusion_scripts/CleanupMightOakNozzle/` | Parametric Fusion upgrader adding `26` User Parameters, fixing `Extrude7`, pruning dead holes/splits, joining the collar, and switching `Thread7` to Right-Handed `M165x3` + `1.8 mm` `Z = 0` chamfer. | AST & manifest verified. |

---

## 2. Component, Body & Mass Properties Audit (3D-Printed Polymer vs Default Steel)

- **Stored Physical Material Issue:** Both original `.f3d` files assign Fusion's default `"Steel, mill finish"` (`7.85 g/cm³`). All Fusion scripts automatically assign **`PETG Plastic` / `ABS` / `PLA`** (and on the Qidi Plus 4's active `65°C` heated chamber, **`ASA` @ `1.07 g/cm³`** is ideal for UV-proof outdoor buoyancy).
- **Actual 3D-Printed Volume & Filament Mass (`ASA` @ `1.07 g/cm³` & `PETG` @ `1.27 g/cm³`):**

| Part / Body | Z Bounds (`mm`) | Solid Plastic Volume | 100% Solid ASA / PETG | Est. Print Mass (Walls + Gyroid) | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`might-oak-nozzle-cleaned`** (`Body1` + RH `M165x3` Collar) | `0.000 .. +175.359` | `743.0 cm³` | `795 g` / `944 g` | `~500–680 g` | `1` unified closed solid (`Z_min = 0.00 mm`); Right-Handed `M165x3` collar + `Z = 0` chamfer. |
| **`upper-shroud-cleaned`** (Manifold + `160 mm / 45°` Flange + LH `M110x3` Neck) | `-152.400 .. 0.000` | `830.3 cm³` | `888 g` / `1,054 g` | `~540–735 g` | Print flipped `180°` with `Z = 0` flat on build plate (`0.0 mm²` external overhang `> 45°`). |
| **`captive-union-nut`** (1-Piece Slide-Up Union Nut) | `0.000 .. +30.000` *(print)* / `-14.20 .. +15.80` *(seated)* | `134.2 cm³` | `144 g` / `170 g` | `~105–138 g` | Print upright on `Z = 0` (`4–5` walls, `25–30%` Gyroid, zero supports). |
| **`tpu-24-port-face-gasket`** *(Optional 95A TPU Seal)* | `0.000 .. +1.500` | `17.2 cm³` | `21 g` *(TPU)* | `21 g` (`100%` concentric) | `6` concentric bottom/top shells (`0.25 mm` layers) in `95A` or `85A` TPU. |
| **`float-core-ring-10.5in`** (`266.70 mm` OD Core Float) | `0.000 .. +112.000` *(print)* / `-128.00 .. -16.00` *(seated)* | `1,549 cm³` *(`+3,104 cm³` sealed air!)* | `1,657 g` / `1,967 g` | `~1,290 g` ASA / `~1,530 g` PETG | `4,655 cm³` displacement → **`+6.61 to +7.3 lb` net lift alone**! 1-piece Qidi Plus 4 print (`0` supports). |
| **`float-addon-pie-section`** *(Each `45°` Add-On Pie, `1–8×`)* | `0.000 .. +112.000` *(print)* / `-128.00 .. -16.00` *(seated)* | `394 cm³` *(`+627 cm³` sealed air!)* | `422 g` / `501 g` | `~330 g` ASA / `~390 g` PETG | `1,021 cm³` displacement → **`+1.32 lb` ASA / `+1.15 lb` PETG extra net lift per pie** (`10.5" → 16.0"` OD). |
| **`float-dovetail-lock-pin`** *(Outward `45°` Pin, `1–8×`)* | `0.000 .. +68.900` *(print)* | `1.87 cm³` | `2.0 g` / `2.4 g` | `2.0 g` (`100%` walls) | Slides in at `45°` from **outside** on the pie top deck (`R = 155 mm`) — zero nozzle/nut collision! |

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
| `43` | **`Extrude3`** | Extrude | `Symmetric (±0.75 in)` + `New Body` (`6.0..6.5 in` collar) | Extruded `-0.75 in` below build plate and left unjoined. Script converts to **`One Side (+0.75 in)`** and **`Join`s** into `Body1`. |
| `44` | **`Thread7`** | Thread | Modeled **ANSI Metric `M165x3` (`6g`), Left-Hand**, `d14 = 1.2 in` | Coarse `3 mm` pitch + `60°` flank prints support-free. Script switches `Thread7` to standard **Right-Handed `M165x3`** (`d14 = 0.45 in`) to engage `captive-union-nut` + adds a `1.8 mm × 45°` `Z = 0` lead-in chamfer. |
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

## 6. Ordered Timeline Cleanup & 3D-Print Fix Checklist (`might-oak-nozzle.f3d`)

### Part A — Automated Parametric Fixes (Run `CleanupMightOakNozzle.py` in Fusion)
1. Open `might-oak-nozzle.f3d` in Autodesk Fusion and save a backup version.
2. Open **Utilities → Scripts and Add-Ins** (`Shift+S`), click **`+`** next to *My Scripts*, select `fusion_scripts/CleanupMightOakNozzle`, and click **Run**:
   - [x] Creates **`26` named User Parameters** (including explicit `M5 × 20 mm` dowel-pin XY/Z 3D-print clearance parameters) and rebinds **`71` `d*` model parameters**, linking `inner-rib` (`Sketch12`) directly to `inner-tube` (`Sketch3`).
   - [x] **Automatically removes `Sweep4` (`outer-tube`) from `[26] Extrude7.participantBodies`**, restoring all 8 outer nozzle tubes to full **`1.588 mm` (4-perimeter)** watertight wall thickness.
   - [x] Softens **`Sketch19` (`relief_groove_width`, `d52`)** from `0.05 in` (`56.3°`) to **`0.06 in` (`51.3°` overhang)** so the upper thread termination prints cleanly without supports.
   - [x] Deletes the **3 suppressed dead `Hole` features** (`[32] Hole4`, `[33] Hole2`, `[34] Hole3`), **`[50] Split9`** (below-bed `-Z` scrap sleeve), and redundant **`[40] Split10`** (`Z = 5.08 mm` split).
   - [x] Converts **`[43] Extrude3`** to **`One Side (+collar_height)`** above `Z = 0` and **`Join`s** it into `Body1` (thickening the 16 outer/middle `Z = 0` counterbore walls from `0.635 mm` to `5.09 mm` with zero internal slicer seam).
   - [x] Switches **`[44] Thread7`** (`d14 = 0.45 in`) to standard **Right-Handed `M165x3`** to mate with `captive-union-nut`, and adds a **`1.8 mm × 45°` bottom `Z = 0` thread lead-in / anti-elephant's-foot chamfer** (`Chamfer-Z0-thread-lead-in`).
   - [x] Converts **`[46] Extrude4` (`alignment-pin`)** to **`One Side (+10.25 mm)`**, prompts to center **`[22] Extrude1` (`Symmetric ±0.0375 in`)**, updates physical material from `"Steel, mill finish"` to **`PETG Plastic` / `ABS` / `PLA`**, fixes `outter*` / `Sketch18` / `Sketch19` / `Body1` names, and runs **Compute All**.

### Part B — Optional Crown Polish in Fusion
- **Trim the Crown Tip `1.5 mm` Lower (`Z = 174.53 mm` → `173.0 mm`):** In **`inner-rib` (`Sketch12`)** and **`side-rib` (`Sketch14`)**, lower the top point at `R ≈ 26.2 mm` by `0.06 in` (`1.5 mm`) so the ribs stop cleanly just below the inner nozzle exit lips instead of generating `64` micro-sliver triangles (`4.26 µm`) on the final 2 print layers.

---

## 7. Mating Part Audit & Captive Union Flange Upgrade — `upper-shroud.f3d`

### 7.1 Mating Interface Verification (`Z = 0.000 mm`) & Original Missing Threads
`upper-shroud.f3d` (`Z = -152.40 .. 0.00 mm`, `21` timeline features, `5` sketches, `44` parameters `d3..d397`) is the lower 24-channel conical distribution manifold feeding `might-oak-nozzle.f3d` across `Z = 0.000 mm`:
- **24 Water Ports (`0.625 in` / `15.875 mm` ID):** `Sketch8` (`d12 = 13.75 deg`, `d13 = d14 = 2.6 in`, `d15 = 8.5 deg`, `d16 = 2.25 deg`, `d17 = 1.75 in`, `d20..22 = 0.625 in`) matches `bottom` (`Sketch1`) in `might-oak-nozzle.f3d` with **`0.0000 mm` mathematical XY error** (outermost port inner wall at `R = 73.978 mm`).
- **`M5 × 20 mm` Alignment Dowel Pin (`(X = 57.959 mm, Y = 2.560 mm)`):** **`0.0000 mm` XY offset** between `might-oak-nozzle.f3d` (`D = 5.075 mm` snug hole, `10.25 mm` deep) and `upper-shroud.f3d` (`d33 = 5.20 mm` slip-fit hole, `10.00 mm` deep).
- **Why the Original Upper Threads Were Missing:** Both parts were originally modeled together across `Z = 0`, and `Split9` in `might-oak-nozzle.f3d` left the `-Z` half (`entity#59`, `Z = -19.05 .. 0.00 mm`) behind in the nozzle file while leaving `upper-shroud.f3d` with a bare `6.000 in` (`152.40 mm`) top cylinder.
- **Why Replacing the Split Thread with a Captive Union Flange Is Superior:** A split same-pitch `M165x3` external thread across two dowel-pinned halves advances `3.0 mm/rev` on both halves simultaneously, producing **zero axial clamping squeeze** across `Z = 0` and binding whenever a gasket or first-layer tolerance introduces any axial gap. Replacing `upper-shroud`'s upper thread with a smooth **`OD = 160.00 mm`, `45.0°` self-centering Captive Union Flange** lets `captive-union-nut` slide up from the narrow `110 mm` bottom and pull both faces tightly together with true screw-jack preload!

### 7.2 Timeline & Body Issues Fixed in `upper-shroud.f3d` (`CleanupUpperShroud.py`)
1. **3 Separate Unjoined Solid Bodies Unified + Parametric Captive Flange Added:**
   - Adds native parametric `Sketch` (`captive-union-flange-profile`) + `360° Revolve (Join)` (`Revolve-captive-union-flange`) creating the **`OD = 160.00 mm` Captive Union Flange** (`Z = -8.50 .. 0.00 mm`, `0.60 mm × 45°` `Z = 0` anti-elephant's-foot chamfer, and **`45.0°` conical bearing shoulder** from `Z = -8.50 → -12.30 mm`).
   - Boolean-joins `Solid 0` (`24`-channel manifold + flange), `Solid 1` (`Z = -152.40 .. -101.60 mm` **Left-Handed `M110x3`** lower inlet neck — **kept Left-Handed** to fit your existing printed fountain riser), and `Solid 2` (`-3.5°` central cone core) into **`1` single watertight solid (`upper-shroud`)**.
2. **Dead Features Pruned & 21 Named User Parameters Added:**
   - Deletes empty `[0] Base Feature2` (`0` bodies) and suppressed `[9] Extrude7`.
   - Creates **`21` named User Parameters** (`flange_od = 160 mm`, `flange_land_height = 8.5 mm`, `pin_nominal_dia = 5 mm`, `pin_slip_clearance = 0.2 mm`, `pin_slip_dia = 5.2 mm`, `base_od`, `tube_bore_id`, `lower_neck_len`, `diffuser_sphere_dia`, etc.), rebinds **`23` `d*` parameters**, and assigns `PETG Plastic` / `ABS` / `PLA`.

---

## 8. Slide-Up Captive Plumbing Union Nut System — Engineering & 3D-Printing Guide

### 8.1 Cross-Section Architecture & Assembly Sequence
```
       [ might-oak-nozzle-cleaned ]     <-- Printed upright on Z = 0 (zero supports)
       |  Right-Handed M165x3     |         Z = 0..+14.5 mm RH external thread + 1.84 mm Z=0 lead-in chamfer
  =====+==========================+===== <-- Z = 0.000 mm mating plane + M5x20 dowel pin + optional 1.5 mm TPU gasket
  |Nut |  OD 160.0 mm Flange      | Nut| <-- upper-shroud Captive Flange (Z = 0..-8.5 mm) + 45.0° conical shoulder
  | 45° \________________________/ 45° | <-- Nut 153.6 mm lower bore catches 45.0° shoulder across 22.3 cm² area!
         \    upper-shroud      /            (upper-shroud prints flipped 180° on Z = 0 with ZERO supports)
          \                    /
           |  M110x3 (LH)     |         <-- Slide `captive-union-nut` UP from this narrow 110 mm bottom end,
                                            insert M5x20 pin (+ optional TPU gasket), and spin clockwise (RH)
                                            onto `might-oak-nozzle`! Bottom LH M110x3 threads onto existing base.
```

### 8.2 Verified 3-Part Fit, Thread & Tolerance Stackup (Seated `Z_nut_bottom = -14.20 mm`)
| Interface / Dimension | Shroud / Nozzle Value | `captive-union-nut` Value | Verified Clearance / Engagement |
| :--- | :---: | :---: | :--- |
| **1. Slide-Up Insertion Over Lower Shroud** | `109.76 → 152.90 mm` OD | `153.60 mm` Lip ID (`R = 76.80 mm`) | **`+0.70 to +43.8 mm` diametral slip** (slides smoothly up from bottom). |
| **2. Self-Centering `45.0°` Conical Bearing Seat** | `R = 76.45 → 80.00 mm` (`45.0°`) | `R = 76.80 → 81.10 mm` (`45.0°`) | **`3.20 mm` radial contact (`R = 76.80..80.00 mm`) = `2,229 mm²` (`22.3 cm²`)** conical clamping surface. |
| **3. Flange Radial Clearance Inside Nut** | `160.00 mm` Flange OD (`R = 80.00 mm`) | `162.20 mm` Bore ID (`R = 81.10 mm`) | **`+2.20 mm` diametral (`+1.10 mm` radial) clearance** — never rubs while spinning. |
| **4. Axial Draw-Up Over-Travel Headroom** | Flange top at `Z_assy = 0.00 mm` | Thread step at `Z_assy = +1.30 mm` | **`+1.30 mm` extra draw-up travel** — guarantees full clamping squeeze even without a gasket! |
| **5. `M165x3` Right-Handed Thread Engagement** | `Z_assy = 0.00 .. +14.50 mm` (`6g`) | `Z_print = 15.50 .. 29.20 mm` | **`13.20 mm` (`4.40` full turns)** bare; **`13.50 mm` (`4.50` full turns)** with `1.50 mm` TPU gasket (`> 2.2 m` helical shear length). |
| **6. `M165x3` 3D-Print Flank Clearance** | `R_minor = 80.66`, `R_major = 82.38 mm` | `R_minor = 81.10`, `R_root = 82.72 mm` | **`+0.39 mm` radial (`+0.78 mm` diametral) clearance**, retaining **`1.28 mm` radial `60°` flank overlap** so a `165 mm` FDM ring spins smoothly by hand! |
| **7. Nut Hoop Wall & Ergonomic Grip** | Nozzle base above collar `<= 152.40 mm` | `178.00 mm` body OD / `181.60 mm` across `16×` ribs | **`6.28 mm` solid hoop wall** outside thread root (`15+` perimeters) + wide-open clearance above collar. |
| **8. Optional `95A` TPU 24-Port Face Gasket** | `24 × 15.875 mm` ports + `5.0 mm` pin | `1.50 mm` thick, `24 × 16.50 mm` holes, `5.25 mm` pin hole | **`+0.31 mm` radial port margin** (`OD = 159.2 mm` sits flush inside `160.0 mm` flange). |

### 8.3 Recommended 3D-Printing Orientations & Slicer Settings (Zero Supports on All 4 Parts!)
1. **`captive-union-nut.stl` (or `.step` / `.f3d`):**
   - **Orientation:** Upright as exported (`Z = 0` lower captive-lip face flat on the build plate). Every overhang is `<= 45°` (conical seat & grip-rib ramps) or `60°` (ISO `M165x3` thread flanks) — **zero supports**.
   - **Settings:** **`0.16 mm` or `0.20 mm` layer height**, **PETG** or **ASA**, **`4–5` wall loops** (Arachne, Inner/Outer), `5` top/bottom shells, **`25–30%` Gyroid infill**.
2. **`upper-shroud-cleaned.step` (or `.f3d`):**
   - **Orientation:** **Flip `180°`** in your slicer so the wide `Z = 0` (`160 mm`) 24-hole flange face sits flat on the build plate and the **Left-Handed `M110x3`** inlet points upward — **zero external supports** (`45°` flange shoulder, `~17°` cone, `60°` `M110x3` threads).
   - **Settings:** **`0.20 mm` layer height**, **PETG** or **ASA**, **`4` wall loops** (Arachne), `25%` Gyroid infill, Scarf or Random seam.
3. **`might-oak-nozzle-cleaned.step` (or `.f3d`):**
   - **Orientation:** Upright as exported (`Z = 0` 24-hole inlet face flat on the build plate) — **zero supports**.
   - **Settings:** **`0.16 mm`** layer height on `Z = 0 .. 15 mm` Right-Handed `M165x3` threads and **`0.20 mm`** on `Z = 15 .. 175 mm` crown (or uniform `0.16–0.20 mm`), **Arachne** (`4` wall loops), Scarf or Random seam, **PETG** or **ASA**.
4. **`tpu-24-port-face-gasket.stl` *(Optional High-Pressure Face Seal)*:**
   - **Orientation:** Flat on `Z = 0` (`1.50 mm` tall = `6–8` layers).
   - **Settings:** **`95A` or `85A` TPU**, `0.20–0.25 mm` layer height, **`100%` Concentric infill** (or `6` bottom + `6` top concentric surface layers) so every port is ringed by continuous unbroken elastomeric sealing beads.

---

## 9. Qidi Plus 4 Modular `10.5"` Buoyancy Float System (`float-core-ring-10.5in` + `float-addon-pie-section` + `float-dovetail-lock-pin`)

### 9.1 Slide-On Conical Cradle, Blind-Top Dovetails & Outward-Angled Pie-Deck `45°` Drop-In Lock Pins
```
      (Pin) <-- Slides IN from wide-open outside sky!  [ might-oak-nozzle ]  Slides IN from outside! --> (Pin)
        \                |  captive-union-nut (RH)  |                 /
      +--\-----------+---+--------------------------+---+-----------/--+
      |   \ Add-On   ||  |      \ 17.1° Cone /      |  ||  Add-On  /   | <-- Z = -16.0 mm float top deck
      |    \  Pie    ||45°\      \          /      /45°||   Pie   /    |     Outward 45° pin enters pie top deck
      |     \------->\Stop \      \ Shroud /      /Stop/<--------/     |     at R = 155 mm & locks 8.2 mm deep into
      | R=133.7..203 ||     |      |Slip ID|     |     |  -> 16.0" OD  |     core ring boss (0 nozzle interference!)
      +--------------+------+------+-------+-----+-----+---------------+ <-- Z = -128.0 mm float bottom
                                   |M110x3 |                             <-- Z = -152.4..-128.0 mm Left-Handed M110x3
                                   +-------+                                 remains 100% exposed to lock float captive!
```

- **Exact `10.50 in` (`266.70 mm`) 1-Piece Core Ring for Qidi Plus 4 (`305 × 305 × 280 mm`):**
  - Footprint `266.70 × 266.70 × 112.00 mm` leaves **`38.3 mm` (`19.15 mm/side`) XY bed margin** and **`168.0 mm` Z headroom** on the Qidi Plus 4.
  - **Slide-Up Captive Fit on `upper-shroud`:** Lower `111.20 mm` slip bore (`R = 55.60 mm`) slides smoothly up from the bottom over the `109.76 mm` `M110x3` threads (`+1.44 mm` diametral clearance) and nests directly onto `upper-shroud`'s **`17.103°` conical taper** (`R = 56.10 → 76.72 mm`, `0.000000 mm³` boolean interference). Once your lower pump/standpipe adapter threads onto the exposed Left-Handed `M110x3` neck (`Z = -152.40 .. -128.00 mm`), the float is mechanically trapped and cannot slip off.
- **`8×` Independent `45°`-Vaulted Lifeboat Air Chambers (`0` Internal Supports):**
  - Divided by `8` radial bulkheads into **8 independent hermetically sealed air chambers** (`3,104 cm³` total trapped air) with `2.80 mm` (`7`-wall) outer/inner/bottom hull armor and **`45.0°` self-supporting vaulted ceilings** meeting at a narrow `3.40 mm` apex bridge — zero internal or external supports required.
- **Outward-Angled Pie-Deck `45°` Drop-In Locking Pins (`0.000000 mm³` Nozzle/Nut Collision Along `500 mm` Insertion Path!):**
  - An inward-tilted pin near the union nut would hit `captive-union-nut` / `might-oak-nozzle` when sliding in or out. Instead, each **`Ø 5.20 mm` locking-pin bore enters out on the wide-open flat TOP DECK OF THE PIE** at **`R = 155.00 mm`** (completely outside the nozzle crown & union nut!) and angles **`45.0°` INWARD-AND-DOWNWARD** through the pie's solid `±2.8°` central bulkhead and male dovetail back wall (`X = 123.70 mm`), locking **`8.24 mm` deep into the solid armor boss** of `float-core-ring-10.5in` (`0.000000 mm³` overlap with any air chamber!).
  - **How to insert or remove any pin (even with all `8` pies & nozzle installed):** Because the pin pull-knob points **UPWARD-AND-OUTWARD (`+45°` away from the fountain)** into completely empty air, you simply slide the pie up from underneath until it stops against the `45°` roof, and **drop `float-dovetail-lock-pin` straight down-and-inward from outside the nozzle**!

### 9.2 Verified Buoyancy, Net Upward Lift & Scalability Table
*(Calculated conservatively using 100%-solid CAD wall/boss plastic mass; printing with `5` walls + `20%` Gyroid infill inside the thick dovetail bosses saves an extra `~200–380 g`, adding another `+0.4 to +0.8 lb` of bonus lift!)*

| Configuration | Outer Span | Displaced Water | Net Upward Lift (**ASA** `1.07 g/cm³`) | Net Upward Lift (**PETG** `1.27 g/cm³`) | Recommended Use Case |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Core `10.5"` Ring Only** (`0` pies) | `10.50 in` (`266.7 mm`) | `4,655 cm³` (`10.26 lb`) | **`+3.00 kg` (`+6.61 lb`)** | **`+2.69 kg` (`+5.93 lb`)** | Floats full Mighty Oak head + union + shroud (`~1.8–2.4 lb` wet load) at `~36%` draft with **`+4.2–5.0 lb` reserve lift**! |
| **Core + `2` Opposite Pies** (`0°, 180°`) | `10.5" × 16.0"` | `6,697 cm³` (`14.76 lb`) | **`+4.20 kg` (`+9.25 lb`)** | **`+3.73 kg` (`+8.22 lb`)** | Extra hose/adapter payload + directional pitch stability. |
| **Core + `4` Balanced Pies** (`0°, 90°, 180°, 270°`) | `16.00 in` (`406.4 mm` cross) | `8,739 cm³` (`19.27 lb`) | **`+5.39 kg` (`+11.89 lb`)** | **`+4.77 kg` (`+10.52 lb`)** | Wide `16"` outrigger roll stability against high-pressure jet reaction! |
| **Core + All `8` Pies** (Full Circle) | `16.00 in` (`406.4 mm` full) | `12,823 cm³` (`28.27 lb`) | **`+7.79 kg` (`+17.18 lb`)** | **`+6.85 kg` (`+15.11 lb`)** | **Included in `mighty-oak-complete-assembly`** — maximum buoyancy for heavy submersible pump + plumbing below `M110x3`! |

### 9.3 Qidi Plus 4 Watertight Float Slicer Settings (`305 × 305 × 280 mm`)
1. **Best Filament for Qidi Plus 4 — `ASA` (#1) or `PETG` (#2):**
   - Your Qidi Plus 4's **enclosed `65°C` active chamber heater** makes **`ASA`** effortless to print warp-free at `266.7 mm` diameter (`255–265°C` nozzle, `100°C` PEI bed, `55–60°C` chamber). **`ASA` (`1.07 g/cm³`)** is inherently UV/sunlight-proof for outdoor ponds/pools and **`16%` lighter than PETG (`1.27 g/cm³`)**, giving you **`+0.68 to +2.07 lb` more net buoyancy** for free. (`PETG` at `240–245°C` nozzle / `75–80°C` bed also works great.)
2. **Hermetic Watertight Wall & Seam Settings (`float-core-ring-10.5in.stl`, `float-addon-pie-section.stl` & `float-dovetail-lock-pin.stl`):**
   - **Orientation:** Upright as exported (`Z = 0` flat on the PEI plate; for `float-dovetail-lock-pin.stl`, the flat `Ø 11.0 mm` finger-knob top sits on `Z = 0` with `<= 45°` slopes so you can batch all `8` pins at once with a `3 mm` outer brim and **zero supports**!).
   - **Nozzle & Layer Height:** `0.40 mm` nozzle, **`0.20 mm` layer height** (`0.42–0.45 mm` line width).
   - **Walls & Top/Bottom Shells:** **`5` or `6` wall loops** (Arachne wall generator, **Inner/Outer** order) + **`6` bottom shells** + **`6` top shells** (`1.20 mm` solid top/bottom skin). Since the hull walls are `2.6–2.8 mm` thick, `5–6` wall loops print the entire air-chamber shell as **100% solid concentric perimeters**!
   - **Infill (Only Inside Dovetail Armor Bosses):** **`20%` Gyroid** (keeps dovetail sockets & pin bosses rigid while trimming `~20%` plastic weight).
   - **Seam & Extrusion Flow for 100% Leak-Free Fusion:** Enable **Scarf Joint Seam** (Contour & Hole) or **Random Seam**, set **Flow Ratio / Extrusion Multiplier `+2%`** (e.g. `1.00` instead of `0.98`), and print `+5°C` warmer than normal decorative prints so inter-layer bonds fuse hermetically watertight.
   - **Multi-Pie Batching:** `float-addon-pie-section.stl` (`79.5 × 150.9 × 112.0 mm`) fits **`2` to `3` pie sections per Qidi Plus 4 build plate**!
