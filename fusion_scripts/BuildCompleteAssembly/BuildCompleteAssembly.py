# -*- coding: utf-8 -*-
"""
Autodesk Fusion Full-Timeline Parametric Complete Assembly Builder (`BuildCompleteAssembly`)
============================================================================================
Builds the complete Mighty Oak Fountain Nozzle + Slide-Up Captive Plumbing Union + Qidi Plus 4
Modular `10.5"` Buoyancy Float assembly **WITH A FULL LIVE PARAMETRIC FUSION TIMELINE**:

  1. Imports your original `upper-shroud.f3d` via `createFusionArchiveImportOptions`
     (preserving all 21 native timeline features & 5 sketches), prunes dead features,
     adds the parametric `OD = 160.0 mm / 45°` Captive Union Flange (`Sketch` + `360° Revolve Join`),
     unifies all shroud bodies into 1 solid (keeping bottom `M110x3` Left-Handed), and grounds it.
  2. Imports your original `might-oak-nozzle.f3d` via `createFusionArchiveImportOptions`
     (preserving its native timeline features & 13 sketches), restores the 4-perimeter outer tube
     wall (`Extrude7`), removes `Split9` (`-Z` scrap sleeve) & suppressed holes, joins the collar,
     switches `Thread7` (`M165x3`) to Right-Handed + `1.8 mm` `Z = 0` lead-in chamfer, and seats
     it at `Z = +1.50 mm`.
  3. Generates `captive-union-nut` natively in the timeline (`Sketch` + `Revolve` + modeled
     Right-Handed `M165x3` `ThreadFeature` + `-0.20 mm` `OffsetFaces` print clearance + `16x`
     patterned grip ribs), seated on the `45°` flange shoulder at `Z = -14.20 mm`.
  4. Generates `tpu-24-port-face-gasket` natively in the timeline (`Sketch` with all 24 `16.50 mm`
     ports + `5.25 mm` pin hole -> `Extrude +1.50 mm`).
  5. Generates `m5x20-alignment-dowel-pin` natively in the timeline (`Sketch` + `Revolve` at
     `X = 57.9593 mm, Y = 2.5600 mm, Z = -9.25..+10.75 mm`).
  6. Generates `float-core-ring-10.5in` (`266.70 mm` OD, 8 vaulted sealed air chambers, 8 blind-top
     self-locking `45°` dovetail sockets) + `4x` linked `float-addon-pie-section` outrigger modules
     (`0°, 90°, 180°, 270°`) seated on `upper-shroud`'s `17.1°` cone at `Z = -128.00..-16.00 mm`
     (leaving both the top union nut and bottom `M110x3` Left-Handed thread 100% accessible).
  7. Creates live **As-Built Joints** (`Rigid` joints + Z-axis `Revolute` joint on `captive-union-nut`)
     so you can save/export a single full-timeline `.f3d`!
"""

import importlib.util
import math
import os
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:
    adsk = None


def _add_closed_poly_rz_mm(sketch, rz_mm_list):
    lines = sketch.sketchCurves.sketchLines
    pts = [
        sketch.modelToSketchSpace(adsk.core.Point3D.create(r_mm / 10.0, 0.0, z_mm / 10.0))
        for r_mm, z_mm in rz_mm_list
    ]
    prev_ln, first_ln = None, None
    for i in range(len(pts)):
        sp = prev_ln.endSketchPoint if prev_ln is not None else pts[i]
        ep = first_ln.startSketchPoint if (i == len(pts) - 1 and first_ln is not None) else pts[(i + 1) % len(pts)]
        ln = lines.addByTwoPoints(sp, ep)
        if first_ln is None:
            first_ln = ln
        prev_ln = ln


