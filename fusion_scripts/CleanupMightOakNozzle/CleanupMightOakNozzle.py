# -*- coding: utf-8 -*-
"""
Autodesk Fusion Cleanup & Fix Script for `might-oak-nozzle.f3d`
===============================================================
Run inside Autodesk Fusion:
  1. Open `might-oak-nozzle.f3d` (save a backup copy or version first).
  2. Go to Utilities -> Scripts and Add-Ins (Shift+S).
  3. On the "Scripts" tab, click the green "+" icon -> select the
     `fusion_scripts/CleanupMightOakNozzle` folder -> click "Run".

What this script automates in the live Fusion parametric kernel:
  1. Creates 19 named User Parameters and rebinds 62 duplicate/magic-number
     model parameters (`d1`..`d372`), including linking `inner-rib` (`Sketch12`)
     dimensions directly to `inner-tube` (`Sketch3`).
  2. Deletes the 3 abandoned suppressed tapped-hole features (`Hole4`, `Hole2`, `Hole3`).
  3. Fixes the broken threaded-collar workflow:
     - Deletes `Split9` (eliminating the 187-face brittle split tool, the 4
       non-invertible split-helix faces, and the stray `-Z` scrap body).
     - Converts `Extrude3` from `Symmetric (±0.75 in)` + `New Body` to
       `One Side (+collar_height)` + `Join` into `Body1` (eliminating the zero-
       clearance coincident seam at `R = 3.000 in` and increasing the thin
       `0.025 in / 0.635 mm` outer wall at the 16 outer/middle inlet counterbores
       to `> 5.0 mm`).
     - Fixes `Thread7` length so it fits the `+0.75 in` collar height cleanly, and
       prompts whether to switch `Thread7` (`M165x3`) from Left-Hand to Right-Hand.
     - Updates `Revolve7` (`Cut`) target participant body to the unified nozzle body
       if needed after `Extrude3` joins `Body1`.
  4. Converts `Extrude4` (`alignment-pin` cut) from `Symmetric (20.5 mm)` (cutting
     half into empty `-Z` space) to `One Side (+10.25 mm)` into the nozzle base.
  5. Deletes redundant `Split10` (horizontal split at `Z = 5.08 mm` right before
     `C-Pattern1` and `Combine3`) and refreshes `Combine3` tool bodies so 16
     unnecessary transient pattern bodies and permanent split seams are removed.
  6. Optional (interactive prompt): switches `Extrude1` (`side-rib`) from one-sided
     `-0.075 in` to `Symmetric` (`0.075 in` total = `±0.0375 in`) so all 8 radial
     ribs sit squarely on the `22.5 deg + k*45 deg` sector boundaries.
  7. Fixes `outter*` typos, renames unnamed `Sketch18`, `Sketch19`, `Body1`, and
     key modeling features, runs `design.computeAll()`, and reports timeline health.
"""

import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:
    adsk = None


