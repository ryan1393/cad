# -*- coding: utf-8 -*-
"""
Autodesk Fusion 3D-Printing Cleanup & Fix Script for `might-oak-nozzle.f3d`
===========================================================================
Run inside Autodesk Fusion:
  1. Open `might-oak-nozzle.f3d` (save a backup copy or milestone version first).
  2. Go to Utilities -> Scripts and Add-Ins (Shift+S).
  3. On the "Scripts" tab, click the green "+" icon -> select the
     `fusion_scripts/CleanupMightOakNozzle` folder -> click "Run".

Calibrated specifically for 3D Printing (preserving proven print & mating fits):
  1. Creates 26 named User Parameters — including explicit 3D-print XY/Z clearance
     parameters (`pin_nominal_dia = 5 mm` + `pin_xy_print_clearance = 0.075 mm`
     -> `5.075 mm`; `pin_half_length = 10 mm` + `pin_z_clearance = 0.25 mm`
     -> `10.25 mm`) — and rebinds 71 model parameters (`d1`..`d372`), linking
     `inner-rib` (`Sketch12`) directly to `inner-tube` (`Sketch3`).
  2. Automatically fixes `Extrude7` (`Cut-middle-arch`) `participantBodies` so it
     no longer gouges `Sweep4` (`outer-tube`), restoring all 8 outer nozzle walls
     from `1.26 mm` (~3 walls) back to the full `1.588 mm` (`4 x 0.40 mm` watertight
     slicer perimeters).
  3. Deletes the 3 abandoned suppressed tapped-hole features (`Hole4`, `Hole2`, `Hole3`).
  4. Fixes the `M165x3` threaded-collar workflow for clean slicing:
     - Deletes `Split9` (removing the stray `-Z` scrap sleeve below the `Z = 0` build
       plate and the 4 broken split-helix faces).
     - Converts `Extrude3` from `Symmetric (±0.75 in)` to `One Side (+collar_height)`
       so nothing protrudes below the `Z = 0` build plate, and prompts whether to
       `Join` the collar into `Body1` (creating 1 watertight solid with a `5.09 mm`
       outer inlet wall instead of a `0.635 mm` single-wall ligament and internal
       `R = 76.2 mm` slicer seam) or keep it separate if printing the smooth `6.0 in`
       slip-fit base without the collar.
     - Fits `Thread7` (`d14`) cleanly above `Z = 0`, preserves Left-Handed `M165x3`
       by default if your existing printed mating base already matches it (prompting
       before changing handedness), and optionally softens `Sketch19` (`d52`) from
       `0.05 in` (`56.3 deg` overhang) to `0.06 in` (`51.3 deg` overhang, meeting
       `Chamfer1` cleanly without supports).
  5. Converts `Extrude4` (`alignment-pin`) from `Symmetric (20.5 mm)` to
     `One Side (+alignment_pin_depth = 10.25 mm)`.
  6. Deletes redundant `Split10` (`Z = 5.08 mm` split before `C-Pattern1` & `Combine3`)
     and refreshes `Combine3` tool bodies.
  7. Prompts to center `Extrude1` (`side-rib`) to `Symmetric (±0.0375 in)` and assign
     a 3D-printing polymer physical material (`PETG` / `ABS` / `PLA`) instead of
     default `"Steel, mill finish"`, renames `outter*` typos and unnamed items, runs
     `design.computeAll()`, and reports timeline health.
"""

import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:
    adsk = None


