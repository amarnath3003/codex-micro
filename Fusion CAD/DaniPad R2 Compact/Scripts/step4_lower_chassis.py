import math
import adsk.core, adsk.fusion

def pt(x_mm, y_mm, z_mm=0.0):
    return adsk.core.Point3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def vec(x_mm, y_mm, z_mm=0.0):
    return adsk.core.Vector3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def translate_occ(occ, dx_mm, dy_mm, dz_mm=0.0):
    m = occ.transform2.copy()
    t = m.translation
    t.add(vec(dx_mm, dy_mm, dz_mm))
    m.translation = t
    occ.transform2 = m

def place_center_xy(occ, tx_mm, ty_mm):
    bb = occ.boundingBox
    cx = (bb.minPoint.x + bb.maxPoint.x) * 5.0
    cy = (bb.minPoint.y + bb.maxPoint.y) * 5.0
    translate_occ(occ, tx_mm - cx, ty_mm - cy)

def add_rounded_rect(curves, x0, y0, x1, y1, r):
    lines = curves.sketchLines
    arcs = curves.sketchArcs
    p_bl = pt(x0 + r, y0)
    p_br = pt(x1 - r, y0)
    p_rb = pt(x1, y0 + r)
    p_rt = pt(x1, y1 - r)
    p_tr = pt(x1 - r, y1)
    p_tl = pt(x0 + r, y1)
    p_lt = pt(x0, y1 - r)
    p_lb = pt(x0, y0 + r)
    lines.addByTwoPoints(p_bl, p_br)
    arcs.addByCenterStartSweep(pt(x1 - r, y0 + r), p_br, math.pi / 2.0)
    lines.addByTwoPoints(p_rb, p_rt)
    arcs.addByCenterStartSweep(pt(x1 - r, y1 - r), p_rt, math.pi / 2.0)
    lines.addByTwoPoints(p_tr, p_tl)
    arcs.addByCenterStartSweep(pt(x0 + r, y1 - r), p_tl, math.pi / 2.0)
    lines.addByTwoPoints(p_lt, p_lb)
    arcs.addByCenterStartSweep(pt(x0 + r, y0 + r), p_lb, math.pi / 2.0)

def make_plane(comp, z_mm):
    pi = comp.constructionPlanes.createInput()
    pi.setByOffset(comp.xYConstructionPlane, adsk.core.ValueInput.createByReal(z_mm / 10.0))
    return comp.constructionPlanes.add(pi)

