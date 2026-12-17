# -*- coding: utf-8 -*-
"""
Autodesk Fusion Parametric Generator for the Qidi Plus 4 Modular Fountain Float
===============================================================================
Creates two native parametric components in Autodesk Fusion (optimized for 100%
support-free printing on the Qidi Plus 4 `305 x 305 x 280 mm` build volume):

  1. `float-core-ring-10.5in` (`OD = 10.50 in = 266.70 mm`, `H = 112 mm`):
     • Slides UP from the bottom of `upper-shroud` over the `M110x3` threads (`111.2 mm`
       lower slip bore) and self-centers on `upper-shroud`'s `17.1°` conical taper,
       leaving both the top `captive-union-nut` and bottom `M110x3` Left-Handed threads
       100% accessible.
     • Contains `8` independent hermetically sealed watertight lifeboat air chambers
       with `45.0°` self-supporting vaulted ceilings (`0` internal supports!).
     • Features `8x` recessed blind-top `45°` dovetail sockets around the `10.5"` perimeter
       (water buoyancy pushes add-on pies UPWARD into the solid `45°` roof stop so pies
       lock tighter underwater!) + `Ø4.4 mm` tangential locking-pin / mooring cross-holes.

  2. `float-addon-pie-section` (`45°` modular buoyancy pie, `10.5" -> 16.0"` OD):
     • Print `1` to `8` pies as needed to dial in waterline height & roll stability
       (`~79.5 x 151 x 112 mm` print footprint — fits multiple pies per Qidi Plus 4 plate).
     • Contains `2` sealed `45°-vaulted` air chambers + matching slide-up male `45°`
       dovetail tongue (`0.34 mm` 3D-print slip clearance) + aligned `Ø4.4 mm` lock-pin hole.
"""

import math
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:
    adsk = None


USER_PARAMETERS = [
    ("core_float_od", "10.5 in", "in", "Core 1-piece float outer diameter (266.70 mm; fits Qidi Plus 4 305x305 mm)"),
    ("pie_outer_dia", "16 in", "in", "Expanded outer diameter when modular 45-deg pie sections are attached (406.4 mm)"),
    ("float_height", "112 mm", "mm", "Total axial height of core float ring and add-on pie sections"),
    ("hull_wall_thick", "2.8 mm", "mm", "Watertight armored outer/inner hull wall thickness (7 perimeters @ 0.4 mm)"),
    ("pie_slot_count", "8", "", "Number of 45-deg modular pie dovetail slots around the 10.5-in circle"),
    ("dovetail_clearance", "0.34 mm", "mm", "3D-print slip clearance on modular dovetail tongue"),
]


def _ensure_user_parameters(design, log):
    ups = design.userParameters
    created = 0
    for name, expr, unit, comment in USER_PARAMETERS:
        if ups.itemByName(name) is None:
            ups.add(name, adsk.core.ValueInput.createByString(expr), unit, comment)
            created += 1
    log.append(f"Created {created} named User Parameters.")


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


def _add_closed_poly_xy_mm(sketch, xy_mm_list, z_mm=0.0):
    lines = sketch.sketchCurves.sketchLines
    pts = [
        sketch.modelToSketchSpace(adsk.core.Point3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0))
        for x_mm, y_mm in xy_mm_list
    ]
    prev_ln, first_ln = None, None
    for i in range(len(pts)):
        sp = prev_ln.endSketchPoint if prev_ln is not None else pts[i]
        ep = first_ln.startSketchPoint if (i == len(pts) - 1 and first_ln is not None) else pts[(i + 1) % len(pts)]
        ln = lines.addByTwoPoints(sp, ep)
        if first_ln is None:
            first_ln = ln
        prev_ln = ln