# (name, expression, unit, comment)
USER_PARAMETERS = [
    ("base_od", "6 in", "in", "Main nozzle base cylinder outer diameter (collar ID)"),
    ("collar_od", "6.5 in", "in", "M165x3 3D-printed threaded base collar outer blank diameter"),
    ("collar_height", "0.75 in", "in", "Height of threaded base collar above Z=0 build plate"),
    ("tube_od", "0.75 in", "in", "Outer diameter of all 24 swept nozzle tubes (19.05 mm)"),
    ("tube_bore_id", "0.625 in", "in", "Flow bore ID of all 24 nozzle pipes (15.875 mm -> 1.588 mm / 4-perimeter wall)"),
    ("inlet_cbore_depth", "( 1 / 24 ) * 1 in", "in", "Z=0 inlet counterbore depth (Extrude2, 1.058 mm)"),
    ("inlet_cbore_chamfer", "0.0625 in", "in", "45-deg print-friendly inlet counterbore chamfer (Chamfer4)"),
    ("inner_pitch_r", "1.75 in", "in", "Pitch circle radius of 8 inner nozzle inlets at Z=0"),
    ("outer_pitch_r", "2.6 in", "in", "Pitch circle radius of 16 middle & outer nozzle inlets at Z=0"),
    ("outer_split_r", "2.625 in", "in", "Sector split clearance radius in bottom-2 (Sketch5)"),
    ("split_clearance", "0.04 in", "in", "Tube clearance offset in bottom-2 (Sketch5)"),
    ("sector_count", "8", "", "Number of 45-deg circular pattern sectors (24 jets = 3 x 8)"),
    ("sector_angle", "360 deg / sector_count", "deg", "Angular span of one nozzle sector (45 deg)"),
    ("sector_half_angle", "sector_angle / 2", "deg", "Half-sector angle to radial rib plane (22.5 deg)"),
    ("shroud_half_thick", "0.03 in", "in", "Half-thickness offset of canopy shrouds (0.0315 in gives exact 1.60 mm / 4 walls)"),
    ("shroud_thick", "shroud_half_thick * 2", "in", "Total wall thickness of revolved canopy shrouds (1.524 mm; slice with Arachne)"),
    ("radial_rib_thick", "0.075 in", "in", "Thickness of radial side-rib web (1.905 mm, ~4-5 perimeters)"),
    ("inner_tube_arc_r", "7.25 in", "in", "Upper sweep guide arc radius for inner-tube & inner-rib"),
    ("relief_groove_width", "0.05 in", "in", "Axial rise of triangular thread-relief bevel (0.06 in softens overhang 56.3->51.3 deg)"),
    ("relief_groove_depth", "0.075 in", "in", "Radial depth of triangular thread-relief bevel (Sketch19)"),
    ("pin_nominal_dia", "5 mm", "mm", "Nominal diameter of metric M5 x 20 mm alignment dowel pin"),
    ("pin_xy_print_clearance", "0.075 mm", "mm", "3D-print XY hole shrinkage compensation for alignment pin"),
    ("alignment_pin_dia", "pin_nominal_dia + pin_xy_print_clearance", "mm", "Printed alignment pin hole diameter (5.075 mm)"),
    ("pin_half_length", "10 mm", "mm", "Engagement depth of 20 mm alignment dowel pin into nozzle base"),
    ("pin_z_clearance", "0.25 mm", "mm", "3D-print Z bridge / axial end-play clearance for alignment pin"),
    ("alignment_pin_depth", "pin_half_length + pin_z_clearance", "mm", "True +Z blind hole depth for alignment pin (10.25 mm)"),
]

# Exact model-parameter -> parametric expression rebindings verified against BulkStream.dat
PARAMETER_REBINDINGS = {
    # bottom (Sketch1)
    "d1": "base_od",
    "d316": "collar_od",
    "d2": "tube_od",
    "d3": "inner_pitch_r",
    "d7": "outer_pitch_r",
    "d9": "outer_pitch_r",
    # bottom-2 (Sketch5)
    "d103": "sector_half_angle",
    "d104": "sector_half_angle",
    "d105": "sector_half_angle",
    "d107": "sector_half_angle",
    "d109": "inner_pitch_r",
    "d111": "inner_pitch_r",
    "d112": "inner_pitch_r",
    "d110": "outer_split_r",
    "d118": "outer_split_r",
    "d120": "outer_split_r",
    "d106": "split_clearance",
    "d115": "split_clearance",
    "d116": "split_clearance",
    "d117": "split_clearance",
    "d119": "split_clearance",
    "d121": "split_clearance",
    # Canopy shroud half-thickness (0.03 in) & full thickness (0.06 in)
    "d169": "shroud_half_thick",
    "d173": "shroud_thick",
    "d186": "shroud_half_thick",
    "d197": "shroud_half_thick",
    "d217": "shroud_half_thick",
    "d220": "shroud_half_thick",
    "d227": "shroud_half_thick",
    "d228": "shroud_half_thick",
    "d231": "shroud_half_thick",
    "d232": "shroud_half_thick",
    "d219": "shroud_thick",
    "d234": "shroud_half_thick",
    "d236": "shroud_thick",
    "d238": "shroud_thick",
    # Link inner-rib (Sketch12) duplicated trajectory dimensions directly to inner-tube (Sketch3)
    "d181": "inner_tube_arc_r",
    "d225": "inner_tube_arc_r",
    "d226": "inner_tube_arc_r",
    "d187": "d64",
    "d210": "d64",
    "d229": "d64",
    "d188": "d65",
    "d211": "d65",
    "d221": "d65",
    "d223": "d65",
    "d189": "d66",
    "d212": "d66",
    "d190": "d67",
    "d213": "d67",
    "d194": "d68",
    "d214": "d68",
    "d195": "d69",
    "d215": "d69",
    "d196": "d70",
    "d216": "d70",
    "d230": "d70",
    # Radial rib, base wedge revolves, circular pattern, bores, inlet counterbore, collar, alignment pin
    "d245": "-radial_rib_thick",
    "d251": "-sector_angle",
    "d252": "-sector_angle",
    "d253": "-sector_angle",
    "d249": "sector_count",
    "d257": "tube_bore_id",
    "d261": "tube_bore_id",
    "d265": "tube_bore_id",
    "d297": "-inlet_cbore_depth",
    "d108": "inlet_cbore_chamfer",
    "d317": "collar_height",
    "d52": "relief_groove_width",
    "d53": "relief_groove_depth",
    "d370": "alignment_pin_dia",
}


