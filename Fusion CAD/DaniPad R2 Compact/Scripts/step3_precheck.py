import adsk.core, adsk.fusion

def f(p): return f"({p.x*10:.2f},{p.y*10:.2f},{p.z*10:.2f})"

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    mech = root.occurrences.itemByName("DaniPad mechanical assembly:1")

    esp = root.occurrences.itemByName("ESP32 WROOM-32 - 30-pin development board:1")
    kit = esp.childOccurrences.item(0)
    for k in kit.childOccurrences:
        if "USB" in k.name or "PCB" in k.name:
            bb = k.boundingBox
            print("ESP_CHILD", k.name, f(bb.minPoint), f(bb.maxPoint))

    for n in ["Controller screw 1:1", "Controller screw 1:2",
              "Haptic driver screw 1:1", "Haptic driver screw 1:2",
              "Lacing carrier screw 1:1", "Lacing carrier screw 1:2",
              "Lacing carrier screw 1:3", "Lacing carrier screw 1:4",
              "Left hinge cassette:1", "Left folding foot:1",
              "Right hinge cassette:1", "Right folding foot:1"]:
        o = mech.childOccurrences.itemByName(n)
        bb = o.boundingBox
        print(f"{n:28s} {f(bb.minPoint)}-{f(bb.maxPoint)}")

    mic = root.occurrences.itemByName("Robocraze INMP441 I2S microphone - TIFSS0259:1")
    for b in mic.bRepBodies:
        if "can" in b.name.lower() or "board" in b.name.lower():
            bb = b.boundingBox
            print("MIC", b.name, f(bb.minPoint), f(bb.maxPoint))

    drv = root.occurrences.itemByName("DRV2605L haptic driver - representative breakout:1")
    bb = drv.boundingBox
    print("DRV", f(bb.minPoint), f(bb.maxPoint))
    # check DRV PCB body specifically
    for k in drv.childOccurrences:
        for b in k.bRepBodies:
            bb2 = b.boundingBox
            if (bb2.maxPoint.x - bb2.minPoint.x)*10 > 10:
                print("DRV_BODY", b.name, f(bb2.minPoint), f(bb2.maxPoint))