def build_modular_float_components(root, place_in_assembly=False, log=None):
    if log is None:
        log = []
    z_off_cm = -12.80 if place_in_assembly else 0.0

    # -------------------------------------------------------------------------
    # 1. Core 10.5-in Slide-On Float Ring Component
    # -------------------------------------------------------------------------
    c_mat = adsk.core.Matrix3D.create()
    c_mat.translation = adsk.core.Vector3D.create(0.0, 0.0, z_off_cm)
    core_occ = root.occurrences.addNewComponent(c_mat)
    c_comp = core_occ.component
    c_comp.name = "float-core-ring-10.5in"

    sk_hull = c_comp.sketches.add(c_comp.xZConstructionPlane)
    sk_hull.name = "core-float-hull-profile"
    _add_closed_poly_rz_mm(
        sk_hull,
        [
            (57.10,   0.00),
            (133.35,  0.00),
            (133.35, 109.50),
            (130.85, 112.00),
            (79.72,  112.00),
            (76.72,  109.00),
            (56.10,   42.00),
            (55.60,   40.38),
            (55.60,    1.50),
        ],
    )
    revs = c_comp.features.revolveFeatures
    ri = revs.createInput(sk_hull.profiles.item(0), c_comp.zConstructionAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
    rf_hull = revs.add(ri)
    rf_hull.name = "Revolve-10.5in-core-hull"
    core_body = rf_hull.bodies.item(0)
    core_body.name = "float-core-ring-10.5in"

    # Cut 1 seed 45°-vaulted sealed internal air chamber (±21.0° sector) + coaxial dovetail/top-pin armor boss (±10.0°)
    sk_void = c_comp.sketches.add(c_comp.xZConstructionPlane)
    sk_void.name = "core-air-chamber-vault"
    _add_closed_poly_rz_mm(
        sk_void,
        [
            (58.40,   2.80),
            (130.55,  2.80),
            (130.55, 82.50),
            (104.25, 108.80),
            (100.85, 108.80),
            (74.40,  82.35),
            (58.90,  42.00),
            (58.40,  40.38),
        ],
    )
    rvi = revs.createInput(sk_void.profiles.item(0), c_comp.zConstructionAxis, adsk.fusion.FeatureOperations.CutFeatureOperation)
    rvi.setSymmetricExtent(adsk.core.ValueInput.createByString("21.0 deg"), False)
    rvf = revs.add(rvi)
    rvf.name = "Cut-seed-vaulted-air-chamber"

    sk_boss = c_comp.sketches.add(c_comp.xZConstructionPlane)
    sk_boss.name = "dovetail-and-lock-pin-armor-boss"
    _add_closed_poly_rz_mm(
        sk_boss,
        [
            (119.50,   2.80),
            (130.60,   2.80),
            (130.60, 109.00),
            (111.00, 109.00),
            (111.00,  66.50),
            (119.50,  58.00),
        ],
    )
    rbi = revs.createInput(sk_boss.profiles.item(0), c_comp.zConstructionAxis, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    rbi.setSymmetricExtent(adsk.core.ValueInput.createByString("10.0 deg"), False)
    rbf = revs.add(rbi)
    rbf.name = "Join-dovetail-armor-boss"

    # Recessed female dovetail cut (Z = 0..88 mm + lofted 45° blind stop roof Z = 88..98 mm)
    planes = c_comp.constructionPlanes
    sk_dt0 = c_comp.sketches.add(c_comp.xYConstructionPlane)
    sk_dt0.name = "female-dovetail-base"
    _add_closed_poly_xy_mm(sk_dt0, [(123.35, -16.00), (136.00, -9.675), (136.00, 9.675), (123.35, 16.00)])

    pi88 = planes.createInput()
    pi88.setByOffset(c_comp.xYConstructionPlane, adsk.core.ValueInput.createByString("88 mm"))
    cp88 = planes.add(pi88)
    sk_dt88 = c_comp.sketches.add(cp88)
    sk_dt88.name = "female-dovetail-mid"
    _add_closed_poly_xy_mm(sk_dt88, [(123.35, -16.00), (136.00, -9.675), (136.00, 9.675), (123.35, 16.00)])

    pi98 = planes.createInput()
    pi98.setByOffset(c_comp.xYConstructionPlane, adsk.core.ValueInput.createByString("98 mm"))
    cp98 = planes.add(pi98)
    sk_dt98 = c_comp.sketches.add(cp98)
    sk_dt98.name = "female-dovetail-45deg-roof"
    _add_closed_poly_xy_mm(sk_dt98, [(133.35, -11.00), (136.00, -9.675), (136.00, 9.675), (133.35, 11.00)])

    exts = c_comp.features.extrudeFeatures
    edi = exts.createInput(sk_dt0.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    edi.setDistanceExtent(False, adsk.core.ValueInput.createByString("88 mm"))
    edf = exts.add(edi)
    edf.name = "Cut-dovetail-channel"

    lofts = c_comp.features.loftFeatures
    li = lofts.createInput(adsk.fusion.FeatureOperations.CutFeatureOperation)
    li.loftSections.add(sk_dt88.profiles.item(0))
    li.loftSections.add(sk_dt98.profiles.item(0))
    li.isSolid = True
    lf = lofts.add(li)
    lf.name = "Cut-dovetail-45deg-roof-stop"

    # Coaxial blind socket for Outward-Angled Pie-Deck 45° Locking Pin (enters pie top deck at R=155 mm, Z=112 mm,
    # angles 45° inward-downward into core ring boss so extraction trajectory points UP-AND-OUTWARD away from nozzle!)
    inv_sq2 = 1.0 / math.sqrt(2.0)
    p0_r, p0_z = 155.00 + 4.0 * inv_sq2, 112.00 + 4.0 * inv_sq2
    p1_r, p1_z = 155.00 - 54.260 * inv_sq2, 112.00 - 54.260 * inv_sq2
    nr, nz = -inv_sq2 * 2.60, inv_sq2 * 2.60

    sk_cpin = c_comp.sketches.add(c_comp.xZConstructionPlane)
    sk_cpin.name = "core-45deg-lock-pin-blind-socket"
    _add_closed_poly_rz_mm(
        sk_cpin,
        [(p0_r, p0_z), (p1_r, p1_z), (p1_r + nr, p1_z + nz), (p0_r + nr, p0_z + nz)],
    )
    c_ax_ln = sk_cpin.sketchCurves.sketchLines.item(0)
    rcpi = revs.createInput(sk_cpin.profiles.item(0), c_ax_ln, adsk.fusion.FeatureOperations.CutFeatureOperation)
    rcpi.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
    epf = revs.add(rcpi)
    epf.name = "Cut-core-45deg-lock-pin-socket"

    pats = c_comp.features.circularPatternFeatures
    pcol = adsk.core.ObjectCollection.create()
    pcol.add(rvf)
    pcol.add(rbf)
    pcol.add(edf)
    pcol.add(lf)
    pcol.add(epf)
    cpi = pats.createInput(pcol, c_comp.zConstructionAxis)
    cpi.quantity = adsk.core.ValueInput.createByReal(8)
    cpi.totalAngle = adsk.core.ValueInput.createByString("360 deg")
    cpf = pats.add(cpi)
    cpf.name = "Pattern-8x-chambers-and-dovetails"
    log.append("Built parametric `float-core-ring-10.5in` (8 sealed vaulted chambers + 8 dovetail sockets w/ blind lock-pin bores).")

    # -------------------------------------------------------------------------
    # 2. Modular 45° Add-On Pie Float Section Component
    # -------------------------------------------------------------------------
    p_mat = adsk.core.Matrix3D.create()
    p_mat.translation = adsk.core.Vector3D.create(0.0, 0.0, z_off_cm)
    pie_occ = root.occurrences.addNewComponent(p_mat)
    p_comp = pie_occ.component
    p_comp.name = "float-addon-pie-section"

    sk_pie = p_comp.sketches.add(p_comp.xZConstructionPlane)
    sk_pie.name = "addon-pie-hull-profile"
    _add_closed_poly_rz_mm(
        sk_pie,
        [
            (133.65,   0.00),
            (203.20,   0.00),
            (203.20, 109.50),
            (200.70, 112.00),
            (135.65, 112.00),
            (133.65, 110.00),
        ],
    )
    p_revs = p_comp.features.revolveFeatures
    pri = p_revs.createInput(sk_pie.profiles.item(0), p_comp.zConstructionAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    pri.setSymmetricExtent(adsk.core.ValueInput.createByString("21.8 deg"), False)
    prf = p_revs.add(pri)
    prf.name = "Revolve-45deg-pie-hull"
    prf.bodies.item(0).name = "float-addon-pie-section"

    # Male slide-up 45° dovetail tongue + 45° top stop bevel
    p_planes = p_comp.constructionPlanes
    sk_m0 = p_comp.sketches.add(p_comp.xYConstructionPlane)
    sk_m0.name = "male-dovetail-base"
    _add_closed_poly_xy_mm(sk_m0, [(123.70, -15.485), (136.20, -9.235), (136.20, 9.235), (123.70, 15.485)])

    pm87 = p_planes.createInput()
    pm87.setByOffset(p_comp.xYConstructionPlane, adsk.core.ValueInput.createByString("87.65 mm"))
    cpm87 = p_planes.add(pm87)
    sk_m87 = p_comp.sketches.add(cpm87)
    _add_closed_poly_xy_mm(sk_m87, [(123.70, -15.485), (136.20, -9.235), (136.20, 9.235), (123.70, 15.485)])

    pm97 = p_planes.createInput()
    pm97.setByOffset(p_comp.xYConstructionPlane, adsk.core.ValueInput.createByString("97.60 mm"))
    cpm97 = p_planes.add(pm97)
    sk_m97 = p_comp.sketches.add(cpm97)
    _add_closed_poly_xy_mm(sk_m97, [(133.65, -10.51), (136.20, -9.235), (136.20, 9.235), (133.65, 10.51)])

    p_exts = p_comp.features.extrudeFeatures
    mei = p_exts.createInput(sk_m0.profiles.item(0), adsk.fusion.FeatureOperations.JoinFeatureOperation)
    mei.setDistanceExtent(False, adsk.core.ValueInput.createByString("87.65 mm"))
    mef = p_exts.add(mei)
    mef.name = "Extrude-male-dovetail-tongue"

    p_lofts = p_comp.features.loftFeatures
    mli = p_lofts.createInput(adsk.fusion.FeatureOperations.JoinFeatureOperation)
    mli.loftSections.add(sk_m87.profiles.item(0))
    mli.loftSections.add(sk_m97.profiles.item(0))
    mli.isSolid = True
    mlf = p_lofts.add(mli)
    mlf.name = "Loft-male-dovetail-45deg-top"

    # Sealed 45°-vaulted internal air cell + ±2.8° central stiffening bulkhead rib armoring the 45° pin bore!
    sk_pvoid = p_comp.sketches.add(p_comp.xZConstructionPlane)
    sk_pvoid.name = "pie-vaulted-air-cell"
    _add_closed_poly_rz_mm(
        sk_pvoid,
        [
            (136.30,   2.60),
            (200.60,   2.60),
            (200.60,  78.55),
            (170.35, 108.80),
            (166.55, 108.80),
            (136.30,  78.55),
        ],
    )
    pvri = p_revs.createInput(sk_pvoid.profiles.item(0), p_comp.zConstructionAxis, adsk.fusion.FeatureOperations.CutFeatureOperation)
    pvri.setSymmetricExtent(adsk.core.ValueInput.createByString("20.8 deg"), False)
    pvrf = p_revs.add(pvri)
    pvrf.name = "Cut-pie-vaulted-air-chamber"

    prbi = p_revs.createInput(sk_pvoid.profiles.item(0), p_comp.zConstructionAxis, adsk.fusion.FeatureOperations.JoinFeatureOperation)
    prbi.setSymmetricExtent(adsk.core.ValueInput.createByString("2.8 deg"), False)
    prbf = p_revs.add(prbi)
    prbf.name = "Join-pie-center-bulkhead-rib"

    # Outward-Angled Pie-Deck 45° Drop-In Locking-Pin Through-Bore (enters pie top deck at R=155 mm, Z=112 mm)
    sk_ppin = p_comp.sketches.add(p_comp.xZConstructionPlane)
    sk_ppin.name = "pie-outward-45deg-lock-pin-bore"
    _add_closed_poly_rz_mm(
        sk_ppin,
        [(p0_r, p0_z), (p1_r, p1_z), (p1_r + nr, p1_z + nz), (p0_r + nr, p0_z + nz)],
    )
    p_ax_ln = sk_ppin.sketchCurves.sketchLines.item(0)
    rppi = p_revs.createInput(sk_ppin.profiles.item(0), p_ax_ln, adsk.fusion.FeatureOperations.CutFeatureOperation)
    rppi.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
    pepf = p_revs.add(rppi)
    pepf.name = "Cut-pie-outward-45deg-lock-pin-bore"

    # -------------------------------------------------------------------------
    # 3. 3D-Printable Outward-Angled Finger-Knob Locking Pin Component
    # -------------------------------------------------------------------------
    lp_mat = adsk.core.Matrix3D.create()
    if place_in_assembly:
        lp_mat.setToRotation(
            math.radians(-135.0),
            adsk.core.Vector3D.create(0, 1, 0),
            adsk.core.Point3D.create(0, 0, 0),
        )
        lp_mat.translation = adsk.core.Vector3D.create(
            (155.00 + 15.90 * inv_sq2) / 10.0,
            0.0,
            z_off_cm + (112.00 + 15.90 * inv_sq2) / 10.0,
        )
    else:
        lp_mat.translation = adsk.core.Vector3D.create(23.5, 0.0, 0.0)
    lpin_occ = root.occurrences.addNewComponent(lp_mat)
    lp_comp = lpin_occ.component
    lp_comp.name = "float-dovetail-lock-pin"

    sk_lp = lp_comp.sketches.add(lp_comp.xZConstructionPlane)
    sk_lp.name = "dovetail-lock-pin-profile"
    _add_closed_poly_rz_mm(
        sk_lp,
        [
            (0.00,  0.00),
            (4.70,  0.00),
            (5.50,  0.80),
            (5.50,  3.60),
            (4.30,  4.80),
            (4.30,  6.80),
            (5.50,  8.00),
            (5.50,  9.98),
            (2.38, 13.10),
            (2.38, 68.10),
            (1.58, 68.90),
            (0.00, 68.90),
        ],
    )
    lp_revs = lp_comp.features.revolveFeatures
    lpri = lp_revs.createInput(sk_lp.profiles.item(0), lp_comp.zConstructionAxis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    lpri.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
    lprf = lp_revs.add(lpri)
    lprf.name = "Revolve-outward-dovetail-lock-pin"
    lprf.bodies.item(0).name = "float-dovetail-lock-pin"

    log.append("Built parametric `float-addon-pie-section` + outward-angled `float-dovetail-lock-pin` (zero nozzle/nut interference!).")
    return core_occ, pie_occ, lpin_occ


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None:
            ui.messageBox("Open a new empty Fusion Design (`Ctrl+N`) first.", "CreateModularFloat")
            return
        if design.designType != adsk.fusion.DesignTypes.ParametricDesignType:
            design.designType = adsk.fusion.DesignTypes.ParametricDesignType

        log = []
        _ensure_user_parameters(design, log)
        build_modular_float_components(design.rootComponent, place_in_assembly=False, log=log)
        design.computeAll()

        report = "\n".join(log) + (
            "\n\nQidi Plus 4 Printing Tip (`305 x 305 x 280 mm`):\n"
            "• Print `float-core-ring-10.5in` upright on `Z = 0` in 1 piece (`266.7 x 266.7 x 112 mm`), "
            "ASA or PETG, 4–5 walls, ZERO supports!\n"
            "• Print as many `float-addon-pie-section` modules (`1–8` pies) as needed and slide them UP "
            "from the bottom into the blind-top dovetail tracks."
        )
        app.log("=== CreateModularFloat Report ===\n" + report)
        ui.messageBox(report, "CreateModularFloat — Completed")

    except Exception:
        err = traceback.format_exc()
        if ui:
            ui.messageBox(f"CreateModularFloat failed:\n\n{err}", "CreateModularFloat — Error")