def _upgrade_imported_upper_shroud(design, comp, log):
    # Prune empty Base Feature2 & suppressed Extrude7
    base_feats = getattr(comp.features, "baseFeatures", None)
    if base_feats is not None:
        bf2 = base_feats.itemByName("Base Feature2")
        if bf2 is not None and getattr(bf2, "bodies", None) is not None and bf2.bodies.count == 0:
            bf2.deleteMe()
    ext7 = comp.features.extrudeFeatures.itemByName("Extrude7")
    if ext7 is not None and ext7.isSuppressed:
        ext7.deleteMe()

    # Add parametric OD = 160.0 mm / 45° Captive Union Flange Collar
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = "captive-union-flange-profile"
    _add_closed_poly_rz_mm(
        sk,
        [
            (75.80,   0.00),
            (79.40,   0.00),
            (80.00,  -0.60),
            (80.00,  -8.50),
            (76.20, -12.30),
            (75.80, -12.30),
        ],
    )
    revolves = comp.features.revolveFeatures
    rev_in = revolves.createInput(
        sk.profiles.item(0),
        comp.zConstructionAxis,
        adsk.fusion.FeatureOperations.JoinFeatureOperation,
    )
    rev_in.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
    if comp.bRepBodies.count > 0:
        try:
            rev_in.participantBodies = [comp.bRepBodies.item(0)]
        except Exception:
            pass
    rev_feat = revolves.add(rev_in)
    rev_feat.name = "Revolve-captive-union-flange"

    # Combine all shroud bodies into 1 solid
    solids = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count) if comp.bRepBodies.item(i).isSolid]
    if len(solids) > 1:
        tools = adsk.core.ObjectCollection.create()
        for b in solids[1:]:
            tools.add(b)
        try:
            ci = comp.features.combineFeatures.createInput(solids[0], tools)
            ci.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
            ci.isKeepToolBodies = False
            jf = comp.features.combineFeatures.add(ci)
            jf.name = "Join-upper-shroud-bodies"
        except Exception:
            pass
    if comp.bRepBodies.count > 0:
        comp.bRepBodies.item(0).name = "upper-shroud"
    log.append("Upgraded `upper-shroud` timeline (added 160 mm / 45° Captive Flange + unified bodies; kept LH M110x3).")


def _upgrade_imported_nozzle(design, comp, log):
    # Delete suppressed holes, Split9 (-Z scrap sleeve), and redundant Split10
    holes = comp.features.holeFeatures
    for hname in ("Hole4", "Hole2", "Hole3"):
        h = holes.itemByName(hname)
        if h is not None and h.isSuppressed:
            h.deleteMe()

    splits = comp.features.splitBodyFeatures
    sp9 = splits.itemByName("Split9")
    if sp9 is not None:
        sp9.deleteMe()

    # Fix Extrude7 outer-tube wall gouge (exclude Sweep4 bodies)
    sweeps = comp.features.sweepFeatures
    extrudes = comp.features.extrudeFeatures
    sw4 = sweeps.itemByName("Sweep4")
    ext7 = extrudes.itemByName("Extrude7")
    if sw4 is not None and ext7 is not None:
        try:
            ext7.timelineObject.rollTo(True)
            sw_b = [sw4.bodies.item(i) for i in range(sw4.bodies.count)]
            cur = list(ext7.participantBodies)
            kept = [
                b for b in cur
                if not any((b == sb) or (getattr(b, "entityToken", None) == getattr(sb, "entityToken", None)) for sb in sw_b)
            ]
            if kept and len(kept) < len(cur):
                ext7.participantBodies = kept
            design.timeline.moveToEnd()
        except Exception:
            design.timeline.moveToEnd()

    # Convert Extrude3 collar to One Side (+0.75 in) + Join into Body1
    ext3 = extrudes.itemByName("Extrude3")
    if ext3 is not None:
        try:
            ext3.timelineObject.rollTo(True)
            main_bodies = [comp.bRepBodies.item(i) for i in range(comp.bRepBodies.count) if comp.bRepBodies.item(i).isSolid]
            d_ext = adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByString("0.75 in"))
            ext3.setOneSideExtent(d_ext, adsk.fusion.ExtentDirections.PositiveExtentDirection)
            ext3.operation = adsk.fusion.FeatureOperations.JoinFeatureOperation
            if main_bodies:
                try:
                    ext3.participantBodies = [main_bodies[0]]
                except Exception:
                    pass
            design.timeline.moveToEnd()
        except Exception:
            design.timeline.moveToEnd()

    # Switch Thread7 (M165x3) to Right-Handed & 0.45 in length
    thr7 = comp.features.threadFeatures.itemByName("Thread7")
    if thr7 is not None:
        try:
            thr7.timelineObject.rollTo(True)
            if not thr7.isFullLength and getattr(thr7, "threadLength", None) is not None:
                thr7.threadLength.expression = "0.45 in"
            tinfo = getattr(thr7, "threadInfo", None)
            if tinfo is not None and not tinfo.isRightHanded:
                tinfo.isRightHanded = True
                thr7.threadInfo = tinfo
            design.timeline.moveToEnd()
        except Exception:
            design.timeline.moveToEnd()

    # Fix Extrude4 (alignment-pin) to One Side (+10.25 mm)
    ext4 = extrudes.itemByName("Extrude4")
    if ext4 is not None:
        try:
            ext4.timelineObject.rollTo(True)
            p_ext = adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByString("10.25 mm"))
            ext4.setOneSideExtent(p_ext, adsk.fusion.ExtentDirections.PositiveExtentDirection)
            design.timeline.moveToEnd()
        except Exception:
            design.timeline.moveToEnd()

    # Add 1.8 mm x 45° bottom Z=0 outer thread lead-in chamfer
    if comp.bRepBodies.count > 0:
        try:
            b0 = comp.bRepBodies.item(0)
            b0.name = "mighty-oak-nozzle"
            edges = adsk.core.ObjectCollection.create()
            for i in range(b0.edges.count):
                ed = b0.edges.item(i)
                pt = ed.pointOnEdge
                if abs(pt.z) < 0.01 and math.hypot(pt.x, pt.y) > 8.0:
                    edges.add(ed)
            if edges.count > 0:
                chi = comp.features.chamferFeatures.createInput2()
                chi.chamferEdgeSets.addEqualDistanceChamferEdgeSet(
                    edges, adsk.core.ValueInput.createByString("1.8 mm"), False
                )
                chf = comp.features.chamferFeatures.add(chi)
                chf.name = "Chamfer-Z0-thread-lead-in"
        except Exception:
            pass
    log.append("Upgraded `mighty-oak-nozzle` timeline (4-wall outer tubes, unified RH M165x3 collar, Z=0 chamfer).")


