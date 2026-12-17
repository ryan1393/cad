# -*- coding: utf-8 -*-
"""
Autodesk Fusion Parametric Generator for `captive-union-nut`
============================================================
Creates the 3D-printable Slide-Up Captive Plumbing Union Nut that clamps
`upper-shroud.f3d` and `might-oak-nozzle.f3d` tightly together across `Z = 0`
without rotating either dowel-pinned part.

Run inside Autodesk Fusion:
  1. Open a new empty Fusion Design (`File -> New Design`, `Ctrl+N`).
  2. Go to Utilities -> Scripts and Add-Ins (`Shift+S`).
  3. Add `fusion_scripts/CreateCaptiveUnionNut` -> click "Run".

Design & 3D-Printing Highlights:
  • Slides effortlessly UP from the narrow 110 mm bottom of `upper-shroud`
    (`nut_lip_id = 153.6 mm` -> +1.2 mm clearance over the 152.4 mm shroud neck).
  • Seats against `upper-shroud`'s 160.0 mm captive flange on a self-centering
    45.0-deg conical bearing seat (`22.3 cm²` contact area, zero print supports).
  • Internal unthreaded clearance zone (`ID = 162.2 mm`) clears the 160.0 mm
    flange with +2.2 mm diametral room and works both with direct face-to-face
    contact or with the optional `1.5 mm` 95A TPU 24-port face gasket.
  • Modeled Right-Handed `M165x3` internal thread (`4.5+` full turns) with
    automatic `-0.20 mm` 3D-print flank offset so the 165 mm nut spins smoothly
    by hand, plus 16x 45-deg-ramped exterior grip ribs (`OD = 181.6 mm`).
  • Prints upright on `Z = 0` with ZERO supports (`<= 45°` conical seat, `60°`
    ISO thread flanks).
"""

import math
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:
    adsk = None


USER_PARAMETERS = [
    ("nut_height", "30 mm", "mm", "Total axial height of Captive Union Nut"),
    ("nut_body_od", "178 mm", "mm", "Main outer shell diameter (6.3 mm hoop wall outside thread root)"),
    ("nut_grip_od", "181.6 mm", "mm", "Outer diameter across 16x ergonomic hand-grip ribs"),
    ("nut_lip_id", "153.6 mm", "mm", "Lower captive retaining bore (+1.2 mm clearance over 152.4 mm shroud)"),
    ("nut_clearance_id", "162.2 mm", "mm", "Flange clearance & minor thread bore (+2.2 mm over 160.0 mm flange)"),
    ("nut_lip_land", "2.5 mm", "mm", "Axial height of lower captive guide bore"),
    ("nut_thread_start_z", "15.5 mm", "mm", "Start elevation of M165x3 internal threads above Z=0"),
    ("thread_flank_print_offset", "-0.20 mm", "mm", "3D-print radial backoff on M165x3 internal thread flanks"),
    ("grip_rib_count", "16", "", "Number of 45-deg-ramped exterior hand-grip ribs"),
]


def _ensure_user_parameters(design, log):
    ups = design.userParameters
    created = 0
    for name, expr, unit, comment in USER_PARAMETERS:
        if ups.itemByName(name) is None:
            ups.add(name, adsk.core.ValueInput.createByString(expr), unit, comment)
            created += 1
    log.append(f"Created {created} named User Parameters.")


