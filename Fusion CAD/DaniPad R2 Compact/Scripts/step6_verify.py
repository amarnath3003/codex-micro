import adsk.core, adsk.fusion

def fbb(bb):
    return f"({bb.minPoint.x*10:.2f},{bb.minPoint.y*10:.2f},{bb.minPoint.z*10:.2f})-({bb.maxPoint.x*10:.2f},{bb.maxPoint.y*10:.2f},{bb.maxPoint.z*10:.2f})"

def is_expected_pair(n1, n2):
    a, b = sorted([n1.lower(), n2.lower()])
    if any(k in a for k in ["screw", "insert", "nut"]) or any(k in b for k in ["screw", "insert", "nut"]):
        return True
    if ("key " in a or "key " in b) and ("mx-style" in a or "mx-style" in b):
        return True
    if "status lens" in a or "status lens" in b:
        if "upper shell" in a or "upper shell" in b or "ws2812b straight" in a or "ws2812b straight" in b:
            return True
    if "slider thumb" in a or "slider thumb" in b:
        if "slide potentiometer" in a or "slide potentiometer" in b:
            return True
    if "display bezel" in a or "display bezel" in b:
        if "gc9a01" in a or "gc9a01" in b or "upper shell" in a or "upper shell" in b:
            return True
    if "fluted volume dial" in a or "fluted volume dial" in b:
        if "ky-040" in a or "ky-040" in b:
            return True
    return False

def add_occ_bodies(occ, col):
    for b in occ.bRepBodies:
        if b.isVisible:
            col.add(b)
    for k in occ.childOccurrences:
        if k.isVisible:
            add_occ_bodies(k, col)

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent

    col = adsk.core.ObjectCollection.create()
    for occ in root.occurrences:
        if not occ.isVisible:
            continue
        if "ESP32 WROOM-32" in occ.name:
            kit = occ.childOccurrences.item(0)
            for k in kit.childOccurrences:
                if any(t in k.name for t in ["PCB", "WROOM-32", "USB", "PinHeader"]):
                    add_occ_bodies(k, col)
        else:
            add_occ_bodies(occ, col)

    print("Bodies collected:", col.count)
    inp = des.createInterferenceInput(col)
    inp.areCoincidentFacesIncluded = False
    results = des.analyzeInterference(inp)
    if results is None:
        print("analyzeInterference returned None!")
        return
    print("Total interference pairs:", results.count)

    unexpected = []
    expected_cnt = 0
    for r in results:
        vol_mm3 = r.interferenceBody.volume * 1000.0
        if vol_mm3 <= 0.5:
            continue
        b1, b2 = r.entityOne, r.entityTwo
        n1 = b1.assemblyContext.name if b1.assemblyContext else b1.parentComponent.name
        n2 = b2.assemblyContext.name if b2.assemblyContext else b2.parentComponent.name
        if is_expected_pair(n1, n2):
            expected_cnt += 1
        else:
            unexpected.append((vol_mm3, n1, b1.name, n2, b2.name, fbb(r.interferenceBody.boundingBox)))

    print(f"Expected (>0.5 mm3) ignored: {expected_cnt}, Unexpected (>0.5 mm3): {len(unexpected)}")
    for vol, n1, bn1, n2, bn2, ibb in sorted(unexpected, reverse=True):
        print(f"  OVERLAP {vol:8.2f} mm3 | {n1}::{bn1} <-> {n2}::{bn2} | {ibb}")