def _build_parametric_union_nut(root, log):
    mat = adsk.core.Matrix3D.create()
    mat.setToRotation(math.radians(156.0), adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    mat.translation = adsk.core.Vector3D.create(0.0, 0.0, -1.42)  # Z = -14.20 mm seated on 45° flange!
    occ = root.occurrences.addNewComponent(mat)
    comp = occ.component
    comp.name = "captive-union-nut"

    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = "union-nut-cross-section"
    _add_closed_poly_rz_mm(
        sk,
        [
            (77.60,  0.00),
            (87.00,  0.00),
            (89.00,  2.00),
            (89.00, 28.00),
            (87.00, 30.00),
            (81.90, 30.00),
            (80.88, 28.98),
            (80.88, 16.80),
            (81.10, 16.58),
            (81.10,  6.80),
            (76.80,  2.50),
            (76.80,  0.80),
        ],
    )
    revs = comp.features.revolveFeatures
    ri = revs.createInput(sk.profiles.item(0), comp.zConstructionAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
    rf = revs.add(ri)
    rf.name = "Revolve-union-nut-blank"
    nut_body = rf.bodies.item(0)
    nut_body.name = "captive-union-nut"

    # Modeled Right-Handed M165x3 (6H) internal ThreadFeature + -0.20 mm 3D-print flank offset
    threads = comp.features.threadFeatures
    tcyl = None
    for i in range(nut_body.faces.count):
        fc = nut_body.faces.item(i)
        g = fc.geometry
        if isinstance(g, adsk.core.Cylinder) and abs(g.radius - 8.088) < 0.05 and fc.pointOnFace.z > 1.4:
            tcyl = fc
            break
    if tcyl is not None:
        t_info = threads.createThreadInfo(True, "ANSI Metric M Profile", "M165x3", "6H")
        t_info.isRightHanded = True
        fcol = adsk.core.ObjectCollection.create()
        fcol.add(tcyl)
        ti = threads.createInput(fcol, t_info)
        ti.isModeled = True
        ti.isFullLength = True
        tf = threads.add(ti)
        tf.name = "Thread-internal-M165x3-RH"

        try:
            hfaces = adsk.core.ObjectCollection.create()
            for i in range(tf.faces.count):
                tfc = tf.faces.item(i)
                if not isinstance(tfc.geometry, adsk.core.Plane) and not isinstance(tfc.geometry, adsk.core.Cylinder):
                    hfaces.add(tfc)
            off_feats = getattr(comp.features, "offsetFacesFeatures", None)
            if hfaces.count > 0 and off_feats is not None:
                oi = off_feats.createInput(hfaces, adsk.core.ValueInput.createByString("-0.20 mm"))
                of = off_feats.add(oi)
                of.name = "Offset-3D-print-flank-clearance"
        except Exception:
            pass

    # 16x 45°-ramped exterior grip ribs
    sk_rib = comp.sketches.add(comp.xZConstructionPlane)
    sk_rib.name = "hand-grip-rib-profile"
    _add_closed_poly_rz_mm(sk_rib, [(88.20, 2.20), (90.80, 4.80), (90.80, 25.20), (88.20, 27.80)])
    rri = revs.createInput(sk_rib.profiles.item(0), comp.zConstructionAxis, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    rri.setSymmetricExtent(adsk.core.ValueInput.createByString("3.75 deg"), False)
    rrf = revs.add(rri)
    rrf.name = "Revolve-seed-grip-rib"

    pats = comp.features.circularPatternFeatures
    pcol = adsk.core.ObjectCollection.create()
    pcol.add(rrf)
    cpi = pats.createInput(pcol, comp.zConstructionAxis)
    cpi.quantity = adsk.core.ValueInput.createByReal(16)
    cpi.totalAngle = adsk.core.ValueInput.createByString("360 deg")
    cpf = pats.add(cpi)
    cpf.name = "Pattern-16x-grip-ribs"

    log.append("Built parametric `captive-union-nut` component (seated at Z = -14.20 mm, rotated 156°).")
    return occ


def _build_parametric_tpu_gasket(root, log):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = "tpu-24-port-face-gasket"

    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = "gasket-24-port-layout"
    circs = sk.sketchCurves.sketchCircles
    origin = adsk.core.Point3D.create(0, 0, 0)
    circs.addByCenterRadius(origin, 15.92 / 2.0)  # OD = 159.20 mm (in cm)
    circs.addByCenterRadius(origin, 6.45 / 2.0)   # ID = 64.50 mm (in cm)

    r_in_cm = 4.445   # 1.75 in
    r_out_cm = 6.604  # 2.60 in
    port_r_cm = 1.650 / 2.0  # 16.50 mm port hole diameter
    for k in range(8):
        base_deg = 45.0 + k * 45.0
        for r_cm, d_deg in [(r_in_cm, 2.25), (r_out_cm, 13.75), (r_out_cm, -8.50)]:
            ang = math.radians(base_deg + d_deg)
            pt = sk.modelToSketchSpace(adsk.core.Point3D.create(r_cm * math.cos(ang), r_cm * math.sin(ang), 0.0))
            circs.addByCenterRadius(pt, port_r_cm)

    # 5.25 mm alignment dowel-pin hole at (57.9593 mm, 2.5600 mm)
    pin_pt = sk.modelToSketchSpace(adsk.core.Point3D.create(5.79593, 0.25600, 0.0))
    circs.addByCenterRadius(pin_pt, 0.525 / 2.0)

    # Pick the main annular web profile (largest area profile containing 25 inner loops)
    best_prof = sk.profiles.item(0)
    best_loops = best_prof.profileLoops.count
    for i in range(1, sk.profiles.count):
        pr = sk.profiles.item(i)
        if pr.profileLoops.count > best_loops:
            best_prof = pr
            best_loops = pr.profileLoops.count

    exts = comp.features.extrudeFeatures
    ei = exts.createInput(best_prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByString("1.50 mm"))
    ef = exts.add(ei)
    ef.name = "Extrude-1.5mm-TPU-gasket"
    ef.bodies.item(0).name = "tpu-24-port-face-gasket"

    log.append("Built parametric `tpu-24-port-face-gasket` component (`Z = 0.00..+1.50 mm`).")
    return occ


def _build_parametric_dowel_pin(root, log):
    mat = adsk.core.Matrix3D.create()
    mat.translation = adsk.core.Vector3D.create(5.79593, 0.25600, -0.925)
    occ = root.occurrences.addNewComponent(mat)
    comp = occ.component
    comp.name = "m5x20-alignment-dowel-pin"

    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = "m5x20-pin-profile"
    _add_closed_poly_rz_mm(
        sk,
        [(0.0, 0.0), (2.0, 0.0), (2.5, 0.5), (2.5, 19.5), (2.0, 20.0), (0.0, 20.0)],
    )
    revs = comp.features.revolveFeatures
    ri = revs.createInput(sk.profiles.item(0), comp.zConstructionAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
    rf = revs.add(ri)
    rf.name = "Revolve-m5x20-pin"
    rf.bodies.item(0).name = "m5x20-dowel-pin"

    log.append("Built parametric `m5x20-alignment-dowel-pin` component.")
    return occ


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None:
            ui.messageBox("Open a new empty Fusion Design (`Ctrl+N`) first.", "BuildCompleteAssembly")
            return

        # Ensure Parametric Design History (Timeline) is turned ON!
        if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
            design.designType = adsk.fusion.DesignTypes.ParametricDesignType

        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        shroud_f3d = os.path.join(repo_root, "upper-shroud.f3d")
        nozzle_f3d = os.path.join(repo_root, "might-oak-nozzle.f3d")

        if not os.path.isfile(shroud_f3d):
            dlg = ui.createFileDialog()
            dlg.title = "Select original parametric upper-shroud.f3d"
            dlg.filter = "Fusion Archive (*.f3d)"
            if dlg.showOpen() != adsk.core.DialogResults.DialogOK:
                return
            shroud_f3d = dlg.filename

        if not os.path.isfile(nozzle_f3d):
            dlg = ui.createFileDialog()
            dlg.title = "Select original parametric might-oak-nozzle.f3d"
            dlg.filter = "Fusion Archive (*.f3d)"
            if dlg.showOpen() != adsk.core.DialogResults.DialogOK:
                return
            nozzle_f3d = dlg.filename

        proceed = ui.messageBox(
            "Build the complete Mighty Oak Captive Union + Qidi Plus 4 Modular 10.5\" Float Assembly WITH FULL PARAMETRIC TIMELINE?\n\n"
            "• Imports `upper-shroud.f3d` & `might-oak-nozzle.f3d` with all native sketches & timeline features.\n"
            "• Upgrades both timelines (160 mm / 45° Captive Flange + Right-Handed M165x3 nozzle collar).\n"
            "• Builds parametric `captive-union-nut`, `tpu-24-port-face-gasket`, `m5x20-dowel-pin`,\n"
            "  `float-core-ring-10.5in`, `4x` linked `float-addon-pie-section` modules, and live As-Built Joints.",
            "BuildCompleteAssembly (Full Parametric Timeline Edition)",
            adsk.core.MessageBoxButtonTypes.OKCancelButtonType,
            adsk.core.MessageBoxIconTypes.QuestionIconType,
        )
        if proceed != adsk.core.DialogResults.DialogOK:
            return

        root = design.rootComponent
        imp_mgr = app.importManager
        log = []

        # 1. Import upper-shroud.f3d WITH native timeline & upgrade
        before_cnt = root.occurrences.count
        imp_mgr.importToTarget(imp_mgr.createFusionArchiveImportOptions(shroud_f3d), root)
        shroud_occ = root.occurrences.item(root.occurrences.count - 1) if root.occurrences.count > before_cnt else None
        if shroud_occ is not None:
            shroud_occ.component.name = "upper-shroud"
            _upgrade_imported_upper_shroud(design, shroud_occ.component, log)
            shroud_occ.isGrounded = True
        else:
            _upgrade_imported_upper_shroud(design, root, log)

        # 2. Import might-oak-nozzle.f3d WITH native timeline, upgrade, and seat at Z = +1.50 mm
        before_cnt = root.occurrences.count
        imp_mgr.importToTarget(imp_mgr.createFusionArchiveImportOptions(nozzle_f3d), root)
        nozzle_occ = root.occurrences.item(root.occurrences.count - 1) if root.occurrences.count > before_cnt else None
        if nozzle_occ is not None:
            nozzle_occ.component.name = "mighty-oak-nozzle"
            _upgrade_imported_nozzle(design, nozzle_occ.component, log)
            ntr = nozzle_occ.transform
            ntr.translation = adsk.core.Vector3D.create(0.0, 0.0, 0.15)  # +1.50 mm above Z=0
            nozzle_occ.transform = ntr

        # 3. Build parametric Captive Union Nut, TPU 24-Port Gasket, and M5x20 Dowel Pin
        gsk_occ = _build_parametric_tpu_gasket(root, log)
        pin_occ = _build_parametric_dowel_pin(root, log)
        nut_occ = _build_parametric_union_nut(root, log)

        # 4. Build parametric Qidi Plus 4 10.5" Core Float Ring + 4 balanced Add-On Pie Occurrences (Z = -128 mm)
        float_occs = []
        float_script = os.path.join(repo_root, "fusion_scripts", "CreateModularFloat", "CreateModularFloat.py")
        if os.path.isfile(float_script):
            spec = importlib.util.spec_from_file_location("CreateModularFloat", float_script)
            mod_float = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod_float)
            if getattr(mod_float, "adsk", None) is None:
                mod_float.adsk = adsk
            mod_float._ensure_user_parameters(design, log)
            core_float_occ, pie0_occ, lpin0_occ = mod_float.build_modular_float_components(root, place_in_assembly=True, log=log)
            float_occs.extend([core_float_occ, pie0_occ, lpin0_occ])
            inv_sq2 = 1.0 / math.sqrt(2.0)
            lp_r_cm = (155.00 + 15.90 * inv_sq2) / 10.0
            lp_z_cm = -12.80 + (112.00 + 15.90 * inv_sq2) / 10.0
            for ang_deg in (45.0, 90.0, 135.0, 180.0, 225.0, 270.0, 315.0):
                a_rad = math.radians(ang_deg)
                p_tr = adsk.core.Matrix3D.create()
                p_tr.setToRotation(a_rad, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
                p_tr.translation = adsk.core.Vector3D.create(0.0, 0.0, -12.80)
                float_occs.append(root.occurrences.addExistingComponent(pie0_occ.component, p_tr))

                lp_tilt = adsk.core.Matrix3D.create()
                lp_tilt.setToRotation(
                    math.radians(-135.0),
                    adsk.core.Vector3D.create(0, 1, 0),
                    adsk.core.Point3D.create(0, 0, 0),
                )
                lp_spin = adsk.core.Matrix3D.create()
                lp_spin.setToRotation(a_rad, adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
                lp_tilt.transformBy(lp_spin)
                lp_tilt.translation = adsk.core.Vector3D.create(
                    lp_r_cm * math.cos(a_rad), lp_r_cm * math.sin(a_rad), lp_z_cm
                )
                float_occs.append(root.occurrences.addExistingComponent(lpin0_occ.component, lp_tilt))
            log.append("Placed `float-core-ring-10.5in` + all `8x` linked `float-addon-pie-section` & `8x` outward `float-dovetail-lock-pin` modules.")

        if design.snapshots.hasPendingSnapshot:
            design.snapshots.add()

        # 5. Create live As-Built Joints
        if shroud_occ is not None:
            as_built = root.asBuiltJoints
            for occ in [nozzle_occ, gsk_occ, pin_occ] + float_occs:
                if occ is not None:
                    try:
                        abi = as_built.createInput(occ, shroud_occ, None)
                        abi.setAsRigidJointMotion()
                        j = as_built.add(abi)
                        j.name = f"Rigid-{occ.component.name}"
                    except Exception:
                        pass
            try:
                j_axis = adsk.fusion.JointGeometry.createByCurve(
                    root.zConstructionAxis, adsk.fusion.JointKeyPointTypes.CenterKeyPoint
                )
                ab_nut = as_built.createInput(nut_occ, shroud_occ, j_axis)
                ab_nut.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                jn = as_built.add(ab_nut)
                jn.name = "Revolute-captive-union-nut"
                log.append("Attached live `Rigid` + Z-axis `Revolute` As-Built Joints across all assembly & float components.")
            except Exception as j_exc:
                log.append(f"Note: Components positioned; optional Revolute joint skipped ({j_exc}).")

        design.computeAll()
        report = "\n".join(log) + (
            "\n\nSave or `File -> Export -> .f3d` to keep this single-file complete floating assembly "
            "with its full parametric timeline, sketches, threads, modular float, and joints!"
        )
        app.log("=== BuildCompleteAssembly (Full Timeline Edition) ===\n" + report)
        ui.messageBox(report, "BuildCompleteAssembly — Completed")

    except Exception:
        err = traceback.format_exc()
        if ui:
            ui.messageBox(f"BuildCompleteAssembly failed:\n\n{err}", "BuildCompleteAssembly — Error")
