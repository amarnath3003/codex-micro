import math
import adsk.core, adsk.fusion

def pt(x_mm, y_mm, z_mm):
    return adsk.core.Point3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def vec(x_mm, y_mm, z_mm):
    return adsk.core.Vector3D.create(x_mm / 10.0, y_mm / 10.0, z_mm / 10.0)

def translate_occ(occ, dx_mm, dy_mm, dz_mm=0.0):
    m = occ.transform2.copy()
    t = m.translation
    t.add(vec(dx_mm, dy_mm, dz_mm))
    m.translation = t
    occ.transform2 = m

def rotate_occ_z(occ, deg, px_mm, py_mm):
    r = adsk.core.Matrix3D.create()
    r.setToRotation(math.radians(deg), adsk.core.Vector3D.create(0, 0, 1), pt(px_mm, py_mm, 0))
    m = occ.transform2.copy()
    m.transformBy(r)
    occ.transform2 = m

def bbox_center_xy_mm(obj):
    bb = obj.boundingBox
    return ((bb.minPoint.x + bb.maxPoint.x) * 5.0, (bb.minPoint.y + bb.maxPoint.y) * 5.0)

def place_center_xy(occ, target_x_mm, target_y_mm, dz_mm=0.0):
    cx, cy = bbox_center_xy_mm(occ)
    translate_occ(occ, target_x_mm - cx, target_y_mm - cy, dz_mm)

def place_body_center_xy(occ, body, target_x_mm, target_y_mm, dz_mm=0.0):
    cx, cy = bbox_center_xy_mm(body)
    translate_occ(occ, target_x_mm - cx, target_y_mm - cy, dz_mm)

