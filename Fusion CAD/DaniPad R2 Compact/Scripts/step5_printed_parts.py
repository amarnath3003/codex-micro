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

def place_center_xy(occ, tx_mm, ty_mm, dz_mm=0.0):
    bb = occ.boundingBox
    cx = (bb.minPoint.x + bb.maxPoint.x) * 5.0
    cy = (bb.minPoint.y + bb.maxPoint.y) * 5.0
    translate_occ(occ, tx_mm - cx, ty_mm - cy, dz_mm)

def cyl_temp(tbm, cx, cy, z0, z1, dia):
    r = dia / 20.0
    return tbm.createCylinderOrCone(pt(cx, cy, z0), r, pt(cx, cy, z1), r)

def annulus_temp(tbm, cx, cy, z0, z1, od, id_):
    outer = cyl_temp(tbm, cx, cy, z0, z1, od)
    inner = cyl_temp(tbm, cx, cy, z0 - 0.5, z1 + 0.5, id_)
    tbm.booleanOperation(outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return outer

def box_temp(tbm, x0, y0, z0, x1, y1, z1):
    obb = adsk.core.OrientedBoundingBox3D.create(
        pt((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0),
        adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0),
        (x1 - x0) / 10.0, (y1 - y0) / 10.0, (z1 - z0) / 10.0,
    )
    return tbm.createBox(obb)

def ear_bar_temp(tbm, cx, cy, ex, ey, r_start, z0, z1, width=6.0):
    dx, dy = ex - cx, ey - cy
    dist = math.hypot(dx, dy)
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux
    sx, sy = cx + ux * r_start, cy + uy * r_start
    bar_len = dist - r_start
    mx, my = (sx + ex) / 2.0, (sy + ey) / 2.0
    obb = adsk.core.OrientedBoundingBox3D.create(
        pt(mx, my, (z0 + z1) / 2.0),
        adsk.core.Vector3D.create(ux, uy, 0),
        adsk.core.Vector3D.create(px, py, 0),
        bar_len / 10.0, width / 10.0, (z1 - z0) / 10.0,
    )
    bar = tbm.createBox(obb)
    pad = cyl_temp(tbm, ex, ey, z0, z1, width)
    tbm.booleanOperation(bar, pad, adsk.fusion.BooleanTypes.UnionBooleanType)
    return bar

def add_rounded_rect(curves, x0, y0, x1, y1, r):
    lines = curves.sketchLines
    arcs = curves.sketchArcs
    p_bl = pt(x0 + r, y0); p_br = pt(x1 - r, y0)
    p_rb = pt(x1, y0 + r); p_rt = pt(x1, y1 - r)
    p_tr = pt(x1 - r, y1); p_tl = pt(x0 + r, y1)
    p_lt = pt(x0, y1 - r); p_lb = pt(x0, y0 + r)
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

def clear_bodies(comp):
    app_saved = comp.bRepBodies.item(0).appearance if comp.bRepBodies.count > 0 else None
    while comp.bRepBodies.count > 0:
        comp.bRepBodies.item(0).deleteMe()
    return app_saved

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    mech = root.occurrences.itemByName("DaniPad mechanical assembly:1")
    mc = mech.component
    tbm = adsk.fusion.TemporaryBRepManager.get()

    white_app = mc.occurrences.itemByName("02 Sculpted upper shell:1").component.bRepBodies.item(0).appearance

    # 1. 03 Removable MX switch plate (white appearance)
    c03 = mc.occurrences.itemByName("03 Removable MX switch plate:1").component
    clear_bodies(c03)
    sw_centers = []
    for i in range(1, 9):
        sw = root.occurrences.itemByName(f"MX-style plate mount switch:{i}")
        bb = sw.boundingBox
        sw_centers.append(((bb.minPoint.x + bb.maxPoint.x) * 5.0, (bb.minPoint.y + bb.maxPoint.y) * 5.0))

    pl03 = make_plane(c03, 22.8)
    sk03 = c03.sketches.add(pl03)
    add_rounded_rect(sk03.sketchCurves, -46.5, -51.5, 46.5, 1.5, 4.0)
    for sx, sy in sw_centers:
        sk03.sketchCurves.sketchLines.addTwoPointRectangle(pt(sx - 7.0, sy - 7.0), pt(sx + 7.0, sy + 7.0))
    plate_holes = [(-44.0, -49.0), (-44.0, -1.5), (44.0, -49.0), (44.0, -1.5)]
    for hx, hy in plate_holes:
        sk03.sketchCurves.sketchCircles.addByCenterRadius(pt(hx, hy), 0.11)
    # Pick outer plate profile (largest bounding box)
    outer_p03 = max(sk03.profiles, key=lambda p: (p.boundingBox.maxPoint.x - p.boundingBox.minPoint.x) * (p.boundingBox.maxPoint.y - p.boundingBox.minPoint.y))
    ef03 = c03.features.extrudeFeatures
    ei03 = ef03.createInput(outer_p03, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei03.setDistanceExtent(False, adsk.core.ValueInput.createByReal(0.15))
    b03 = ef03.add(ei03).bodies.item(0)
    b03.name = "Removable MX switch plate"
    if white_app:
        b03.appearance = white_app
    for i, (hx, hy) in enumerate(plate_holes, 1):
        place_center_xy(mech.childOccurrences.itemByName(f"MX plate screw 1:{i}"), hx, hy)

    # 2. 04 LCD retaining cradle
    c04 = mc.occurrences.itemByName("04 LCD retaining cradle:1").component
    app04 = clear_bodies(c04)
    tb04 = annulus_temp(tbm, -64.0, 18.0, 24.1, 25.9, 40.0, 28.0)
    for hx, hy in [(-49.0, 39.0), (-79.0, -3.0)]:
        ear = ear_bar_temp(tbm, -64.0, 18.0, hx, hy, 16.0, 24.1, 25.9, 6.0)
        tbm.booleanOperation(tb04, ear, adsk.fusion.BooleanTypes.UnionBooleanType)
    for hx, hy in [(-49.0, 39.0), (-79.0, -3.0)]:
        hole = cyl_temp(tbm, hx, hy, 23.5, 26.5, 2.4)
        tbm.booleanOperation(tb04, hole, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    slot = box_temp(tbm, -75.0, -5.0, 23.5, -53.0, 3.0, 26.5)
    tbm.booleanOperation(tb04, slot, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    b04 = c04.bRepBodies.add(tb04)
    b04.name = "LCD retaining cradle"
    if app04:
        b04.appearance = app04
    place_center_xy(mech.childOccurrences.itemByName("LCD cradle screw 1:1"), -79.0, -3.0)
    place_center_xy(mech.childOccurrences.itemByName("LCD cradle screw 1:2"), -49.0, 39.0)

    # 3. 07 Opal encoder halo
    c07 = mc.occurrences.itemByName("07 Opal encoder halo:1").component
    app07 = clear_bodies(c07)
    tb07 = annulus_temp(tbm, 40.0, 48.0, 27.4, 30.2, 52.0, 38.0)
    flange = annulus_temp(tbm, 40.0, 48.0, 26.4, 27.4, 56.0, 50.0)
    tbm.booleanOperation(tb07, flange, adsk.fusion.BooleanTypes.UnionBooleanType)
    b07 = c07.bRepBodies.add(tb07)
    b07.name = "Opal encoder halo"
    if app07:
        b07.appearance = app07

    # 4. 06 Encoder and halo saddle
    c06 = mc.occurrences.itemByName("06 Encoder and halo saddle:1").component
    app06 = clear_bodies(c06)
    tb06 = annulus_temp(tbm, 40.0, 48.0, 21.5, 23.9, 44.0, 7.4)
    enc_holes = [(59.2, 28.8), (20.8, 67.2)]
    for hx, hy in enc_holes:
        ear = ear_bar_temp(tbm, 40.0, 48.0, hx, hy, 18.0, 21.5, 23.9, 6.0)
        tbm.booleanOperation(tb06, ear, adsk.fusion.BooleanTypes.UnionBooleanType)
    for hx, hy in enc_holes:
        hole = cyl_temp(tbm, hx, hy, 21.0, 24.5, 2.4)
        tbm.booleanOperation(tb06, hole, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    for deg in [90.0, 210.0, 330.0]:
        rad = math.radians(deg)
        px = 40.0 + 21.0 * math.cos(rad)
        py = 48.0 + 21.0 * math.sin(rad)
        pad = cyl_temp(tbm, px, py, 23.8, 24.1, 4.0)
        tbm.booleanOperation(tb06, pad, adsk.fusion.BooleanTypes.UnionBooleanType)
    # 6x4 wire notch at r=20, angle 250 deg
    n_rad = math.radians(250.0)
    ux, uy = math.cos(n_rad), math.sin(n_rad)
    tx, ty = -uy, ux
    nx, ny = 40.0 + 20.5 * ux, 48.0 + 20.5 * uy
    notch_obb = adsk.core.OrientedBoundingBox3D.create(
        pt(nx, ny, 22.7),
        adsk.core.Vector3D.create(ux, uy, 0),
        adsk.core.Vector3D.create(tx, ty, 0),
        0.5, 0.6, 0.4,  # 5 mm radial (r 18..23, cuts outer rim 22 cleanly to 18) x 6 mm tangential
    )
    tbm.booleanOperation(tb06, tbm.createBox(notch_obb), adsk.fusion.BooleanTypes.DifferenceBooleanType)
    b06 = c06.bRepBodies.add(tb06)
    b06.name = "Encoder and halo saddle"
    if app06:
        b06.appearance = app06
    for i, (hx, hy) in enumerate(enc_holes, 1):
        es = mech.childOccurrences.itemByName(f"Encoder bridge screw 1:{i}")
        place_center_xy(es, hx, hy, 25.9 - es.boundingBox.maxPoint.z * 10.0)

    # 5. 12 Hand wiring carrier (reset proxy transform to identity, then build at world coords)
    occ12_proxy = mech.childOccurrences.itemByName("12 Hand wiring carrier:1")
    occ12_proxy.transform2 = adsk.core.Matrix3D.create()
    c12 = occ12_proxy.component
    app12 = clear_bodies(c12)
    tb12 = box_temp(tbm, -87.5, 6.0, 10.5, -41.5, 27.5, 12.1)
    car_holes = [(-84.5, 9.0), (-44.5, 9.0), (-84.5, 24.5), (-44.5, 24.5)]
    for hx, hy in car_holes:
        hole = cyl_temp(tbm, hx, hy, 10.0, 12.6, 2.4)
        tbm.booleanOperation(tb12, hole, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    b12 = c12.bRepBodies.add(tb12)
    b12.name = "Hand wiring carrier"
    if app12:
        b12.appearance = app12
    for i, (hx, hy) in enumerate(car_holes, 1):
        place_center_xy(mech.childOccurrences.itemByName(f"Lacing carrier screw 1:{i}"), hx, hy, 4.5)

    for n in ["03 Removable MX switch plate:1", "04 LCD retaining cradle:1",
              "06 Encoder and halo saddle:1", "07 Opal encoder halo:1", "12 Hand wiring carrier:1"]:
        bb = mech.childOccurrences.itemByName(n).boundingBox
        print(f"WORLD {n:32s}: ({bb.minPoint.x*10:.2f},{bb.minPoint.y*10:.2f},{bb.minPoint.z*10:.2f})-({bb.maxPoint.x*10:.2f},{bb.maxPoint.y*10:.2f},{bb.maxPoint.z*10:.2f})")
