import adsk.core, adsk.fusion

def pt(x_mm, y_mm, z_mm=0.0):
    return adsk.core.Point3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def cyl_temp(tbm, cx, cy, z0, z1, dia):
    r = dia / 20.0
    return tbm.createCylinderOrCone(pt(cx, cy, z0), r, pt(cx, cy, z1), r)

def annulus_temp(tbm, cx, cy, z0, z1, od, id_):
    outer = cyl_temp(tbm, cx, cy, z0, z1, od)
    inner = cyl_temp(tbm, cx, cy, z0 - 0.5, z1 + 0.5, id_)
    tbm.booleanOperation(outer, inner, adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return outer

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    mc = des.rootComponent.occurrences.itemByName("DaniPad mechanical assembly:1").component
    tbm = adsk.fusion.TemporaryBRepManager.get()

    c07 = mc.occurrences.itemByName("07 Opal encoder halo:1").component
    app07 = c07.bRepBodies.item(0).appearance
    while c07.bRepBodies.count > 0:
        c07.bRepBodies.item(0).deleteMe()

    # Main halo z 27.3..30.2 (ID38 / OD52) + flange z 26.4..27.4 (ID51 / OD53.6)
    tb07 = annulus_temp(tbm, 40.0, 48.0, 27.3, 30.2, 52.0, 38.0)
    flange = annulus_temp(tbm, 40.0, 48.0, 26.4, 27.4, 53.6, 51.0)
    tbm.booleanOperation(tb07, flange, adsk.fusion.BooleanTypes.UnionBooleanType)
    b07 = c07.bRepBodies.add(tb07)
    b07.name = "Opal encoder halo"
    if app07:
        b07.appearance = app07
    print("07_FIXED")