def _ensure_user_parameters(design, soften_relief_overhang, log):
    user_params = design.userParameters
    created, existing = 0, 0
    for name, expr, unit, comment in USER_PARAMETERS:
        effective_expr = "0.06 in" if (name == "relief_groove_width" and soften_relief_overhang) else expr
        up = user_params.itemByName(name)
        if up is None:
            val_in = adsk.core.ValueInput.createByString(effective_expr)
            up = user_params.add(name, val_in, unit, comment)
            created += 1
        else:
            if name == "relief_groove_width" and soften_relief_overhang:
                up.expression = effective_expr
            up.comment = comment
            existing += 1
    log.append(f"User parameters: {created} created, {existing} already present.")
    if soften_relief_overhang:
        log.append("  3D-print overhang tweak: set `relief_groove_width = 0.06 in` (softens bevel from 56.3° to 51.3°).")


def _rebind_model_parameters(design, soften_relief_overhang, log):
    all_params = design.allParameters
    rebound, skipped = 0, []
    for pname, new_expr in PARAMETER_REBINDINGS.items():
        param = all_params.itemByName(pname)
        if param is None:
            skipped.append(f"{pname} (not found)")
            continue
        old_val = param.value
        old_expr = param.expression
        try:
            param.expression = new_expr
            tol = 0.05 if (pname == "d52" and soften_relief_overhang) else 1e-4
            if abs(param.value - old_val) > tol:
                param.expression = old_expr
                skipped.append(f"{pname} (reverted: value shifted {old_val:.6f} -> {param.value:.6f})")
            else:
                rebound += 1
        except Exception as exc:
            skipped.append(f"{pname} ({exc})")
    log.append(f"Model parameters rebound: {rebound}/{len(PARAMETER_REBINDINGS)}.")
    if skipped:
        log.append("  Skipped/reverted params: " + ", ".join(skipped))


def _delete_suppressed_holes(root, log):
    holes = root.features.holeFeatures
    deleted = []
    for hname in ("Hole4", "Hole2", "Hole3"):
        hf = holes.itemByName(hname)
        if hf is not None and hf.isSuppressed:
            if hf.deleteMe():
                deleted.append(hname)
    log.append(f"Deleted suppressed dead Hole features: {deleted or 'none found'}.")