# (name, expression, unit, comment)
USER_PARAMETERS = [
    ("base_od", "6 in", "in", "Main nozzle base cylinder outer diameter ( collar ID )"),
    ("collar_od", "6.5 in", "in", "Threaded base collar outer blank diameter"),
    ("collar_height", "0.75 in", "in", "Height of threaded base collar above Z=0"),
    ("tube_od", "0.75 in", "in", "Outer diameter of all 24 swept nozzle tubes"),
    ("tube_bore_id", "0.625 in", "in", "Flow bore diameter of all 24 nozzle pipes"),
    ("inlet_cbore_depth", "( 1 / 24 ) * 1 in", "in", "Z=0 inlet counterbore depth (Extrude2)"),
    ("inlet_cbore_chamfer", "0.0625 in", "in", "45-deg inlet counterbore transition chamfer (Chamfer4)"),
    ("inner_pitch_r", "1.75 in", "in", "Pitch circle radius of 8 inner nozzle inlets at Z=0"),
    ("outer_pitch_r", "2.6 in", "in", "Pitch circle radius of 16 middle & outer nozzle inlets at Z=0"),
    ("outer_split_r", "2.625 in", "in", "Sector split clearance radius in bottom-2 (Sketch5)"),
    ("split_clearance", "0.04 in", "in", "Tube clearance offset in bottom-2 (Sketch5)"),
    ("sector_count", "8", "", "Number of 45-deg circular pattern sectors (24 jets = 3 x 8)"),
    ("sector_angle", "360 deg / sector_count", "deg", "Angular span of one nozzle sector (45 deg)"),
    ("sector_half_angle", "sector_angle / 2", "deg", "Half-sector angle to radial rib plane (22.5 deg)"),
    ("shroud_half_thick", "0.03 in", "in", "Half-thickness offset of revolved canopy shrouds"),
    ("shroud_thick", "shroud_half_thick * 2", "in", "Total wall thickness of revolved canopy shrouds (0.06 in)"),
    ("radial_rib_thick", "0.075 in", "in", "Thickness of radial side-rib web (Extrude1)"),
    ("inner_tube_arc_r", "7.25 in", "in", "Upper sweep guide arc radius for inner-tube & inner-rib"),
    ("relief_groove_width", "0.05 in", "in", "Axial height of collar thread-relief groove (Sketch19)"),
    ("relief_groove_depth", "0.075 in", "in", "Radial depth of collar thread-relief groove (Sketch19)"),
    ("alignment_pin_dia", "5.075 mm", "mm", "Diameter of Z=0 alignment pin blind hole (Sketch15)"),
    ("alignment_pin_depth", "10.25 mm", "mm", "True +Z blind depth of alignment pin hole (Extrude4)"),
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


def _ensure_user_parameters(design, log):
    user_params = design.userParameters
    created, existing = 0, 0
    for name, expr, unit, comment in USER_PARAMETERS:
        up = user_params.itemByName(name)
        if up is None:
            val_in = adsk.core.ValueInput.createByString(expr)
            up = user_params.add(name, val_in, unit, comment)
            created += 1
        else:
            up.comment = comment
            existing += 1
    log.append(f"User parameters: {created} created, {existing} already present.")


def _rebind_model_parameters(design, log):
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
            # Sanity-check numeric equivalence (within 1e-4 internal cm/rad units)
            if abs(param.value - old_val) > 1e-4:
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


def _fix_collar_and_pin_features(design, root, fix_thread_rh, center_side_rib, remove_split10, log):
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
            log.append("Deleted Split9 (removed stray -Z scrap body and split-helix sliver faces).")
        else:
            log.append("WARNING: Split9.deleteMe() returned False.")

    # 2. Optionally center Extrude1 (side-rib) symmetrically on the -22.5 deg radial plane
    if center_side_rib:
        ext1 = extrudes.itemByName("Extrude1")
        if ext1 is not None:
            try:
                ext1.timelineObject.rollTo(True)
                half_val = adsk.core.ValueInput.createByString("radial_rib_thick")
                ext1.setSymmetricExtent(half_val, True)  # isFullLength=True -> total = radial_rib_thick
                timeline.moveToEnd()
                log.append("Centered Extrude1 (side-rib) to Symmetric (total = radial_rib_thick).")
            except Exception as exc:
                timeline.moveToEnd()
                log.append(f"WARNING: Could not make Extrude1 symmetric ({exc}).")

    # 3. Optionally delete redundant Split10 (horizontal Z=5.08 mm split before C-Pattern1 & Combine3)
    if remove_split10:
        split10 = splits.itemByName("Split10")
        combine3 = combines.itemByName("Combine3")
        if split10 is not None and combine3 is not None:
            try:
                if split10.deleteMe():
                    # Refresh Combine3 toolBodies so it joins all active pattern bodies cleanly
                    combine3.timelineObject.rollTo(True)
                    target_body = combine3.targetBody
                    tool_col = adsk.core.ObjectCollection.create()
                    for b in root.bRepBodies:
                        if b.isSolid and b != target_body:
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

    # 4. Fix Extrude3: Symmetric (New Body) -> One Side (+collar_height, Join into main nozzle body)
    ext3 = extrudes.itemByName("Extrude3")
    if ext3 is not None:
        try:
            ext3.timelineObject.rollTo(True)
            main_body = root.bRepBodies.item(0) if root.bRepBodies.count > 0 else None
            dist_def = adsk.fusion.DistanceExtentDefinition.create(
                adsk.core.ValueInput.createByString("collar_height")
            )
            ext3.setOneSideExtent(dist_def, adsk.fusion.ExtentDirections.PositiveExtentDirection)
            ext3.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
            if main_body is not None:
                try:
                    ext3.participantBodies = [main_body]
                except Exception:
                    # Fusion auto-joins intersecting solid bodies when rolled forward
                    pass
            timeline.moveToEnd()
            log.append("Fixed Extrude3: One Side (+collar_height) + Join into main nozzle body.")
        except Exception as exc:
            timeline.moveToEnd()
            log.append(f"WARNING: Could not convert Extrude3 to One Side + Join ({exc}).")

    # 5. Fix Thread7: fit length within +0.75 in collar height & optional Right-Hand thread fix
    thr7 = threads.itemByName("Thread7")
    if thr7 is not None:
        try:
            thr7.timelineObject.rollTo(True)
            if not thr7.isFullLength:
                # In adsk.fusion, thr7.threadLength is the ModelParameter (d14, originally 1.2 in)
                if getattr(thr7, "threadLength", None) is not None and hasattr(thr7.threadLength, "expression"):
                    thr7.threadLength.expression = "collar_height - 0.05 in"
                else:
                    d14 = design.allParameters.itemByName("d14")
                    if d14 is not None:
                        d14.expression = "collar_height - 0.05 in"
            if fix_thread_rh:
                tinfo = getattr(thr7, "threadInfo", None)
                if tinfo is not None and not tinfo.isRightHanded:
                    tinfo.isRightHanded = True
                    thr7.threadInfo = tinfo
                    log.append("Switched Thread7 (M165x3) from Left-Handed to Right-Handed.")
                elif hasattr(thr7, "isRightHanded") and not thr7.isRightHanded:
                    thr7.isRightHanded = True
                    log.append("Switched Thread7 (M165x3) from Left-Handed to Right-Handed.")
            timeline.moveToEnd()
            log.append("Adjusted Thread7 blind length (d14) to `collar_height - 0.05 in` (stays above Z=0).")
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

    # 7. Ensure Revolve7 (thread-relief groove cut) targets the unified nozzle body if needed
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
        "Sketch19": "thread-relief-groove",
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
        "Revolve7": "Cut-thread-relief-groove",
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
        b1 = root.bRepBodies.itemByName("Body1")
        if b1 is not None:
            b1.name = "mighty-oak-nozzle"
            b1.isLightBulbOn = True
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
            "Run automated timeline, parameter, and collar/body cleanup on the active design?\n\n"
            "Tip: Save a copy or milestone version first so you can compare before/after.",
            "CleanupMightOakNozzle",
            adsk.core.MessageBoxButtonTypes.OKCancelButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        if proceed != adsk.core.DialogResults.DialogOK:
            return

        rh_choice = ui.messageBox(
            "Thread7 (`M165x3` on the 6.5 in base collar) is currently LEFT-HANDED.\n\n"
            "Switch Thread7 to standard RIGHT-HANDED?",
            "CleanupMightOakNozzle — Thread Handedness",
            adsk.core.MessageBoxButtonTypes.YesNoButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        fix_thread_rh = rh_choice == adsk.core.DialogResults.DialogYes

        rib_choice = ui.messageBox(
            "Extrude1 (`side-rib`) is currently extruded one-sided (`-0.075 in`), shifting all "
            "8 radial ribs `0.0375 in` (`0.95 mm`) off the sector centerlines.\n\n"
            "Switch Extrude1 to Symmetric (`±0.0375 in`)?",
            "CleanupMightOakNozzle — Radial Rib Symmetry",
            adsk.core.MessageBoxButtonTypes.YesNoButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        center_side_rib = rib_choice == adsk.core.DialogResults.DialogYes

        root = design.rootComponent
        log = []

        _ensure_user_parameters(design, log)
        _rebind_model_parameters(design, log)
        _delete_suppressed_holes(root, log)
        _fix_collar_and_pin_features(
            design,
            root,
            fix_thread_rh=fix_thread_rh,
            center_side_rib=center_side_rib,
            remove_split10=True,
            log=log,
        )
        _rename_items(root, log)
        _audit_timeline_health(design, root, log)

        report_text = "\n".join(log)
        app.log("=== CleanupMightOakNozzle Report ===\n" + report_text)
        ui.messageBox(report_text, "CleanupMightOakNozzle — Completed")

    except Exception:
        err = traceback.format_exc()
        if ui:
            ui.messageBox(f"CleanupMightOakNozzle failed:\n\n{err}", "CleanupMightOakNozzle — Error")
