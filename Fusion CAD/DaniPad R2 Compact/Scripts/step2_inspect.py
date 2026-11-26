import adsk.core, adsk.fusion

def f(p): return f"({p.x*10:.2f},{p.y*10:.2f},{p.z*10:.2f})"

def run(_context: str):
    app = adsk.core.Application.get()
    print("ACTIVE:", app.activeDocument.name, app.activeDocument.dataFile.id if app.activeDocument.dataFile else None)
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    mech = root.occurrences.itemByName("DaniPad mechanical assembly:1")
    for o in mech.component.occurrences:
        n = o.name
        if any(k in n for k in ["Controller screw", "Haptic driver screw", "Fader saddle screw",
                                "Lacing carrier screw", "Cassette screw", "Left ", "Right ",
                                "14 Slider thumb", "13 Fluted", "05 Display", "11 Front",
                                "Status clamp", "Fader clamp", "LED clamp", "Joystick screw",
                                "MX plate screw", "LCD cradle screw", "Encoder bridge screw",
                                "Elastomer pad", "Case screw", "M3 insert", "Encoder bushing"]):
            bb = o.boundingBox
            t = o.transform2.translation
            print(f"{n:30s} T={f(t)} BB={f(bb.minPoint)}-{f(bb.maxPoint)}")
    # Check ESP32 PCB & USB, DRV2605L, SC608N
    esp = root.occurrences.itemByName("ESP32 WROOM-32 - 30-pin development board:1")
    kit = esp.childOccurrences.item(0)
    for k in kit.childOccurrences:
        if "PCB" in k.name or "USB" in k.name:
            bb = k.boundingBox
            print(f"ESP_CHILD {k.name}: {f(bb.minPoint)}-{f(bb.maxPoint)}")
    drv = root.occurrences.itemByName("DRV2605L haptic driver - representative breakout:1")
    bb = drv.boundingBox
    print(f"DRV bbox: {f(bb.minPoint)}-{f(bb.maxPoint)}")
    # Check DRV PCB bodies
    for k in drv.childOccurrences:
        bb = k.boundingBox
        print(f"DRV_CHILD {k.name}: {f(bb.minPoint)}-{f(bb.maxPoint)}")
    # Check 14 Slider thumb local body bbox
    st = mech.component.occurrences.itemByName("14 Slider thumb:1")
    for b in st.component.bRepBodies:
        bb = b.boundingBox
        print(f"SLIDER_THUMB_LOCAL: {f(bb.minPoint)}-{f(bb.maxPoint)}")