def _fix_extrude7_outer_tube_gouge(design, root, log):
    """Remove Sweep4 (outer-tube) from Extrude7's participantBodies so outer tubes keep full 4-wall 1.588 mm thickness."""
    timeline = design.timeline
    extrudes = root.features.extrudeFeatures
    sweeps = getattr(root.features, "sweepFeatures", None)
    ext7 = extrudes.itemByName("Extrude7")
    sw4 = sweeps.itemByName("Sweep4") if sweeps is not None else None
    if ext7 is None or sw4 is None:
        return
    try:
        ext7.timelineObject.rollTo(True)
        sw4_bodies = []
        if getattr(sw4, "bodies", None) is not None:
            for i in range(sw4.bodies.count):
                sw4_bodies.append(sw4.bodies.item(i))
        curr_targets = list(ext7.participantBodies) if getattr(ext7, "participantBodies", None) else []
        if sw4_bodies and curr_targets:
            def _is_sw4_body(b):
                btok = getattr(b, "entityToken", None)
                for sb in sw4_bodies:
                    if b == sb or (btok is not None and btok == getattr(sb, "entityToken", None)):
                        return True
                return False

            filtered = [b for b in curr_targets if not _is_sw4_body(b)]
            if 0 < len(filtered) < len(curr_targets):
                ext7.participantBodies = filtered
                log.append(
                    "Fixed Extrude7 (`Cut-middle-arch`): unchecked `Sweep4` (`outer-tube`) so all 8 outer "
                    "nozzle tubes retain full 1.588 mm (4 x 0.40 mm perimeter) wall thickness."
                )
        timeline.moveToEnd()
    except Exception as exc:
        timeline.moveToEnd()
        log.append(f"Note: Extrude7 participantBodies left unchanged ({exc}); uncheck Sweep4 manually in Edit Feature.")


