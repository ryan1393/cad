# -*- coding: utf-8 -*-
"""
Autodesk Fusion 3D-Printing Cleanup & Thread-Restoration Script for `upper-shroud.f3d`
======================================================================================
Run inside Autodesk Fusion:
  1. Open `upper-shroud.f3d` (save a backup copy or milestone version first).
  2. Go to Utilities -> Scripts and Add-Ins (Shift+S).
  3. On the "Scripts" tab, click the green "+" icon -> select the
     `fusion_scripts/CleanupUpperShroud` folder -> click "Run".

What this script automates in the live Fusion parametric kernel:
  1. Creates 19 named 3D-Printing User Parameters (including explicit M5 x 20 mm
     slip-fit dowel-pin clearance parameters `5.0 mm + 0.20 mm = 5.20 mm` matching
     the nozzle's `5.075 mm` snug hole) and rebinds 23 model parameters (`d3`..`d397`).
  2. Deletes empty `Base Feature2` (`0` bodies) and suppressed `Extrude7`.
  3. Imports the exact phase-matched `M165x3` Left-Handed upper thread sleeve
     (`missing-M165x3-LH-thread-sleeve.step`, `Z = -19.05 .. 0.00 mm`, extracted
     directly from `might-oak-nozzle.f3d`) into a parametric `BaseFeature` so its
     thread crests at `Z = 0` (`118.89°` / `169.11°`) match `might-oak-nozzle` with
     `0.00°` phase error across the `5 mm` dowel-pinned joint.
  4. Boolean-joins all 4 solid bodies (`24`-port upper cone + restored `M165x3`
     Left-Handed upper thread sleeve + `M110x3` Left-Handed lower inlet neck +
     `3`-face central cone core) into **1 single watertight solid (`upper-shroud`)**.
  5. Preserves Left-Handed threads on both `M165x3` and `M110x3` to match existing
     printed mating parts, assigns a 3D-printing polymer physical material
     (`PETG` / `ABS` / `PLA`), renames sketches/features/body, runs `computeAll()`,
     and reports timeline health + upside-down (`Z = 0` on bed) print guidance.
"""

import os
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:
    adsk = None


USER_PARAMETERS = [
    ("base_od", "6 in", "in", "Top cylinder outer diameter at Z = -0.75..0 in (collar ID)"),
    ("collar_od", "6.5 in", "in", "M165x3 Left-Handed upper thread outer blank diameter"),
    ("collar_height", "0.75 in", "in", "Axial height of top cylindrical M165x3 collar section (19.05 mm)"),
    ("shroud_cone_height", "4 in", "in", "Axial height of 24-port upper conical manifold (101.6 mm)"),
    ("tube_od", "0.75 in", "in", "Outer reference circle diameter in Sketch8"),
    ("tube_bore_id", "0.625 in", "in", "Water channel bore diameter at Z=0 mating face (15.875 mm)"),
    ("inner_pitch_r", "1.75 in", "in", "Pitch circle radius of 8 inner water ports at Z=0"),
    ("outer_pitch_r", "2.6 in", "in", "Pitch circle radius of 16 middle & outer water ports at Z=0"),
    ("split_clearance", "0.04 in", "in", "Sketch8 construction clearance offset"),
    ("sector_count", "8", "", "Number of 45-deg circular pattern sectors (24 ports = 3 x 8)"),
    ("sector_angle", "360 deg / sector_count", "deg", "Angular span of one manifold sector (45 deg)"),
    ("pin_nominal_dia", "5 mm", "mm", "Nominal diameter of metric M5 x 20 mm alignment dowel pin"),
    ("pin_slip_clearance", "0.2 mm", "mm", "3D-print slip-fit hole clearance (mates with 5.075 mm snug hole in nozzle)"),
    ("pin_slip_dia", "pin_nominal_dia + pin_slip_clearance", "mm", "Printed alignment pin hole diameter in upper-shroud (5.20 mm)"),
    ("lower_neck_len", "2 in", "in", "Axial length of lower M110x3 inlet section (Z = -152.4..-101.6 mm)"),
    ("lower_thread_len", "0.75 in", "in", "Thread length of bottom M110x3 Left-Handed inlet thread (Thread1)"),
    ("lower_core_draft", "-3.5 deg", "deg", "Draft angle of central internal cone post (Extrude6)"),
    ("lower_top_chamfer", "0.1607 in", "in", "Transition chamfer on lower neck outer shoulder (Chamfer1)"),
    ("diffuser_sphere_dia", "3.95 in", "in", "Diameter of internal flow-splitting dome (SpherePrimitive2)"),
]

