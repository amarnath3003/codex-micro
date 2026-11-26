import os, math
import adsk.core, adsk.fusion

def inside_outline(x, y, inset):
    # Main rect: x in [-91+inset, 72-inset], y in [-55+inset, 48-inset]
    # Pod circle: center (40,48), R = 32-inset
    # Corners: FL(-75,-39,16-inset), FR(56,-39,16-inset), BL(-77,34,14-inset)
    r_pod = 32.0 - inset
    if math.hypot(x - 40.0, y - 48.0) <= r_pod + 0.05:
        return True
    if not (-91.0 + inset <= x <= 72.0 - inset and -55.0 + inset <= y <= 48.0 - inset):
        return False
    if x < -75.0 and y < -39.0 and math.hypot(x - (-75.0), y - (-39.0)) > (16.0 - inset) + 0.05:
        return False
    if x > 56.0 and y < -39.0 and math.hypot(x - 56.0, y - (-39.0)) > (16.0 - inset) + 0.05:
        return False
    if x < -77.0 and y > 34.0 and math.hypot(x - (-77.0), y - 34.0) > (14.0 - inset) + 0.05:
        return False
    return True

def check_occ_inside(name, occ, inset):
    bb = occ.boundingBox
    xs = [bb.minPoint.x*10.0, bb.maxPoint.x*10.0]
    ys = [bb.minPoint.y*10.0, bb.maxPoint.y*10.0]
    ok = all(inside_outline(x, y, inset) for x in xs for y in ys)
    print(f"BOUNDS {name:38s} inset={inset}: {'OK' if ok else 'CHECK'} ({xs[0]:.1f}..{xs[1]:.1f}, {ys[0]:.1f}..{ys[1]:.1f})")

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    mech = root.occurrences.itemByName("DaniPad mechanical assembly:1")

    # 1. Boundary checks (interior parts inset 2.5 mm, excluding front light guide seated in front wall)
    for n in ["ESP32 WROOM-32 - 30-pin development board:1",
              "DRV2605L haptic driver - representative breakout:1",
              "74AHCT125 level shifter - DIP14:1",
              "Electrolytic power capacitor - radial:1",
              "Electrolytic power capacitor - radial:2",
              "100 nF ceramic capacitor:1", "100 nF ceramic capacitor:4",
              "Coin LRA 1 - 8 x 3.2 mm:1", "Coin LRA 2 - 8 x 3.2 mm:1",
              "Robocraze INMP441 I2S microphone - TIFSS0259:1",
              "Slide potentiometer 60 mm - 45 mm travel (generic, verify):1",
              "Robu WS2812B straight board - 8 pixels, 5 planned:1",
              "Robocraze WS2812 12-pixel ring - 50 mm OD:1",
              "KY-040 rotary encoder breakout:1",
              "GC9A01 1.28-inch round SPI display - 7P:1",
              "Robocraze PS2 joystick breakout - TIFSS0053:1"]:
        o = root.occurrences.itemByName(n)
        if o:
            check_occ_inside(n, o, 2.5)

    for n in ["05 Display bezel:1", "07 Opal encoder halo:1", "13 Fluted volume dial:1", "14 Slider thumb:1",
              "Status lens 1:1", "Status lens 5:1", "Key 1 Folder:1", "Key 8 Asterisk:1"]:
        o = mech.childOccurrences.itemByName(n)
        if o:
            # Check >= 1 mm inside deck flat area (inset 6 -> total inset ~6-7? Check inset 5..7)
            bb = o.boundingBox
            xs = [bb.minPoint.x*10.0, bb.maxPoint.x*10.0]
            ys = [bb.minPoint.y*10.0, bb.maxPoint.y*10.0]
            # Note: knob halo OD52 (R26) inside R32 pod is inset 6.0 mm (32-26=6.0); inset 5.8 checks >= 5.8 mm!
            ok = all(inside_outline(x, y, 5.8) for x in xs for y in ys)
            print(f"TOP_FLAT {n:36s}: {'OK' if ok else 'CHECK'} ({xs[0]:.1f}..{xs[1]:.1f}, {ys[0]:.1f}..{ys[1]:.1f})")

    # 2. Export STLs
    out_dir = r"c:\robotics\Codex Micro\Fusion CAD\DaniPad R2 Compact\Print"
    os.makedirs(out_dir, exist_ok=True)
    em = des.exportManager
    exports = [
        ("01 Lower chassis:1", "01 Lower chassis.stl"),
        ("02 Sculpted upper shell:1", "02 Sculpted upper shell.stl"),
        ("03 Removable MX switch plate:1", "03 Removable MX switch plate.stl"),
        ("04 LCD retaining cradle:1", "04 LCD retaining cradle.stl"),
        ("06 Encoder and halo saddle:1", "06 Encoder and halo saddle.stl"),
        ("07 Opal encoder halo:1", "07 Opal encoder halo.stl"),
        ("11 Front light guide:1", "11 Front light guide.stl"),
        ("12 Hand wiring carrier:1", "12 Hand wiring carrier.stl"),
    ]
    for occ_name, fname in exports:
        occ = mech.childOccurrences.itemByName(occ_name)
        body = occ.component.bRepBodies.item(0)
        opts = em.createSTLExportOptions(body, os.path.join(out_dir, fname))
        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        em.execute(opts)
        print("EXPORTED:", fname)
