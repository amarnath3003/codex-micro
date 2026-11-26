import math
import adsk.core, adsk.fusion

def pt(x_mm, y_mm, z_mm=0.0):
    return adsk.core.Point3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def add_rounded_rect(curves, x0, y0, x1, y1, r):
    # CCW rounded rectangle in mm (converted to cm)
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

def add_pill_x(curves, cx, cy, length, width):
    # Horizontal pill (obround): total length along X, width along Y
    r = width / 2.0
    dx = (length - width) / 2.0
    lines = curves.sketchLines
    arcs = curves.sketchArcs
    p_bl = pt(cx - dx, cy - r)
    p_br = pt(cx + dx, cy - r)
    p_tr = pt(cx + dx, cy + r)
    p_tl = pt(cx - dx, cy + r)
    lines.addByTwoPoints(p_bl, p_br)
    arcs.addByCenterStartSweep(pt(cx + dx, cy), p_br, math.pi)
    lines.addByTwoPoints(p_tr, p_tl)
    arcs.addByCenterStartSweep(pt(cx - dx, cy), p_tl, math.pi)

def add_pill_y(curves, cx, cy, width, length):
    # Vertical pill (obround): width along X, total length along Y
    r = width / 2.0
    dy = (length - width) / 2.0
    lines = curves.sketchLines
    arcs = curves.sketchArcs
    p_lb = pt(cx - r, cy - dy)
    p_rb = pt(cx + r, cy - dy)
    p_rt = pt(cx + r, cy + dy)
    p_lt = pt(cx - r, cy + dy)
    arcs.addByCenterStartSweep(pt(cx, cy - dy), p_lb, math.pi)
    lines.addByTwoPoints(p_rb, p_rt)
    arcs.addByCenterStartSweep(pt(cx, cy + dy), p_rt, math.pi)
    lines.addByTwoPoints(p_lt, p_lb)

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

    # Read actual USB connector bbox
    esp = root.occurrences.itemByName("ESP32 WROOM-32 - 30-pin development board:1")
    kit = esp.childOccurrences.item(0)
    usb = [k for k in kit.childOccurrences if "USB" in k.name][0]
    ubb = usb.boundingBox
    usb_cx = (ubb.minPoint.x + ubb.maxPoint.x) * 5.0
    usb_cz = (ubb.minPoint.z + ubb.maxPoint.z) * 5.0
    print(f"USB center: x={usb_cx:.2f}, z={usb_cz:.2f}")

    occ02 = mc.occurrences.itemByName("02 Sculpted upper shell:1")
    c02 = occ02.component
    saved_app = c02.bRepBodies.item(0).appearance
    while c02.bRepBodies.count > 0:
        c02.bRepBodies.item(0).deleteMe()

    # 1. Base outline at z = 13.4 -> extrude +16.6 to z = 30.0
    pl_base = make_plane(c02, 13.4)
    sk_base = c02.sketches.add(pl_base)
    curves = sk_base.sketchCurves
    lines = curves.sketchLines
    arcs = curves.sketchArcs
    lines.addByTwoPoints(pt(-91, -55), pt(72, -55))
    lines.addByTwoPoints(pt(72, -55), pt(72, 48))
    arcs.addByCenterStartSweep(pt(40, 48), pt(72, 48), math.pi)
    lines.addByTwoPoints(pt(8, 48), pt(-91, 48))
    lines.addByTwoPoints(pt(-91, 48), pt(-91, -55))

    ext_base = extrude_profiles(c02, sk_base.profiles.item(0), 16.6, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    body = ext_base.bodies.item(0)
    body.name = "Sculpted upper shell"

    # 2. Vertical corner fillets: FL(-91,-55) R16, FR(72,-55) R16, BL(-91,48) R14, concave(8,48) R12
    corners = [(-91.0, -55.0, 16.0), (72.0, -55.0, 16.0), (-91.0, 48.0, 14.0), (8.0, 48.0, 12.0)]
    ff = c02.features.filletFeatures
    fi = ff.createInput()
    for cx, cy, rad in corners:
        col = adsk.core.ObjectCollection.create()
        for e in body.edges:
            bb = e.boundingBox
            ex = (bb.minPoint.x + bb.maxPoint.x) * 5.0
            ey = (bb.minPoint.y + bb.maxPoint.y) * 5.0
            ez = (bb.maxPoint.z - bb.minPoint.z) * 10.0
            if ez > 15.0 and abs(ex - cx) < 0.2 and abs(ey - cy) < 0.2:
                col.add(e)
        assert col.count == 1, f"Expected 1 vertical edge at ({cx},{cy}), got {col.count}"
        fi.addConstantRadiusEdgeSet(col, adsk.core.ValueInput.createByReal(rad / 10.0), True)
    ff.add(fi)

    # 3. Top outer loop fillet R6
    top_edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        bb = e.boundingBox
        if abs(bb.minPoint.z * 10.0 - 30.0) < 0.05 and abs(bb.maxPoint.z * 10.0 - 30.0) < 0.05:
            top_edges.add(e)
    assert top_edges.count > 0, "No top edges found"
    fi_top = ff.createInput()
    fi_top.addConstantRadiusEdgeSet(top_edges, adsk.core.ValueInput.createByReal(0.6), True)
    ff.add(fi_top)

    # 4. Shell removing bottom face at z = 13.4, thickness 2.5 mm
    bot_faces = adsk.core.ObjectCollection.create()
    for fc in body.faces:
        bb = fc.boundingBox
        if abs(bb.minPoint.z * 10.0 - 13.4) < 0.05 and abs(bb.maxPoint.z * 10.0 - 13.4) < 0.05:
            bot_faces.add(fc)
    assert bot_faces.count == 1, f"Expected 1 bottom face, got {bot_faces.count}"
    sf = c02.features.shellFeatures
    si = sf.createInput(bot_faces, False)
    si.insideThickness = adsk.core.ValueInput.createByReal(0.25)
    sf.add(si)

    # 5. Deck through-cuts (from z=26.5 -> +4.5 to z=31.0): display, key tray, joystick, knob, slider slot
    pl_cut = make_plane(c02, 26.5)
    sk_cut = c02.sketches.add(pl_cut)
    c_cut = sk_cut.sketchCurves
    c_cut.sketchCircles.addByCenterRadius(pt(-64, 18), 1.83)           # Display D36.6
    add_rounded_rect(c_cut, -40.6, -46.5, 40.6, -3.5, 4.0)             # Key tray
    c_cut.sketchCircles.addByCenterRadius(pt(-64, -25), 1.70)          # Joystick D34
    c_cut.sketchCircles.addByCenterRadius(pt(40, 48), 2.62)            # Knob D52.4
    add_pill_y(c_cut, 57.0, -17.5, 3.0, 53.0)                          # Slider slot x57, y -44..9

    profs_cut = adsk.core.ObjectCollection.create()
    for p in sk_cut.profiles:
        profs_cut.add(p)
    extrude_profiles(c02, profs_cut, 4.5, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    # 6. Top edge treatments: Key tray top fillet R1, Joystick top chamfer 2 mm
    kt_edges = adsk.core.ObjectCollection.create()
    joy_edges = adsk.core.ObjectCollection.create()
    for e in body.edges:
        bb = e.boundingBox
        if abs(bb.minPoint.z * 10.0 - 30.0) < 0.05 and abs(bb.maxPoint.z * 10.0 - 30.0) < 0.05:
            cx = (bb.minPoint.x + bb.maxPoint.x) * 5.0
            cy = (bb.minPoint.y + bb.maxPoint.y) * 5.0
            if -41.0 <= cx <= 41.0 and -47.0 <= cy <= -3.0:
                kt_edges.add(e)
            elif -82.0 <= cx <= -46.0 and -43.0 <= cy <= -7.0:
                joy_edges.add(e)
    assert kt_edges.count >= 4, f"Key tray top edges: {kt_edges.count}"
    assert joy_edges.count >= 1, f"Joystick top edges: {joy_edges.count}"

    fi_kt = ff.createInput()
    fi_kt.addConstantRadiusEdgeSet(kt_edges, adsk.core.ValueInput.createByReal(0.1), True)
    ff.add(fi_kt)

    cf = c02.features.chamferFeatures
    ci = cf.createInput2()
    ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(joy_edges, adsk.core.ValueInput.createByReal(0.2), True)
    cf.add(ci)

    # 7. Five lens openings (9.7 x 6.8, z 26.9 -> 31.0)
    pl_lens = make_plane(c02, 26.9)
    sk_lens = c02.sketches.add(pl_lens)
    for lx in [-25.0, -12.5, 0.0, 12.5, 25.0]:
        add_pill_x(sk_lens.sketchCurves, lx, 18.0, 9.7, 6.8)
    profs_lens = adsk.core.ObjectCollection.create()
    for p in sk_lens.profiles:
        profs_lens.add(p)
    extrude_profiles(c02, profs_lens, 4.1, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    # 8. Slider track recess (obround x 52.5..61.5, y -47.5..12.5, z 29.2->31.0) + 5 ticks (z 29.6->31.0)
    pl_rec = make_plane(c02, 29.2)
    sk_rec = c02.sketches.add(pl_rec)
    add_pill_y(sk_rec.sketchCurves, 57.0, -17.5, 9.0, 60.0)
    extrude_profiles(c02, sk_rec.profiles.item(0), 1.8, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    pl_tick = make_plane(c02, 29.6)
    sk_tick = c02.sketches.add(pl_tick)
    for i in range(5):
        ty = -40.0 + i * (45.0 / 4.0)
        sk_tick.sketchCurves.sketchLines.addTwoPointRectangle(pt(63.0, ty - 0.3), pt(67.0, ty + 0.3))
    profs_tick = adsk.core.ObjectCollection.create()
    for p in sk_tick.profiles:
        profs_tick.add(p)
    extrude_profiles(c02, profs_tick, 1.4, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    # 9. Light comb: block x -31.05..31.05, y 13.4..22.6, z 19.4->27.6 (join), then 5 cells 8.9x6.0 z 19.3->26.9 (cut)
    pl_comb = make_plane(c02, 27.6)
    sk_comb = c02.sketches.add(pl_comb)
    sk_comb.sketchCurves.sketchLines.addTwoPointRectangle(pt(-31.05, 13.4), pt(31.05, 22.6))
    extrude_profiles(c02, sk_comb.profiles.item(0), -8.2, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)

    pl_cells = make_plane(c02, 19.3)
    sk_cells = c02.sketches.add(pl_cells)
    for lx in [-25.0, -12.5, 0.0, 12.5, 25.0]:
        add_pill_x(sk_cells.sketchCurves, lx, 18.0, 8.9, 6.0)
    profs_cells = adsk.core.ObjectCollection.create()
    for p in sk_cells.profiles:
        profs_cells.add(p)
    extrude_profiles(c02, profs_cells, 7.6, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    # 10. Key tray skirt wall (2.0 thick around opening, z 24.4..27.6)
    pl_sk = make_plane(c02, 27.6)
    sk_sk = c02.sketches.add(pl_sk)
    add_rounded_rect(sk_sk.sketchCurves, -42.6, -48.5, 42.6, -1.5, 6.0)
    add_rounded_rect(sk_sk.sketchCurves, -40.6, -46.5, 40.6, -3.5, 4.0)
    # Pick the ring profile (larger area or the one containing point (-41.5, -25))
    ring_prof = None
    for p in sk_sk.profiles:
        bb = p.boundingBox
        if abs((bb.maxPoint.x - bb.minPoint.x) * 10.0 - 85.2) < 0.2:
            ring_prof = p
            break
    assert ring_prof is not None, "Skirt ring profile not found"
    extrude_profiles(c02, ring_prof, -3.2, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)

    # 11. Hanging bosses from deck underside
    # Case bosses D7 from z=28.0 down to z=13.4 (-14.6)
    pl_cb = make_plane(c02, 28.0)
    sk_cb = c02.sketches.add(pl_cb)
    case_xys = [(-84.0, -40.0), (65.5, -39.0), (-84.0, 31.5), (65.5, 26.0)]
    for bx, by in case_xys:
        sk_cb.sketchCurves.sketchCircles.addByCenterRadius(pt(bx, by), 0.35)
    profs_cb = adsk.core.ObjectCollection.create()
    for p in sk_cb.profiles:
        profs_cb.add(p)
    extrude_profiles(c02, profs_cb, -14.6, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)

    # Insert holes D4.0 x 5 from z=13.4 up to z=18.4 (+5.0)
    pl_ins = make_plane(c02, 13.4)
    sk_ins = c02.sketches.add(pl_ins)
    for bx, by in case_xys:
        sk_ins.sketchCurves.sketchCircles.addByCenterRadius(pt(bx, by), 0.20)
    profs_ins = adsk.core.ObjectCollection.create()
    for p in sk_ins.profiles:
        profs_ins.add(p)
    extrude_profiles(c02, profs_ins, 5.0, adsk.fusion.FeatureOperations.CutFeatureOperation, body)

    # Plate bosses D5 from z=27.6 down to z=24.3 (-3.3)
    pl_pb = make_plane(c02, 27.6)
    sk_pb = c02.sketches.add(pl_pb)
    for bx, by in [(-44.0, -49.0), (44.0, -49.0), (-44.0, -1.5), (44.0, -1.5)]:
        sk_pb.sketchCurves.sketchCircles.addByCenterRadius(pt(bx, by), 0.25)
    profs_pb = adsk.core.ObjectCollection.create()
    for p in sk_pb.profiles:
        profs_pb.add(p)
    extrude_profiles(c02, profs_pb, -3.3, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)

    # Cradle bosses D5 from z=27.6 down to z=25.9 (-1.7)
    pl_crb = make_plane(c02, 27.6)
    sk_crb = c02.sketches.add(pl_crb)
    for bx, by in [(-49.0, 39.0), (-79.0, -3.0)]:
        sk_crb.sketchCurves.sketchCircles.addByCenterRadius(pt(bx, by), 0.25)
    profs_crb = adsk.core.ObjectCollection.create()
    for p in sk_crb.profiles:
        profs_crb.add(p)
    extrude_profiles(c02, profs_crb, -1.7, adsk.fusion.FeatureOperations.JoinFeatureOperation, body)

    # 12. USB opening 12 x 7.5 R1.5 through back wall (y=44..50)
    ny = c02.xZConstructionPlane.geometry.normal.y
    pi_usb = c02.constructionPlanes.createInput()
    pi_usb.setByOffset(c02.xZConstructionPlane, adsk.core.ValueInput.createByReal(4.4 * ny))
    pl_usb = c02.constructionPlanes.add(pi_usb)
    sk_usb = c02.sketches.add(pl_usb)
    # Note: on xZ plane offset by -4.4 cm -> world y = +4.4 cm. Let's check sketch coordinate axes via modelToSketchSpace!
    p1 = sk_usb.modelToSketchSpace(pt(usb_cx - 6.0, 44.0, usb_cz - 3.75))
    p2 = sk_usb.modelToSketchSpace(pt(usb_cx + 6.0, 44.0, usb_cz + 3.75))
    sx0, sx1 = min(p1.x, p2.x) * 10.0, max(p1.x, p2.x) * 10.0
    sy0, sy1 = min(p1.y, p2.y) * 10.0, max(p1.y, p2.y) * 10.0
    add_rounded_rect(sk_usb.sketchCurves, sx0, sy0, sx1, sy1, 1.5)
    # Extrude cut both sides or check direction to hit y=44..50
    ef = c02.features.extrudeFeatures
    ei_usb = ef.createInput(sk_usb.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei_usb.setSymmetricExtent(adsk.core.ValueInput.createByReal(0.6), True)
    ei_usb.participantBodies = [body]
    ef.add(ei_usb)

    if saved_app:
        body.appearance = saved_app

    bb = body.boundingBox
    print("02_UPPER_SHELL_DONE:", body.faces.count, "faces",
          f"BB=({bb.minPoint.x*10:.2f},{bb.minPoint.y*10:.2f},{bb.minPoint.z*10:.2f})-({bb.maxPoint.x*10:.2f},{bb.maxPoint.y*10:.2f},{bb.maxPoint.z*10:.2f})")