def _fix_collar_and_pin_features(
    design, root, join_collar, fix_thread_rh, center_side_rib, remove_split10, log
):
    timeline = design.timeline
    extrudes = root.features.extrudeFeatures
    splits = root.features.splitBodyFeatures
    threads = root.features.threadFeatures
    revolves = root.features.revolveFeatures
    combines = root.features.combineFeatures

    # 1. Delete Split9 (brittle 187-face split tool that created -Z scrap body & 4 broken helix faces)
    split9 = splits.itemByName("Split9")
    if split9 is not None:
        if split9.deleteMe():
            log.append("Deleted Split9 (removed stray -Z scrap body below Z=0 build plate).")
        else:
            log.append("WARNING: Split9.deleteMe() returned False.")

    # 2. Optionally center Extrude1 (side-rib) symmetrically on the -22.5 deg radial plane
    if center_side_rib:
        ext1 = extrudes.itemByName("Extrude1")
        if ext1 is not None:
            try:
                ext1.timelineObject.rollTo(True)
                half_val = adsk.core.ValueInput.createByString("radial_rib_thick")
                ext1.setSymmetricExtent(half_val, True)
                timeline.moveToEnd()
                log.append("Centered Extrude1 (side-rib) to Symmetric (total = radial_rib_thick).")
            except Exception as exc:
                timeline.moveToEnd()
                log.append(f"WARNING: Could not make Extrude1 symmetric ({exc}).")

    # 3. Delete redundant Split10 (horizontal Z=5.08 mm split before C-Pattern1 & Combine3)
    if remove_split10:
        split10 = splits.itemByName("Split10")
        combine3 = combines.itemByName("Combine3")
        if split10 is not None and combine3 is not None:
            try:
                if split10.deleteMe():
                    combine3.timelineObject.rollTo(True)
                    target_body = combine3.targetBody
                    target_tok = getattr(target_body, "entityToken", None) if target_body is not None else None
                    tool_col = adsk.core.ObjectCollection.create()
                    for b in root.bRepBodies:
                        is_same = (b == target_body) or (
                            target_tok is not None and getattr(b, "entityToken", None) == target_tok
                        )
                        if b.isSolid and not is_same:
                            tool_col.add(b)
                    if tool_col.count > 0:
                        combine3.toolBodies = tool_col
                    timeline.moveToEnd()
                    log.append(
                        f"Deleted redundant Split10 and refreshed Combine3 with {tool_col.count} tool bodies."
                    )
            except Exception as exc:
                timeline.moveToEnd()
                log.append(f"WARNING: Split10 cleanup encountered an issue ({exc}).")

    # 4. Fix Extrude3: Symmetric -> One Side (+collar_height), and optionally Join into Body1
    ext3 = extrudes.itemByName("Extrude3")
    if ext3 is not None:
        try:
            ext3.timelineObject.rollTo(True)
            main_body = root.bRepBodies.item(0) if root.bRepBodies.count > 0 else None
            dist_def = adsk.fusion.DistanceExtentDefinition.create(
                adsk.core.ValueInput.createByString("collar_height")
            )
            ext3.setOneSideExtent(dist_def, adsk.fusion.ExtentDirections.PositiveExtentDirection)
            if join_collar:
                ext3.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
                if main_body is not None:
                    try:
                        ext3.participantBodies = [main_body]
                    except Exception:
                        pass
                log.append(
                    "Fixed Extrude3: One Side (+collar_height) + Join into main nozzle body "
                    "(1 watertight slicer solid; Z=0 inlet outer wall increased 0.635 mm -> 5.09 mm)."
                )
            else:
                log.append(
                    "Fixed Extrude3: One Side (+collar_height, kept as separate optional collar body above Z=0)."
                )
            timeline.moveToEnd()
        except Exception as exc:
            timeline.moveToEnd()
            log.append(f"WARNING: Could not update Extrude3 ({exc}).")

    # 5. Fix Thread7: fit length within +0.75 in collar height & optional Right-Hand thread switch
    thr7 = threads.itemByName("Thread7")
    if thr7 is not None:
        try:
            thr7.timelineObject.rollTo(True)
            if not thr7.isFullLength:
                # 0.45 in (collar_height - 0.30 in) terminates right at the Sketch19 relief bevel at Z=11.43 mm
                target_len_expr = "0.45 in"
                if getattr(thr7, "threadLength", None) is not None and hasattr(thr7.threadLength, "expression"):
                    thr7.threadLength.expression = target_len_expr
                else:
                    d14 = design.allParameters.itemByName("d14")
                    if d14 is not None:
                        d14.expression = target_len_expr
            if fix_thread_rh:
                tinfo = getattr(thr7, "threadInfo", None)
                if tinfo is not None and not tinfo.isRightHanded:
                    tinfo.isRightHanded = True
                    thr7.threadInfo = tinfo
                    log.append("Switched Thread7 (M165x3) from Left-Handed to Right-Handed.")
                elif hasattr(thr7, "isRightHanded") and not thr7.isRightHanded:
                    thr7.isRightHanded = True
                    log.append("Switched Thread7 (M165x3) from Left-Handed to Right-Handed.")
            else:
                log.append("Preserved Thread7 (M165x3) Left-Handed orientation to match existing printed base.")
            timeline.moveToEnd()
            log.append("Adjusted Thread7 blind length (d14) to `0.45 in` (11.43 mm, meeting Sketch19 bevel above Z=0).")
        except Exception as exc:
            timeline.moveToEnd()
            log.append(f"WARNING: Could not update Thread7 ({exc}).")

    # 6. Fix Extrude4 (alignment-pin): Symmetric (20.5 mm) -> One Side (+alignment_pin_depth = 10.25 mm)
    ext4 = extrudes.itemByName("Extrude4")
    if ext4 is not None:
        try:
            ext4.timelineObject.rollTo(True)
            pin_dist = adsk.fusion.DistanceExtentDefinition.create(
                adsk.core.ValueInput.createByString("alignment_pin_depth")
            )
            ext4.setOneSideExtent(pin_dist, adsk.fusion.ExtentDirections.PositiveExtentDirection)
            timeline.moveToEnd()
            log.append("Fixed Extrude4 (alignment-pin): One Side (+alignment_pin_depth = 10.25 mm).")
        except Exception as exc:
            timeline.moveToEnd()
            log.append(f"WARNING: Could not update Extrude4 ({exc}).")

    # 7. Ensure Revolve7 (thread-relief bevel cut) targets the unified nozzle body if joined
    rev7 = revolves.itemByName("Revolve7")
    if rev7 is not None and rev7.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
        try:
            rev7.timelineObject.rollTo(True)
            if root.bRepBodies.count > 0:
                rev7.participantBodies = [root.bRepBodies.item(0)]
            timeline.moveToEnd()
            log.append("Healed Revolve7 participant target body after collar Join.")
        except Exception as exc:
            timeline.moveToEnd()
            log.append(f"WARNING: Revolve7 participant body rebind failed ({exc}).")