def box_temp(tbm, x0, y0, z0, x1, y1, z1):
    obb = adsk.core.OrientedBoundingBox3D.create(
        pt((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0),
        adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0),
        (x1 - x0) / 10.0,
        (y1 - y0) / 10.0,
        (z1 - z0) / 10.0,
    )
    return tbm.createBox(obb)

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    mech = root.occurrences.itemByName("DaniPad mechanical assembly:1")
    mc = mech.component

    def get_root(name):
        o = root.occurrences.itemByName(name)
        assert o is not None, f"Missing root occ: {name}"
        return o

    def get_mech(name):
        o = mech.childOccurrences.itemByName(name)
        assert o is not None, f"Missing mech proxy occ: {name}"
        return o

    def get_mech_native(name):
        o = mc.occurrences.itemByName(name)
        assert o is not None, f"Missing mech native occ: {name}"
        return o

    # 1. Display + bezel
    translate_occ(get_root("GC9A01 1.28-inch round SPI display - 7P:1"), 7.0, -16.0)
    translate_occ(get_mech("05 Display bezel:1"), 7.0, -16.0)

    # 2. Joystick (-90 deg about (-69,-29), then (+5,+4)) + Joystick screws
    joy = get_root("Robocraze PS2 joystick breakout - TIFSS0053:1")
    rotate_occ_z(joy, -90.0, -69.0, -29.0)
    translate_occ(joy, 5.0, 4.0)
    for n in ["Joystick screw 1:1", "Joystick screw 1:2", "Joystick screw 1:3", "Joystick screw 1:4"]:
        js = get_mech(n)
        rotate_occ_z(js, -90.0, -69.0, -29.0)
        translate_occ(js, 5.0, 4.0)

    # 3. LED board + Status lenses
    translate_occ(get_root("Robu WS2812B straight board - 8 pixels, 5 planned:1"), 0.0, -18.0)
    for i in range(1, 6):
        translate_occ(get_mech(f"Status lens {i}:1"), 18.75, -4.0)

    # 4. Encoder + bushing nut + ring + dial
    enc = get_root("KY-040 rotary encoder breakout:1")
    rotate_occ_z(enc, 180.0, 65.5, 43.5)
    translate_occ(enc, -25.5, 4.5)
    # Encoder bushing nut was at (69, 48) in R1 -> (-29, 0) puts it at (40, 48)
    translate_occ(get_mech("Encoder bushing nut:1"), -29.0, 0.0)
    translate_occ(get_root("Robocraze WS2812 12-pixel ring - 50 mm OD:1"), -25.5, 4.5)
    translate_occ(get_mech("13 Fluted volume dial:1"), -29.0, 0.0)

    # 5. ESP32 + Controller screws
    translate_occ(get_root("ESP32 WROOM-32 - 30-pin development board:1"), -17.4, -27.8)
    for n in ["Controller screw 1:1", "Controller screw 1:2"]:
        translate_occ(get_mech(n), -17.4, -27.8)

    # 6. DRV2605L + Haptic driver screws
    drv = get_root("DRV2605L haptic driver - representative breakout:1")
    dx_drv = 15.0 - bbox_center_xy_mm(drv)[0]
    dy_drv = -28.0 - bbox_center_xy_mm(drv)[1]
    translate_occ(drv, dx_drv, dy_drv)
    for n in ["Haptic driver screw 1:1", "Haptic driver screw 1:2"]:
        translate_occ(get_mech(n), dx_drv, dy_drv)

    # 7. LRA 1, LRA 2, INMP441
    lra1 = get_root("Coin LRA 1 - 8 x 3.2 mm:1")
    can1 = [b for b in lra1.bRepBodies if "can" in b.name.lower()][0]
    place_body_center_xy(lra1, can1, -64.0, -30.0)

    lra2 = get_root("Coin LRA 2 - 8 x 3.2 mm:1")
    can2 = [b for b in lra2.bRepBodies if "can" in b.name.lower()][0]
    place_body_center_xy(lra2, can2, 44.0, -34.0)

    mic = get_root("Robocraze INMP441 I2S microphone - TIFSS0259:1")
    place_center_xy(mic, -25.0, -35.0)

    # 8. Flexible strip sample + Front light guide
    translate_occ(get_root("WS2812B flexible strip sample - for later:1"), 0.0, 21.0)
    translate_occ(get_mech("11 Front light guide:1"), 0.0, 21.0)

    # 9. Support electronics (+4.5 mm Z for all)
    place_center_xy(get_root("Electrolytic power capacitor - radial:1"), -78.5, 16.5, 4.5)
    place_center_xy(get_root("Electrolytic power capacitor - radial:2"), -65.6, 16.5, 4.5)
    place_center_xy(get_root("74AHCT125 level shifter - DIP14:1"), -54.5, 16.5, 4.5)
    for idx, ty in enumerate([12.6, 15.5, 18.4, 21.3], 1):
        place_center_xy(get_root(f"Axial LED data resistor:{idx}"), -46.0, ty, 4.5)
    for idx, tx in enumerate([-79.0, -73.0, -67.0, -61.0], 1):
        place_center_xy(get_root(f"100 nF ceramic capacitor:{idx}"), tx, 25.0, 4.5)

    # 10. Hinge groups
    left_names = [
        "Left hinge cassette:1", "Left folding foot:1", "Left pivot axle:1",
        "Left axle head:1", "Left axle locknut:1", "Left steel stop pin:1",
        "Cassette screw 1:1", "Cassette screw 1:2"
    ]
    for n in left_names:
        translate_occ(get_mech(n), 3.2, -18.85)

    right_names = [
        "Right hinge cassette:1", "Right folding foot:1", "Right pivot axle:1",
        "Right axle head:1", "Right axle locknut:1", "Right steel stop pin:1",
        "Cassette screw 1:3", "Cassette screw 1:4"
    ]
    for n in right_names:
        translate_occ(get_mech(n), -28.0, -18.85)

    # 11. Build generic 60mm / 45mm travel slide pot
    metal_app = get_mech("13 Fluted volume dial:1").component.bRepBodies.item(0).appearance
    pot_occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    pot_comp = pot_occ.component
    pot_comp.name = "Slide potentiometer 60 mm - 45 mm travel (generic, verify)"
    tbm = adsk.fusion.TemporaryBRepManager.get()

    bodies_temp = []
    can_tb = box_temp(tbm, 52.5, -43.5, 18.5, 61.5, 8.5, 25.5)
    bodies_temp.append(("Pot body 60 mm", can_tb))

    for label, y0, y1, hy in [("Tab top", 8.5, 12.5, 10.5), ("Tab bottom", -47.5, -43.5, -45.5)]:
        tb = box_temp(tbm, 53.5, y0, 18.5, 60.5, y1, 19.3)
        hole = tbm.createCylinderOrCone(pt(57.0, hy, 18.0), 0.11, pt(57.0, hy, 20.0), 0.11)
        tbm.booleanOperation(tb, hole, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        bodies_temp.append((label, tb))

    lever_tb = box_temp(tbm, 56.4, -20.5, 25.5, 57.6, -14.5, 42.4)
    bodies_temp.append(("Lever at mid travel", lever_tb))

    for i, (tx, ty) in enumerate([(58.2, -41.0), (55.8, -37.0), (58.2, 6.0)], 1):
        term_tb = box_temp(tbm, tx - 0.4, ty - 0.5, 12.5, tx + 0.4, ty + 0.5, 18.5)
        bodies_temp.append((f"Terminal {i}", term_tb))

    for bname, tb in bodies_temp:
        b = pot_comp.bRepBodies.add(tb)
        b.name = bname
        if metal_app:
            b.appearance = metal_app

    # 12. Delete old 90mm pot & move slider thumb to (57, -17.5) centered on lever
    get_root("SC608N B10K linear potentiometer - 90 mm:1").deleteMe()
    thumb = get_mech("14 Slider thumb:1")
    place_center_xy(thumb, 57.0, -17.5)

    # 13. Delete unused clamps/screws
    for n in ["Status clamp 1:1", "Status clamp 2:1",
              "LED clamp screw 1:1", "LED clamp screw 1:2", "LED clamp screw 1:3", "LED clamp screw 1:4",
              "Fader clamp 1:1", "Fader clamp 2:1",
              "Fader saddle screw 1:3", "Fader saddle screw 1:4"]:
        get_mech_native(n).deleteMe()

    # 14. Move Fader saddle screw 1:1 and 1:2
    fs1 = get_mech("Fader saddle screw 1:1")
    place_center_xy(fs1, 57.0, -45.5, 21.3 - fs1.boundingBox.maxPoint.z * 10.0)
    fs2 = get_mech("Fader saddle screw 1:2")
    place_center_xy(fs2, 57.0, 10.5, 21.3 - fs2.boundingBox.maxPoint.z * 10.0)

    # Verification prints
    joy_bb = joy.boundingBox
    pins = [b for b in joy.bRepBodies if "Header pin" in b.name]
    pin_min_y = min(b.boundingBox.minPoint.y * 10.0 for b in pins)
    hat = [b for b in joy.bRepBodies if "hat" in b.name.lower()][0]
    print("JOY hat centre:", bbox_center_xy_mm(hat), "pins min_y:", round(pin_min_y, 2))

    led_occ = get_root("Robu WS2812B straight board - 8 pixels, 5 planned:1")
    vis_pix = [b for b in led_occ.bRepBodies if "Visible status" in b.name]
    vis_pix.sort(key=lambda b: b.boundingBox.minPoint.x)
    for i, b in enumerate(vis_pix, 1):
        lens = get_mech(f"Status lens {i}:1")
        print(f"LED {i}: pix={bbox_center_xy_mm(b)} lens={bbox_center_xy_mm(lens)}")

    ring = get_root("Robocraze WS2812 12-pixel ring - 50 mm OD:1")
    dial = get_mech("13 Fluted volume dial:1")
    nut = get_mech("Encoder bushing nut:1")
    shaft = [b for b in enc.bRepBodies if "shaft" in b.name.lower()][0]
    print("KNOB centres: shaft=", bbox_center_xy_mm(shaft), "ring=", bbox_center_xy_mm(ring),
          "dial=", bbox_center_xy_mm(dial), "nut=", bbox_center_xy_mm(nut))
    print("SLIDER thumb centre:", bbox_center_xy_mm(thumb), "lever centre:", bbox_center_xy_mm(pot_comp.bRepBodies.item(3)))
    print("ESP32 bbox:", round(get_root("ESP32 WROOM-32 - 30-pin development board:1").boundingBox.minPoint.x*10,2),
          round(get_root("ESP32 WROOM-32 - 30-pin development board:1").boundingBox.maxPoint.x*10,2),
          round(get_root("ESP32 WROOM-32 - 30-pin development board:1").boundingBox.minPoint.y*10,2),
          round(get_root("ESP32 WROOM-32 - 30-pin development board:1").boundingBox.maxPoint.y*10,2))