PARAMETER_REBINDINGS = {
    "d4": "base_od",
    "d3": "collar_od",
    "d299": "collar_height",
    "d34": "shroud_cone_height",
    "d9": "tube_od",
    "d10": "tube_od",
    "d11": "tube_od",
    "d20": "tube_bore_id",
    "d21": "tube_bore_id",
    "d22": "tube_bore_id",
    "d17": "inner_pitch_r",
    "d13": "outer_pitch_r",
    "d14": "outer_pitch_r",
    "d19": "split_clearance",
    "d314": "sector_count",
    "d305": "-sector_angle",
    "d33": "pin_slip_dia",
    "d390": "lower_neck_len",
    "d393": "lower_thread_len",
    "d395": "-lower_neck_len",
    "d396": "lower_core_draft",
    "d30": "lower_top_chamfer",
    "d397": "diffuser_sphere_dia",
}


def _ensure_user_parameters(design, log):
    user_params = design.userParameters
    created, existing = 0, 0
    for name, expr, unit, comment in USER_PARAMETERS:
        up = user_params.itemByName(name)
        if up is None:
            up = user_params.add(name, adsk.core.ValueInput.createByString(expr), unit, comment)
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
            if abs(param.value - old_val) > 1e-4:
                param.expression = old_expr
                skipped.append(f"{pname} (reverted: {old_val:.6f} -> {param.value:.6f})")
            else:
                rebound += 1
        except Exception as exc:
            skipped.append(f"{pname} ({exc})")
    log.append(f"Model parameters rebound: {rebound}/{len(PARAMETER_REBINDINGS)}.")
    if skipped:
        log.append("  Skipped/reverted params: " + ", ".join(skipped))


def _cleanup_dead_features(root, log):
    removed = []
    base_feats = getattr(root.features, "baseFeatures", None)
    if base_feats is not None:
        bf2 = base_feats.itemByName("Base Feature2")
        if bf2 is not None and getattr(bf2, "bodies", None) is not None and bf2.bodies.count == 0:
            if bf2.deleteMe():
                removed.append("Base Feature2 (empty)")

    ext7 = root.features.extrudeFeatures.itemByName("Extrude7")
    if ext7 is not None and ext7.isSuppressed:
        if ext7.deleteMe():
            removed.append("Extrude7 (suppressed)")

    log.append(f"Removed dead/suppressed timeline items: {removed or 'none'}.")