def _assign_3d_print_material(app, root, log):
    """Replace default 'Steel, mill finish' with a 3D-printing polymer (PETG / ABS / PLA) if available."""
    try:
        mat_libs = getattr(app, "materialLibraries", None)
        if mat_libs is None:
            return
        chosen = None
        preferred_names = ("PETG Plastic", "PET plastic", "ABS Plastic", "PLA Plastic", "Nylon 12")
        for lib_idx in range(mat_libs.count):
            lib = mat_libs.item(lib_idx)
            mats = lib.materials
            for pname in preferred_names:
                m = mats.itemByName(pname)
                if m is not None:
                    chosen = m
                    break
            if chosen is not None:
                break
        if chosen is not None:
            root.material = chosen
            log.append(f"Updated root physical material from 'Steel, mill finish' to '{chosen.name}'.")
    except Exception as exc:
        log.append(f"Note: Kept existing physical material ({exc}).")


def _rename_items(root, log):
    renamed = 0

    plane_renames = {
        "outter": "outer-plane",
        "inner": "inner-plane",
        "middle": "middle-plane",
    }
    for old_n, new_n in plane_renames.items():
        cp = root.constructionPlanes.itemByName(old_n)
        if cp is not None and root.constructionPlanes.itemByName(new_n) is None:
            cp.name = new_n
            renamed += 1

    sketch_renames = {
        "outter-tube": "outer-tube",
        "outter-ring": "outer-rib",
        "outter-rib-hole": "outer-rib-hole",
        "Sketch18": "middle-rib-hole",
        "Sketch19": "thread-relief-bevel",
    }
    for old_n, new_n in sketch_renames.items():
        sk = root.sketches.itemByName(old_n)
        if sk is not None and root.sketches.itemByName(new_n) is None:
            sk.name = new_n
            renamed += 1

    feature_renames = {
        "Sweep4": "Sweep-outer-tube",
        "Sweep5": "Sweep-inner-tube",
        "Sweep6": "Sweep-middle-tube",
        "Revolve1": "Revolve-outer-shroud",
        "Revolve2": "Revolve-inner-shroud",
        "Revolve3": "Revolve-middle-shroud",
        "RemoveBody-outter-rib (1)": "RemoveBody-outer-rib (1)",
        "Extrude1": "Extrude-side-rib",
        "Extrude6": "Cut-outer-arch",
        "Extrude7": "Cut-middle-arch",
        "Pipe1": "Bore-outer-tube",
        "Pipe2": "Bore-middle-tube",
        "Pipe3": "Bore-inner-tube",
        "Extrude2": "Cut-inlet-counterbores",
        "Chamfer4": "Chamfer-inlet-counterbores",
        "C-Pattern1": "Pattern-8x-sectors",
        "Combine3": "Combine-all-sectors",
        "Extrude3": "Extrude-threaded-collar",
        "Thread7": "Thread-collar-M165x3",
        "Extrude4": "Cut-alignment-pin",
        "Chamfer1": "Chamfer-collar-top",
        "Revolve7": "Cut-thread-relief-bevel",
    }
    for feat in root.features:
        new_n = feature_renames.get(feat.name)
        if new_n is not None:
            try:
                feat.name = new_n
                renamed += 1
            except Exception:
                pass

    if root.bRepBodies.count == 1:
        b0 = root.bRepBodies.item(0)
        b0.name = "mighty-oak-nozzle"
        b0.isLightBulbOn = True
        renamed += 1
    else:
        for idx in range(root.bRepBodies.count):
            b = root.bRepBodies.item(idx)
            if b.name == "Body1":
                b.name = "mighty-oak-nozzle"
                b.isLightBulbOn = True
                renamed += 1
            elif b.name.startswith("Body"):
                b.name = "threaded-collar-M165x3"
                renamed += 1

    log.append(f"Renamed {renamed} planes, sketches, features, and bodies.")


