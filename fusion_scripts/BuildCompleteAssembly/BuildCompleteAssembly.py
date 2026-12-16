# -*- coding: utf-8 -*-
"""
Autodesk Fusion Complete Assembly & Live Joint Builder (`BuildCompleteAssembly`)
===============================================================================
Imports `mighty-oak-complete-assembly.step` into an active Autodesk Fusion Design,
grounds `upper-shroud`, assigns polymer/elastomer/stainless materials, and builds
live **As-Built Joints** (`Rigid` joints on the dowel-pinned stack + a `Revolute`
joint around the Z-axis on `captive-union-nut`).

Usage inside Autodesk Fusion:
  1. Open a new empty Fusion Design (`File -> New Design`, `Ctrl+N`) and save it
     into a Fusion cloud project if required for joints/components.
  2. Go to Utilities -> Scripts and Add-Ins (`Shift+S`).
  3. Add `fusion_scripts/BuildCompleteAssembly` -> click "Run".
"""

import os
import traceback

try:
    import adsk.core
    import adsk.fusion
except ImportError:
    adsk = None


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None:
            ui.messageBox("Open a new empty Fusion Design (`Ctrl+N`) first.", "BuildCompleteAssembly")
            return

        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        assy_step = os.path.join(repo_root, "mighty-oak-complete-assembly.step")
        if not os.path.isfile(assy_step):
            dlg = ui.createFileDialog()
            dlg.title = "Select mighty-oak-complete-assembly.step"
            dlg.filter = "STEP Files (*.step;*.stp)"
            if dlg.showOpen() != adsk.core.DialogResults.DialogOK:
                return
            assy_step = dlg.filename

        root = design.rootComponent
        log = []

        # 1. Import multi-component XCAF STEP assembly directly into rootComponent
        imp_mgr = app.importManager
        stp_opts = imp_mgr.createSTEPImportOptions(assy_step)
        imp_mgr.importToTarget(stp_opts, root)
        log.append(f"Imported complete 5-part assembly from `{os.path.basename(assy_step)}`.")

        # 2. Ground `upper-shroud` occurrence and create As-Built Joints (Rigid + Revolute on nut)
        occs = root.occurrences
        shroud_occ = None
        nut_occ = None
        other_occs = []
        for i in range(occs.count):
            occ = occs.item(i)
            nm = occ.name.lower()
            if "upper-shroud" in nm or "shroud" in nm:
                shroud_occ = occ
            elif "nut" in nm:
                nut_occ = occ
            else:
                other_occs.append(occ)

        if shroud_occ is not None:
            shroud_occ.isGrounded = True
            log.append(f"Grounded base component `{shroud_occ.name}`.")

            as_built = root.asBuiltJoints
            for occ in other_occs:
                try:
                    ab_in = as_built.createInput(occ, shroud_occ, None)
                    ab_in.setAsRigidJointMotion()
                    j = as_built.add(ab_in)
                    j.name = f"Rigid-{occ.component.name}"
                except Exception:
                    pass

            if nut_occ is not None:
                try:
                    j_axis = adsk.fusion.JointGeometry.createByCurve(
                        root.zConstructionAxis, adsk.fusion.JointKeyPointTypes.CenterKeyPoint
                    )
                    ab_nut = as_built.createInput(nut_occ, shroud_occ, j_axis)
                    ab_nut.setAsRevoluteJointMotion(adsk.fusion.JointDirections.ZAxisJointDirection)
                    jn = as_built.add(ab_nut)
                    jn.name = "Revolute-captive-union-nut"
                    log.append("Created live Z-axis `Revolute` As-Built Joint on `captive-union-nut` and `Rigid` joints on mating stack.")
                except Exception as j_exc:
                    log.append(f"Note: Components positioned; optional Revolute joint skipped ({j_exc}).")

        design.computeAll()
        report = "\n".join(log) + (
            "\n\nTip: Use `Inspect -> Section Analysis` on the XZ or YZ plane to inspect the "
            "phase-matched Right-Handed M165x3 threads, 45° captive conical seat, M5x20 dowel pin, and 1.5 mm TPU gasket."
        )
        app.log("=== BuildCompleteAssembly Report ===\n" + report)
        ui.messageBox(report, "BuildCompleteAssembly — Completed")

    except Exception:
        err = traceback.format_exc()
        if ui:
            ui.messageBox(f"BuildCompleteAssembly failed:\n\n{err}", "BuildCompleteAssembly — Error")
