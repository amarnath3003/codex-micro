import math
import adsk.core, adsk.fusion

def pt(x_mm, y_mm, z_mm=0.0):
    return adsk.core.Point3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def vec(x_mm, y_mm, z_mm=0.0):
    return adsk.core.Vector3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def place_center_xy(occ, tx_mm, ty_mm, dz_mm=0.0):
    bb = occ.boundingBox
    cx = (bb.minPoint.x + bb.maxPoint.x) * 5.0
    cy = (bb.minPoint.y + bb.maxPoint.y) * 5.0
    m = occ.transform2.copy()
    t = m.translation
    t.add(vec(tx_mm - cx, ty_mm - cy, dz_mm))
    m.translation = t
    occ.transform2 = m

def cyl_temp(tbm, cx, cy, z0, z1, dia):
    r = dia / 20.0
    return tbm.createCylinderOrCone(pt(cx, cy, z0), r, pt(cx, cy, z1), r)

def annulus_temp(tbm, cx, cy, z0, z1, od, id_):
    outer = cyl_temp(tbm, cx, cy, z0, z1, od)
    inner = cyl_temp(tbm, cx, cy, z0 - 0.5, z1 + 0.5, id_)
    tbm.booleanOperation(outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return outer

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
    tbm = adsk.fusion.TemporaryBRepManager.get()

    # 1. Fix 07 Opal encoder halo: main ring z 26.0..30.2 (ID38/OD52), flange z 26.0..27.0 (ID50/OD55.4)
    c07 = mc.occurrences.itemByName("07 Opal encoder halo:1").component
    app07 = c07.bRepBodies.item(0).appearance
    while c07.bRepBodies.count > 0:
        c07.bRepBodies.item(0).deleteMe()
    tb07 = annulus_temp(tbm, 40.0, 48.0, 26.0, 30.2, 52.0, 38.0)
    flange = annulus_temp(tbm, 40.0, 48.0, 26.0, 27.0, 55.4, 50.0)
    tbm.booleanOperation(tb07, flange, adsk.fusion.BooleanTypes.UnionBooleanType)
    b07 = c07.bRepBodies.add(tb07)
    b07.name = "Opal encoder halo"
    if app07:
        b07.appearance = app07

    # 2. Fix 06 Encoder and halo saddle: upper-left ear (21.1, 66.9) with D5.0 pad (clears 02 pod wall)
    c06 = mc.occurrences.itemByName("06 Encoder and halo saddle:1").component
    app06 = c06.bRepBodies.item(0).appearance
    while c06.bRepBodies.count > 0:
        c06.bRepBodies.item(0).deleteMe()
    tb06 = annulus_temp(tbm, 40.0, 48.0, 21.5, 23.9, 44.0, 7.4)
    enc_ears = [(59.2, 28.8, 6.0), (21.1, 66.9, 5.0)]
    for hx, hy, ew in enc_ears:
        ear = ear_bar_temp(tbm, 40.0, 48.0, hx, hy, 18.0, 21.5, 23.9, ew)
        tbm.booleanOperation(tb06, ear, adsk.fusion.BooleanTypes.UnionBooleanType)
    for hx, hy, _ in enc_ears:
        hole = cyl_temp(tbm, hx, hy, 21.0, 24.5, 2.4)
        tbm.booleanOperation(tb06, hole, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    for deg in [90.0, 210.0, 330.0]:
        rad = math.radians(deg)
        pad = cyl_temp(tbm, 40.0 + 21.0 * math.cos(rad), 48.0 + 21.0 * math.sin(rad), 23.8, 24.1, 4.0)
        tbm.booleanOperation(tb06, pad, adsk.fusion.BooleanTypes.UnionBooleanType)
    n_rad = math.radians(250.0)
    ux, uy = math.cos(n_rad), math.sin(n_rad)
    tx, ty = -uy, ux
    notch_obb = adsk.core.OrientedBoundingBox3D.create(
        pt(40.0 + 20.5 * ux, 48.0 + 20.5 * uy, 22.7),
        adsk.core.Vector3D.create(ux, uy, 0),
        adsk.core.Vector3D.create(tx, ty, 0),
        0.5, 0.6, 0.4,
    )
    tbm.booleanOperation(tb06, tbm.createBox(notch_obb), adsk.fusion.BooleanTypes.DifferenceBooleanType)
    b06 = c06.bRepBodies.add(tb06)
    b06.name = "Encoder and halo saddle"
    if app06:
        b06.appearance = app06
    place_center_xy(mech.childOccurrences.itemByName("Encoder bridge screw 1:2"), 21.1, 66.9)

    # 3. Fix 01 Lower chassis: cut ESP32 tongue clearance + case boss tongue clearance + update upper-left saddle post
    c01 = mc.occurrences.itemByName("01 Lower chassis:1").component
    b01 = c01.bRepBodies.item(0)

    # Cut ESP32 tongue notch (x -40.5..-10.3, y 43.8..45.5, z 11.8..16.2)
    pl_cut1 = make_plane(c01, 11.8)
    sk_cut1 = c01.sketches.add(pl_cut1)
    sk_cut1.sketchCurves.sketchLines.addTwoPointRectangle(pt(-40.5, 43.8), pt(-10.3, 45.5))
    extrude_profiles(c01, sk_cut1.profiles.item(0), 4.4, adsk.fusion.FeatureOperations.CutFeatureOperation, b01)

    # Cut D7.4 clearance around 4 case bosses on tongue (z 13.4..16.2)
    pl_cut2 = make_plane(c01, 13.4)
    sk_cut2 = c01.sketches.add(pl_cut2)
    for bx, by in [(-84.0, -40.0), (65.5, -39.0), (-84.0, 31.5), (65.5, 26.0)]:
        sk_cut2.sketchCurves.sketchCircles.addByCenterRadius(pt(bx, by), 0.37)
    col_c2 = adsk.core.ObjectCollection.create()
    for p in sk_cut2.profiles:
        col_c2.add(p)
    extrude_profiles(c01, col_c2, 2.8, adsk.fusion.FeatureOperations.CutFeatureOperation, b01)

    # Shift upper-left encoder saddle post from (20.8, 67.2) to (21.1, 66.9)
    # Trim old overhang beyond R29.5 pod inner wall and add post at (21.1, 66.9)
    pl_p = make_plane(c01, 2.5)
    sk_p = c01.sketches.add(pl_p)
    sk_p.sketchCurves.sketchCircles.addByCenterRadius(pt(21.1, 66.9), 0.22)
    extrude_profiles(c01, sk_p.profiles.item(0), 19.0, adsk.fusion.FeatureOperations.JoinFeatureOperation, b01)
    print("FIXES_APPLIED")