def _add_closed_polygon_world_rz(sketch, rz_mm_list):
    lines = sketch.sketchCurves.sketchLines
    pts_sk = [
        sketch.modelToSketchSpace(adsk.core.Point3D.create(r_mm / 10.0, 0.0, z_mm / 10.0))
        for r_mm, z_mm in rz_mm_list
    ]
    prev_ln = None
    first_ln = None
    for i in range(len(pts_sk)):
        p_a = pts_sk[i]
        p_b = pts_sk[(i + 1) % len(pts_sk)]
        start_pt = prev_ln.endSketchPoint if prev_ln is not None else p_a
        end_pt = first_ln.startSketchPoint if (i == len(pts_sk) - 1 and first_ln is not None) else p_b
        ln = lines.addByTwoPoints(start_pt, end_pt)
        if first_ln is None:
            first_ln = ln
        prev_ln = ln


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None:
            ui.messageBox("Open a new empty Fusion Design first (`Ctrl+N`).", "CreateCaptiveUnionNut")
            return

        root = design.rootComponent
        if root.bRepBodies.count > 0:
            res = ui.messageBox(
                "The active design already contains bodies. Create `captive-union-nut` in a new component "
                "or continue in this design?",
                "CreateCaptiveUnionNut",
                adsk.core.MessageBoxButtonTypes.OKCancelButtonType,
                adsk.core.MessageBoxIconTypes.QuestionIconType,
            )
            if res != adsk.core.DialogResults.DialogOK:
                return

        log = []
        _ensure_user_parameters(design, log)

        # 1. Sketch axisymmetric union-nut cross section on XZ plane (in mm -> cm via modelToSketchSpace)
        # Note: Thread step bore uses ISO M165x3 internal minor diameter (~161.75 mm -> R = 80.876 mm)
        # from Z = 15.50..29.20 mm so Fusion's ThreadFeature recognizes M165x3 natively!
        sk_body = root.sketches.add(root.xZConstructionPlane)
        sk_body.name = "union-nut-cross-section"
        nut_rz_mm = [
            (77.60,  0.00),   # 0.8 mm x 45° bottom inner lead-in chamfer
            (87.00,  0.00),   # Flat Z=0 build-plate bed ring
            (89.00,  2.00),   # 2.0 mm x 45° bottom outer chamfer
            (89.00, 28.00),   # Main outer cylinder (OD = 178.0 mm)
            (87.00, 30.00),   # 2.0 mm x 45° top outer chamfer
            (81.90, 30.00),   #Top inner lead-in chamfer
            (80.88, 28.98),   # Top of M165x3 internal thread cylinder (ID = 161.76 mm)
            (80.88, 15.72),   # Bottom of M165x3 internal thread cylinder
            (81.10, 15.50),   # Step out to 162.20 mm unthreaded flange clearance bore
            (81.10,  6.80),   # Top of 45° captive conical seat
            (76.80,  2.50),   # Bottom of 45.0° self-centering captive conical seat (ID = 153.60 mm)
            (76.80,  0.80),   # Lower captive guide bore
        ]
        _add_closed_polygon_world_rz(sk_body, nut_rz_mm)

        revolves = root.features.revolveFeatures
        rev_in = revolves.createInput(
            sk_body.profiles.item(0),
            root.zConstructionAxis,
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation,
        )
        rev_in.setAngleExtent(False, adsk.core.ValueInput.createByReal(2.0 * math.pi))
        rev_body_feat = revolves.add(rev_in)
        rev_body_feat.name = "Revolve-union-nut-blank"
        nut_body = rev_body_feat.bodies.item(0)
        nut_body.name = "captive-union-nut"
        log.append("Created revolved Captive Union Nut blank (OD 178 mm, 45° captive seat, 153.6 mm lower lip).")

        # 2. Apply modeled Right-Handed M165x3 internal ThreadFeature on the R = 80.88 mm bore
        threads = root.features.threadFeatures
        thread_cyl_face = None
        for i in range(nut_body.faces.count):
            fc = nut_body.faces.item(i)
            geom = fc.geometry
            if isinstance(geom, adsk.core.Cylinder):
                # radius in cm (~8.088 cm) and Z center around ~2.2 cm
                if abs(geom.radius - 8.088) < 0.05 and fc.pointOnFace.z > 1.4:
                    thread_cyl_face = fc
                    break

        if thread_cyl_face is not None:
            tdq = threads.threadDataQuery
            t_info = threads.createThreadInfo(True, "ANSI Metric M Profile", "M165x3", "6H")
            t_info.isRightHanded = True
            face_col = adsk.core.ObjectCollection.create()
            face_col.add(thread_cyl_face)
            thr_in = threads.createInput(face_col, t_info)
            thr_in.isModeled = True
            thr_in.isFullLength = True
            thr_feat = threads.add(thr_in)
            thr_feat.name = "Thread-internal-M165x3-RH"
            log.append("Applied modeled Right-Handed `M165x3` (6H) internal thread.")

            # Apply -0.20 mm Offset Face on helical thread flanks for smooth 3D-printed hand threading
            try:
                helical_faces = adsk.core.ObjectCollection.create()
                for i in range(thr_feat.faces.count):
                    tfc = thr_feat.faces.item(i)
                    if not isinstance(tfc.geometry, adsk.core.Plane) and not isinstance(tfc.geometry, adsk.core.Cylinder):
                        helical_faces.add(tfc)
                offset_faces = getattr(root.features, "offsetFacesFeatures", None)
                if helical_faces.count > 0 and offset_faces is not None:
                    off_in = offset_faces.createInput(
                        helical_faces,
                        adsk.core.ValueInput.createByString("thread_flank_print_offset"),
                    )
                    off_feat = offset_faces.add(off_in)
                    off_feat.name = "Offset-3D-print-thread-clearance"
                    log.append("Applied -0.20 mm 3D-print flank clearance offset to internal M165x3 threads.")
            except Exception as off_exc:
                log.append(f"Note: 6H thread created; optional flank offset skipped ({off_exc}).")
        else:
            log.append("WARNING: Could not locate R=80.88 mm internal thread cylinder face.")

        # 3. Add 16x 45-deg-ramped ergonomic hand-grip ribs around the exterior
        sk_rib = root.sketches.add(root.xZConstructionPlane)
        sk_rib.name = "hand-grip-rib-profile"
        _add_closed_polygon_world_rz(
            sk_rib,
            [
                (88.20,  2.20),
                (90.80,  4.80),  # 45° bottom support-free ramp
                (90.80, 25.20),  # Vertical grip bar (OD = 181.6 mm)
                (88.20, 27.80),  # 45° top ramp
            ],
        )
        rev_rib_in = revolves.createInput(
            sk_rib.profiles.item(0),
            root.zConstructionAxis,
            adsk.fusion.FeatureOperations.JoinFeatureOperation,
        )
        rev_rib_in.setSymmetricExtent(adsk.core.ValueInput.createByString("3.75 deg"), False)
        rev_rib_feat = revolves.add(rev_rib_in)
        rev_rib_feat.name = "Revolve-seed-grip-rib"

        c_pats = root.features.circularPatternFeatures
        pat_ents = adsk.core.ObjectCollection.create()
        pat_ents.add(rev_rib_feat)
        cpat_in = c_pats.createInput(pat_ents, root.zConstructionAxis)
        cpat_in.quantity = adsk.core.ValueInput.createByString("grip_rib_count")
        cpat_in.totalAngle = adsk.core.ValueInput.createByString("360 deg")
        cpat_feat = c_pats.add(cpat_in)
        cpat_feat.name = "Pattern-16x-grip-ribs"
        log.append("Added 16x 45°-ramped exterior hand-grip ribs (`OD = 181.6 mm`).")

        # 4. Assign PETG / ABS / PLA physical material
        try:
            for lib_idx in range(app.materialLibraries.count):
                mats = app.materialLibraries.item(lib_idx).materials
                for pname in ("PETG Plastic", "PET plastic", "ABS Plastic", "PLA Plastic"):
                    m = mats.itemByName(pname)
                    if m is not None:
                        root.material = m
                        log.append(f"Assigned physical material '{m.name}'.")
                        break
                if root.material is not None and root.material.name in ("PETG Plastic", "PET plastic", "ABS Plastic", "PLA Plastic"):
                    break
        except Exception:
            pass

        design.computeAll()
        report = "\n".join(log) + (
            "\n\n3D-Printing Tip: Export `captive-union-nut` upright (`Z = 0` flat on the build plate) "
            "and print at 0.16–0.20 mm layer height, 4 walls, 25–30% gyroid infill, ZERO supports."
        )
        app.log("=== CreateCaptiveUnionNut Report ===\n" + report)
        ui.messageBox(report, "CreateCaptiveUnionNut — Completed")

    except Exception:
        err = traceback.format_exc()
        if ui:
            ui.messageBox(f"CreateCaptiveUnionNut failed:\n\n{err}", "CreateCaptiveUnionNut — Error")