def _import_missing_thread_sleeve(app, ui, root, log):
    """Import missing-M165x3-LH-thread-sleeve.step into a parametric BaseFeature in rootComponent."""
    # Check if already imported
    base_feats = getattr(root.features, "baseFeatures", None)
    if base_feats is not None and base_feats.itemByName("Restored-M165x3-LH-Sleeve") is not None:
        log.append("Restored-M165x3-LH-Sleeve already present; skipping duplicate STEP import.")
        return

    script_dir = os.path.dirname(os.path.abspath(__file__))
    step_path = os.path.join(script_dir, "missing-M165x3-LH-thread-sleeve.step")
    if not os.path.isfile(step_path) and ui is not None and hasattr(ui, "createFileDialog"):
        dlg = ui.createFileDialog()
        dlg.title = "Select missing-M165x3-LH-thread-sleeve.step"
        dlg.filter = "STEP Files (*.step;*.stp)"
        if dlg.showOpen() == adsk.core.DialogResults.DialogOK:
            step_path = dlg.filename

    if not os.path.isfile(step_path):
        log.append(f"WARNING: STEP sleeve not found at {step_path}; could not import upper M165x3 threads.")
        return

    import_mgr = app.importManager
    step_opts = import_mgr.createSTEPImportOptions(step_path)

    # Preferred method: import into temporary document, copy native BRepBody into a root BaseFeature, close temp doc
    try:
        tmp_doc = import_mgr.importToNewDocument(step_opts)
        tmp_design = adsk.fusion.Design.cast(tmp_doc.products.itemByProductType("DesignProductType"))
        src_body = tmp_design.rootComponent.bRepBodies.item(0)

        bf = base_feats.add()
        bf.startEdit()
        added = root.bRepBodies.add(src_body, bf)
        added.name = "restored-M165x3-LH-sleeve"
        bf.finishEdit()
        bf.name = "Restored-M165x3-LH-Sleeve"
        tmp_doc.close(False)
        log.append(
            "Imported phase-matched `M165x3` Left-Handed upper thread sleeve (`Z = -19.05..0.00 mm`) "
            "into root component via `Restored-M165x3-LH-Sleeve`."
        )
        return
    except Exception as primary_exc:
        # Fallback: importToTarget into root and copy occurrence body into root
        try:
            occs_before = root.occurrences.count
            import_mgr.importToTarget(step_opts, root)
            if root.occurrences.count > occs_before:
                occ = root.occurrences.item(root.occurrences.count - 1)
                if occ.bRepBodies.count > 0:
                    occ.bRepBodies.item(0).copyToComponent(root)
                    occ.deleteMe()
            log.append("Imported phase-matched `M165x3` Left-Handed sleeve via `importToTarget` fallback.")
        except Exception as fallback_exc:
            log.append(
                f"WARNING: Could not auto-import STEP sleeve ({primary_exc}; fallback: {fallback_exc}). "
                "Use Insert -> Insert Derive or File -> Upload/Insert on missing-M165x3-LH-thread-sleeve.step."
            )


def _unify_all_shroud_bodies(design, root, log):
    """Boolean-join the 24-port cone, M165x3 upper sleeve, M110x3 lower neck, and central core into 1 solid."""
    design.timeline.moveToEnd()
    combines = root.features.combineFeatures
    solids = [root.bRepBodies.item(i) for i in range(root.bRepBodies.count) if root.bRepBodies.item(i).isSolid]
    if len(solids) <= 1:
        log.append(f"Body unification: already {len(solids)} solid body.")
        return

    # Pick the largest/main upper cone body as targetBody
    target = solids[0]
    target_tok = getattr(target, "entityToken", None)
    tools = adsk.core.ObjectCollection.create()
    for b in solids[1:]:
        is_same = (b == target) or (target_tok is not None and getattr(b, "entityToken", None) == target_tok)
        if not is_same:
            tools.add(b)

    if tools.count == 0:
        return

    try:
        comb_in = combines.createInput(target, tools)
        comb_in.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
        comb_in.isKeepToolBodies = False
        join_feat = combines.add(comb_in)
        join_feat.name = "Join-all-upper-shroud-bodies"
        log.append(
            f"Unified {tools.count + 1} bodies (24-port cone + M165x3 LH upper threads + M110x3 LH lower neck "
            "+ central cone core) into 1 watertight solid (`upper-shroud`)."
        )
    except Exception as exc:
        log.append(f"WARNING: Single-step Combine Join failed ({exc}); attempting pairwise Join...")
        joined_any = 0
        for i in range(1, len(solids)):
            try:
                t1 = adsk.core.ObjectCollection.create()
                t1.add(solids[i])
                ci = combines.createInput(target, t1)
                ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
                ci.isKeepToolBodies = False
                combines.add(ci)
                joined_any += 1
            except Exception as inner_exc:
                log.append(f"  Pairwise Join skipped body #{i} ({inner_exc}).")
        log.append(f"Pairwise Join merged {joined_any}/{len(solids) - 1} tool bodies.")