def extrude_profiles(comp, profs, dist_mm, op, target_body=None):
    ef = comp.features.extrudeFeatures
    ei = ef.createInput(profs, op)
    ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(dist_mm / 10.0))
    if target_body is not None:
        ei.participantBodies = [target_body]
    return ef.add(ei)

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    mech = root.occurrences.itemByName("DaniPad mechanical assembly:1")
    mc = mech.component

    # Read ESP32 PCB bottom & USB center
    esp = root.occurrences.itemByName("ESP32 WROOM-32 - 30-pin development board:1")
    kit = esp.childOccurrences.item(0)
    esp_pcb = [k for k in kit.childOccurrences if "PCB" in k.name][0]
    esp_pcb_bot_z = esp_pcb.boundingBox.minPoint.z * 10.0
    usb = [k for k in kit.childOccurrences if "USB" in k.name][0]
    ubb = usb.boundingBox
    usb_cx = (ubb.minPoint.x + ubb.maxPoint.x) * 5.0
    usb_cz = (ubb.minPoint.z + ubb.maxPoint.z) * 5.0

    # Read DRV board bottom Z (largest XY body inside DRV)
    drv = root.occurrences.itemByName("DRV2605L haptic driver - representative breakout:1")
    drv_bot_z = drv.boundingBox.minPoint.z * 10.0
    for k in drv.childOccurrences:
        for b in k.bRepBodies:
            bb = b.boundingBox
            if (bb.maxPoint.x - bb.minPoint.x) * 10.0 > 12.0:
                drv_bot_z = bb.minPoint.z * 10.0

    # Read mic can center
    mic = root.occurrences.itemByName("Robocraze INMP441 I2S microphone - TIFSS0259:1")
    mic_can = [b for b in mic.bRepBodies if "can" in b.name.lower()][0]
    mbb = mic_can.boundingBox
    mic_cx = (mbb.minPoint.x + mbb.maxPoint.x) * 5.0
    mic_cy = (mbb.minPoint.y + mbb.maxPoint.y) * 5.0

    # Read cassette & folding foot bboxes
    l_cas = mech.childOccurrences.itemByName("Left hinge cassette:1").boundingBox
    l_ft  = mech.childOccurrences.itemByName("Left folding foot:1").boundingBox
    r_cas = mech.childOccurrences.itemByName("Right hinge cassette:1").boundingBox
    r_ft  = mech.childOccurrences.itemByName("Right folding foot:1").boundingBox

    print(f"ESP PCB bot z={esp_pcb_bot_z:.2f}, DRV bot z={drv_bot_z:.2f}, MIC can=({mic_cx:.2f},{mic_cy:.2f})")

    occ01 = mc.occurrences.itemByName("01 Lower chassis:1")
    c01 = occ01.component
    saved_app = c01.bRepBodies.item(0).appearance
    while c01.bRepBodies.count > 0:
        c01.bRepBodies.item(0).deleteMe()

    # 1. Base outline at z=0 -> extrude +13.4 mm
    sk_base = c01.sketches.add(c01.xYConstructionPlane)
    lines = sk_base.sketchCurves.sketchLines
    arcs = sk_base.sketchCurves.sketchArcs
    lines.addByTwoPoints(pt(-91, -55), pt(72, -55))
    lines.addByTwoPoints(pt(72, -55), pt(72, 48))
    arcs.addByCenterStartSweep(pt(40, 48), pt(72, 48), math.pi)
    lines.addByTwoPoints(pt(8, 48), pt(-91, 48))
    lines.addByTwoPoints(pt(-91, 48), pt(-91, -55))
    ext_base = extrude_profiles(c01, sk_base.profiles.item(0), 13.4, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    body = ext_base.bodies.item(0)
    body.name = "Lower chassis"

    # 2. Vertical corner fillets: FL R16, FR R16, BL R14, concave(8,48) R12
    ff = c01.features.filletFeatures
    fi = ff.createInput()
    for cx, cy, rad in [(-91.0, -55.0, 16.0), (72.0, -55.0, 16.0), (-91.0, 48.0, 14.0), (8.0, 48.0, 12.0)]:
        col = adsk.core.ObjectCollection.create()
        for e in body.edges:
            bb = e.boundingBox
            ex = (bb.minPoint.x + bb.maxPoint.x) * 5.0
            ey = (bb.minPoint.y + bb.maxPoint.y) * 5.0
            ez = (bb.maxPoint.z - bb.minPoint.z) * 10.0
            if ez > 12.0 and abs(ex - cx) < 0.2 and abs(ey - cy) < 0.2:
                col.add(e)
        assert col.count == 1, f"Expected 1 vertical edge at ({cx},{cy}), got {col.count}"
        fi.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(rad / 10.0), True)
    ff.add(fi)

    # 3. Bottom outer loop fillet R2
    bot_edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        bb = e.boundingBox
        if abs(bb.minPoint.z * 10.0) < 0.05 and abs(bb.maxPoint.z * 10.0) < 0.05:
            bot_edges.add(e)
    assert bot_edges.count > 0, "No bottom edges found"
    fi_bot = ff.createInput()
    fi_bot.addConstantRadiusEdgeSet(bot_edges, adsk.core.ValueInput.createByReal(0.2), True)
    ff.add(fi_bot)

    # 4. Shell removing top face at z = 13.4, thickness 2.5 mm
    top_face = None
    for fc in body.faces:
        bb = fc.boundingBox
        if abs(bb.minPoint.z * 10.0 - 13.4) < 0.05 and abs(bb.maxPoint.z * 10.0 - 13.4) < 0.05:
            top_face = fc
            break
    assert top_face is not None, "Top face not found"
    top_col = adsk.core.ObjectCollection.create()
    top_col.add(top_face)
    sf = c01.features.shellFeatures
    si = sf.createInput(top_col, False)
    si.insideThickness = adsk.core.ValueInput.createByReal(0.25)
    sf.add(si)

    # 5. Tongue ring: project outer rim loop at z=13.4 and offset inward 2.6..3.8 mm (plus anchor 2.4..3.8 at z=12.4..13.4)
    pl_rim = make_plane(c01, 13.4)
    sk_rim = c01.sketches.add(pl_rim)
    outer_edges = []
    for e in body.edges:
        bb = e.boundingBox
        if abs(bb.minPoint.z * 10.0 - 13.4) < 0.05 and abs(bb.maxPoint.z * 10.0 - 13.4) < 0.05:
            # Outer rim edge has max X > 71.9 or min X < -90.9 or max Y > 79.9 or min Y < -54.9 somewhere along loop
            outer_edges.append(e)
    # Find the outer loop of the top rim face (largest bbox)
    rim_face = None
    for fc in body.faces:
        bb = fc.boundingBox
        if abs(bb.minPoint.z * 10.0 - 13.4) < 0.05 and abs(bb.maxPoint.z * 10.0 - 13.4) < 0.05:
            rim_face = fc
            break
    outer_loop = max(rim_face.loops, key=lambda lp: lp.boundingBox.maxPoint.x - lp.boundingBox.minPoint.x)
    proj_curves = adsk.core.ObjectCollection.create()
    for e in outer_loop.edges:
        ents = sk_rim.project(e)
        for ent in ents:
            proj_curves.add(ent)

    # Determine inward offset sign by checking a trial offset
    c_in = sk_rim.offset(proj_curves, pt(0, 0, 13.4), 0.26)
    max_x_trial = max(c.boundingBox.maxPoint.x * 10.0 for c in c_in)
    if max_x_trial > 71.0:
        for c in list(c_in):
            c.deleteMe()
        c_in = sk_rim.offset(proj_curves, pt(0, 0, 13.4), -0.26)
        c_out = sk_rim.offset(proj_curves, pt(0, 0, 13.4), -0.38)
        c_anc = sk_rim.offset(proj_curves, pt(0, 0, 13.4), -0.24)
    else:
        c_out = sk_rim.offset(proj_curves, pt(0, 0, 13.4), 0.38)
        c_anc = sk_rim.offset(proj_curves, pt(0, 0, 13.4), 0.24)

    # Find profile between c_in (2.6) and c_out (3.8), and between c_anc (2.4) and c_out (3.8)
    # Profile areas: outer-to-2.4 is strip 0..2.4; 2.4..2.6 is thin strip; 2.6..3.8 is tongue strip!
    tongue_prof = None
    anc_profs = adsk.core.ObjectCollection.create()
    for p in sk_rim.profiles:
        bb = p.boundingBox
        w = (bb.maxPoint.x - bb.minPoint.x) * 10.0
        # 2.6..3.8 ring has maxX = 72 - 2.6 = 69.4, minX = -91 + 2.6 = -88.4 -> width ~ 157.8
        # 2.4..2.6 ring has maxX = 72 - 2.4 = 69.6 -> width ~ 158.2
        if 157.5 < w < 158.0:
            tongue_prof = p
            anc_profs.add(p)
        elif 158.0 <= w < 158.4:
            anc_profs.add(p)
    assert tongue_prof is not None, "Tongue profile not found"
    extrude_profiles(c01, tongue_prof, 2.4, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)
    extrude_profiles(c01, anc_profs, -1.2, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)
    print("Tongue ring created via sketch.offset")

    # 6. Internal posts & bosses starting at z = 2.0 (inside 2.5 mm floor)
    # Case bosses D7 (z 2.0 -> 13.4)
    case_xys = [(-84.0, -40.0), (65.5, -39.0), (-84.0, 31.5), (65.5, 26.0)]
    pl_p = make_plane(c01, 2.0)

    def add_posts(xys, dia_mm, top_z_mm):
        sk = c01.sketches.add(pl_p)
        for x, y in xys:
            sk.sketchCurves.sketchCircles.addByCenterRadius(pt(x, y), dia_mm / 20.0)
        col = adsk.core.ObjectCollection.create()
        for p in sk.profiles:
            col.add(p)
        extrude_profiles(c01, col, top_z_mm - 2.0, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)

    add_posts(case_xys, 7.0, 13.4)
    add_posts([(-74.1, -38.7), (-74.1, -11.3), (-53.9, -38.7), (-53.9, -11.3)], 5.0, 11.8) # Joystick
    add_posts([(-38.44, 43.66), (-12.39, 43.67)], 5.0, esp_pcb_bot_z)                        # ESP32
    add_posts([(-84.5, 9.0), (-84.5, 24.5), (-44.5, 9.0), (-44.5, 24.5)], 5.0, 10.5)        # Carrier
    add_posts([(8.65, -22.29), (21.35, -22.29)], 5.0, drv_bot_z)                            # DRV
    add_posts([(57.0, -45.5), (57.0, 10.5)], 5.0, 18.5)                                     # Pot
    add_posts([(59.2, 28.8), (20.8, 67.2)], 4.4, 21.5)                                      # Encoder saddle
    add_posts([(-6.25, 18.0), (18.75, 18.0)], 4.0, 17.8)                                    # LED support

    # 7. Case screw through holes D3.4 (z -0.5 -> 14.0) & counterbores D6 x 3 (z -0.5 -> 3.0)
    pl_b = make_plane(c01, -0.5)
    sk_th = c01.sketches.add(pl_b)
    for x, y in case_xys:
        sk_th.sketchCurves.sketchCircles.addByCenterRadius(pt(x, y), 0.17)
    col_th = adsk.core.ObjectCollection.create()
    for p in sk_th.profiles:
        col_th.add(p)
    extrude_profiles(c01, col_th, 14.5, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    sk_cb = c01.sketches.add(pl_b)
    for x, y in case_xys:
        sk_cb.sketchCurves.sketchCircles.addByCenterRadius(pt(x, y), 0.30)
    col_cb = adsk.core.ObjectCollection.create()
    for p in sk_cb.profiles:
        col_cb.add(p)
    extrude_profiles(c01, col_cb, 3.5, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    # 8. Mic port D1.5 + Floor cutouts for cassettes/feet + Pad recesses 9.4 x 9.4 x 0.6
    sk_fl = c01.sketches.add(pl_b)
    sk_fl.sketchCurves.sketchCircles.addByCenterRadius(pt(mic_cx, mic_cy), 0.075)
    # Hinge cassette + foot cutouts (expanded 1 mm, clamp back y to 45.4 so outer back wall stays intact)
    for bb, clamp_y in [(l_cas, 45.4), (l_ft, 45.4), (r_cas, 76.0), (r_ft, 76.0)]:
        x0 = bb.minPoint.x * 10.0 - 1.0
        x1 = bb.maxPoint.x * 10.0 + 1.0
        y0 = bb.minPoint.y * 10.0 - 1.0
        y1 = min(bb.maxPoint.y * 10.0 + 1.0, clamp_y)
        sk_fl.sketchCurves.sketchLines.addTwoPointRectangle(pt(x0, y0), pt(x1, y1))
    col_fl = adsk.core.ObjectCollection.create()
    for p in sk_fl.profiles:
        col_fl.add(p)
    extrude_profiles(c01, col_fl, 3.5, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    pad_xys = [(-75.0, -46.5), (57.0, -46.5), (-35.0, 41.0), (8.0, 41.0)]
    sk_pad = c01.sketches.add(pl_b)
    for px, py in pad_xys:
        sk_pad.sketchCurves.sketchLines.addTwoPointRectangle(pt(px - 4.7, py - 4.7), pt(px + 4.7, py + 4.7))
    col_pad = adsk.core.ObjectCollection.create()
    for p in sk_pad.profiles:
        col_pad.add(p)
    extrude_profiles(c01, col_pad, 1.1, adsk.fusion.FeatureOperations.CutFeatureOperation, body)  # z -0.5 -> +0.6

    # 9. Front light guide window x +-41.2, z 4.6..11.8 through front wall (y=-56..-51.5)
    ny = c01.xZConstructionPlane.geometry.normal.y
    pi_fg = c01.constructionPlanes.createInput()
    pi_fg.setByOffset(c01.xZConstructionPlane, adsk.core.ValueInput.createByReal(-5.4 * ny))
    pl_fg = c01.constructionPlanes.add(pi_fg)
    sk_fg = c01.sketches.add(pl_fg)
    p1 = sk_fg.modelToSketchSpace(pt(-41.2, -54.0, 4.6))
    p2 = sk_fg.modelToSketchSpace(pt(41.2, -54.0, 11.8))
    sk_fg.sketchCurves.sketchLines.addTwoPointRectangle(
        adsk.core.Point3D.create(min(p1.x, p2.x), min(p1.y, p2.y), 0),
        adsk.core.Point3D.create(max(p1.x, p2.x), max(p1.y, p2.y), 0)
    )
    ef = c01.features.extrudeFeatures
    ei_fg = ef.createInput(sk_fg.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei_fg.setSymmetricExtent(adsk.core.ValueInput.createByReal(0.5), True)
    ei_fg.participantBodies = [body]
    ef.add(ei_fg)

    # 10. USB opening 12 x 7.5 R1.5 through back wall (y=44..50)
    pi_usb = c01.constructionPlanes.createInput()
    pi_usb.setByOffset(c01.xZConstructionPlane, adsk.core.ValueInput.createByReal(4.4 * ny))
    pl_usb = c01.constructionPlanes.add(pi_usb)
    sk_usb = c01.sketches.add(pl_usb)
    q1 = sk_usb.modelToSketchSpace(pt(usb_cx - 6.0, 44.0, usb_cz - 3.75))
    q2 = sk_usb.modelToSketchSpace(pt(usb_cx + 6.0, 44.0, usb_cz + 3.75))
    add_rounded_rect(sk_usb.sketchCurves, min(q1.x, q2.x)*10.0, min(q1.y, q2.y)*10.0,
                     max(q1.x, q2.x)*10.0, max(q1.y, q2.y)*10.0, 1.5)
    ei_usb = ef.createInput(sk_usb.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei_usb.setSymmetricExtent(adsk.core.ValueInput.createByReal(0.6), True)
    ei_usb.participantBodies = [body]
    ef.add(ei_usb)

    if saved_app:
        body.appearance = saved_app

    # 11. Move Elastomer pads, Case screws, M3 inserts
    for idx, (px, py) in enumerate(pad_xys, 1):
        place_center_xy(mech.childOccurrences.itemByName(f"Elastomer pad {idx}:1"), px, py)

    # Match Case screw 1:1..4 and M3 insert 1:1..4 by nearest corner: FL, BL, FR, BR
    # R1: 1=(-91,-65)->FL, 2=(-91,65)->BL, 3=(91,-65)->FR, 4=(94.5,67.5)->BR
    corner_targets = [(-84.0, -40.0), (-84.0, 31.5), (65.5, -39.0), (65.5, 26.0)]
    for i, (tx, ty) in enumerate(corner_targets, 1):
        place_center_xy(mech.childOccurrences.itemByName(f"Case screw 1:{i}"), tx, ty)
        place_center_xy(mech.childOccurrences.itemByName(f"M3 insert {i}:1"), tx, ty)

    bb = body.boundingBox
    print("01_LOWER_CHASSIS_DONE:", body.faces.count, "faces",
          f"BB=({bb.minPoint.x*10:.2f},{bb.minPoint.y*10:.2f},{bb.minPoint.z*10:.2f})-({bb.maxPoint.x*10:.2f},{bb.maxPoint.y*10:.2f},{bb.maxPoint.z*10:.2f})")