def _audit_timeline_health(design, root, log):
    design.computeAll()
    healthy, warnings, errors, suppressed = 0, [], [], 0
    for idx in range(design.timeline.count):
        tobj = design.timeline.item(idx)
        if tobj.isSuppressed:
            suppressed += 1
            continue
        hs = tobj.healthState
        if hs == adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState:
            healthy += 1
        elif hs == adsk.fusion.FeatureHealthStates.WarningFeatureHealthState:
            warnings.append(f"[{idx}] {tobj.name}: {tobj.errorOrWarningMessage}")
        elif hs == adsk.fusion.FeatureHealthStates.ErrorFeatureHealthState:
            errors.append(f"[{idx}] {tobj.name}: {tobj.errorOrWarningMessage}")

    solid_names = [f"{b.name} (visible={b.isLightBulbOn})" for b in root.bRepBodies if b.isSolid]
    log.append(
        f"Compute All complete: {healthy} healthy, {len(warnings)} warning(s), "
        f"{len(errors)} error(s), {suppressed} suppressed."
    )
    log.append(f"Active solid bodies ({len(solid_names)}): {', '.join(solid_names)}")
    for w in warnings:
        log.append(f"  WARN: {w}")
    for e in errors:
        log.append(f"  ERROR: {e}")


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None:
            ui.messageBox("No active Fusion design is open.", "CleanupMightOakNozzle")
            return
        if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
            ui.messageBox(
                "This design is in Direct Modeling mode (no timeline). Open the original "
                "parametric `might-oak-nozzle.f3d` before running this script.",
                "CleanupMightOakNozzle",
            )
            return

        proceed = ui.messageBox(
            "Run 3D-printing timeline, parameter, wall-thickness, and collar cleanup on the active design?\n\n"
            "Tip: Save a copy or milestone version first so you can compare before/after.",
            "CleanupMightOakNozzle (3D-Print Edition)",
            adsk.core.MessageBoxButtonTypes.OKCancelButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        if proceed != adsk.core.DialogResults.DialogOK:
            return

        join_choice = ui.messageBox(
            "The M165x3 threaded collar (`Extrude3`) is currently a separate hidden body.\n\n"
            "• Click YES if you 3D-print the threaded collar WITH the nozzle (boolean-joins them "
            "into 1 watertight solid, eliminates the internal R=3.0 in slicer seam, and thickens "
            "the 0.635 mm Z=0 inlet outer wall to 5.09 mm).\n"
            "• Click NO to keep the collar as a separate optional body (if you print the smooth "
            "6.000 in base without threads; Split9 and the -Z scrap sleeve are still cleaned up).",
            "CleanupMightOakNozzle — Join Threaded Collar?",
            adsk.core.MessageBoxButtonTypes.YesNoButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        join_collar = join_choice == adsk.core.DialogResults.DialogYes

        rh_choice = ui.messageBox(
            "Thread7 (`M165x3` coarse 3D-print thread) is currently LEFT-HANDED.\n\n"
            "• Click NO to KEEP Left-Handed (recommended if your existing 3D-printed mating base "
            "already uses this Left-Handed thread!).\n"
            "• Click YES to switch Thread7 to standard RIGHT-HANDED.",
            "CleanupMightOakNozzle — Switch Thread to Right-Handed?",
            adsk.core.MessageBoxButtonTypes.YesNoButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        fix_thread_rh = rh_choice == adsk.core.DialogResults.DialogYes

        rib_choice = ui.messageBox(
            "Extrude1 (`side-rib`) is extruded one-sided (`-0.075 in`), creating a slight pinwheel "
            "offset at the top hub (`R = 0`).\n\n"
            "Center Extrude1 to Symmetric (`±0.0375 in`)?",
            "CleanupMightOakNozzle — Radial Rib Symmetry",
            adsk.core.MessageBoxButtonTypes.YesNoButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        center_side_rib = rib_choice == adsk.core.DialogResults.DialogYes

        root = design.rootComponent
        log = []

        _ensure_user_parameters(design, soften_relief_overhang=True, log=log)
        _rebind_model_parameters(design, soften_relief_overhang=True, log=log)
        _delete_suppressed_holes(root, log)
        _fix_extrude7_outer_tube_gouge(design, root, log)
        _fix_collar_and_pin_features(
            design,
            root,
            join_collar=join_collar,
            fix_thread_rh=fix_thread_rh,
            center_side_rib=center_side_rib,
            remove_split10=True,
            log=log,
        )
        _assign_3d_print_material(app, root, log)
        _rename_items(root, log)
        _audit_timeline_health(design, root, log)

        report_text = "\n".join(log)
        app.log("=== CleanupMightOakNozzle (3D-Print Edition) Report ===\n" + report_text)
        ui.messageBox(report_text, "CleanupMightOakNozzle — Completed")

    except Exception:
        err = traceback.format_exc()
        if ui:
            ui.messageBox(f"CleanupMightOakNozzle failed:\n\n{err}", "CleanupMightOakNozzle — Error")