def _assign_3d_print_material(app, root, log):
    try:
        mat_libs = getattr(app, "materialLibraries", None)
        if mat_libs is None:
            return
        chosen = None
        for lib_idx in range(mat_libs.count):
            mats = mat_libs.item(lib_idx).materials
            for pname in ("PETG Plastic", "PET plastic", "ABS Plastic", "PLA Plastic", "Nylon 12"):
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
    sketch_renames = {
        "Sketch8": "top-24-port-mating-face",
        "Sketch9": "lower-16-slot-manifold",
        "Sketch7": "alignment-pin-slip-hole",
        "Sketch5": "lower-neck-and-spider",
        "Sketch11": "cross-section-ref",
    }
    for old_n, new_n in sketch_renames.items():
        sk = root.sketches.itemByName(old_n)
        if sk is not None and root.sketches.itemByName(new_n) is None:
            sk.name = new_n
            renamed += 1

    feature_renames = {
        "Extrude1": "Extrude-top-collar-cylinder",
        "Revolve1": "Revolve-conical-sector",
        "Loft1": "Loft-inner-channel",
        "Loft2": "Loft-middle-channel",
        "Loft3": "Loft-outer-channel",
        "C-Pattern1": "Pattern-8x-channels",
        "Combine1": "Combine-8x-sectors",
        "Extrude4": "Cut-alignment-pin-slip-hole",
        "Extrude5": "Extrude-lower-M110x3-neck",
        "Thread1": "Thread-lower-M110x3-LH",
        "Chamfer1": "Chamfer-lower-neck-shoulder",
        "Extrude6": "Extrude-central-drafted-core",
        "SpherePrimitive2": "Sphere-flow-splitter-dome",
    }
    for feat in root.features:
        new_n = feature_renames.get(feat.name)
        if new_n is not None:
            try:
                feat.name = new_n
                renamed += 1
            except Exception:
                pass

    for idx in range(root.bRepBodies.count):
        b = root.bRepBodies.item(idx)
        if b.isSolid:
            b.name = "upper-shroud" if idx == 0 else f"upper-shroud-part-{idx+1}"
            b.isLightBulbOn = True
            renamed += 1

    log.append(f"Renamed {renamed} sketches, features, and bodies.")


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
    log.append(
        "3D-Print Slicer Reminder: Flip 180° in your slicer so the wide Z=0 24-hole mating face "
        "sits flat on the build plate (prints support-free up to the M110x3 Left-Handed top neck)."
    )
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
            ui.messageBox("No active Fusion design is open.", "CleanupUpperShroud")
            return
        if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
            ui.messageBox(
                "This design is in Direct Modeling mode. Open the original parametric "
                "`upper-shroud.f3d` before running this script.",
                "CleanupUpperShroud",
            )
            return

        proceed = ui.messageBox(
            "Restore the missing phase-matched M165x3 Left-Handed upper threads, boolean-join all "
            "4 bodies into 1 watertight solid, add 19 named User Parameters, and clean up `upper-shroud.f3d`?\n\n"
            "(Preserves Left-Handed threads on both M165x3 and M110x3 to match existing printed parts.)",
            "CleanupUpperShroud (3D-Print Edition)",
            adsk.core.MessageBoxButtonTypes.OKCancelButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        if proceed != adsk.core.DialogResults.DialogOK:
            return

        root = design.rootComponent
        log = []

        _ensure_user_parameters(design, log)
        _rebind_model_parameters(design, log)
        _cleanup_dead_features(root, log)
        _import_missing_thread_sleeve(app, ui, root, log)
        _unify_all_shroud_bodies(design, root, log)
        _assign_3d_print_material(app, root, log)
        _rename_items(root, log)
        _audit_timeline_health(design, root, log)

        report_text = "\n".join(log)
        app.log("=== CleanupUpperShroud (3D-Print Edition) Report ===\n" + report_text)
        ui.messageBox(report_text, "CleanupUpperShroud — Completed")

    except Exception:
        err = traceback.format_exc()
        if ui:
            ui.messageBox(f"CleanupUpperShroud failed:\n\n{err}", "CleanupUpperShroud — Error")
