import adsk.core, adsk.fusion

def fbb(bb):
    return f"({bb.minPoint.x*10:.2f},{bb.minPoint.y*10:.2f},{bb.minPoint.z*10:.2f})-({bb.maxPoint.x*10:.2f},{bb.maxPoint.y*10:.2f},{bb.maxPoint.z*10:.2f})"

def bb_overlap(bb1, bb2):
    return (bb1.minPoint.x < bb2.maxPoint.x - 1e-4 and bb1.maxPoint.x > bb2.minPoint.x + 1e-4 and
            bb1.minPoint.y < bb2.maxPoint.y - 1e-4 and bb1.maxPoint.y > bb2.minPoint.y + 1e-4 and
            bb1.minPoint.z < bb2.maxPoint.z - 1e-4 and bb1.maxPoint.z > bb2.minPoint.z + 1e-4)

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

def get_world_transform(occ):
    # Walk assemblyContext chain if proxy, else identity
    if occ is None:
        return adsk.core.Matrix3D.create()
    return occ.transform2.copy()

def run(_context: str):
    app = adsk.core.Application.get()
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()

    items = []  # (occ_name, body_name, proxy_body, world_bb, temp_world_body)
    for occ in root.allOccurrences:
        if not occ.isVisible:
            continue
        # Only leaf/own bodies of occ (allOccurrences visits every level)
        for b in occ.bRepBodies:
            if not b.isVisible:
                continue
            tb = tbm.copy(b)
            bb_w = b.boundingBox
            bb_t = tb.boundingBox
            # Check if tbm.copy(proxy) already applied world transform
            dx = abs(bb_w.minPoint.x - bb_t.minPoint.x) + abs(bb_w.minPoint.y - bb_t.minPoint.y) + abs(bb_w.minPoint.z - bb_t.minPoint.z)
            if dx > 1e-3:
                # Build cumulative transform from root
                m = adsk.core.Matrix3D.create()
                cur = occ
                chain = []
                while cur is not None:
                    chain.append(cur.transform)
                    cur = cur.assemblyContext
                for tm in reversed(chain):
                    m.transformBy(tm)
                tbm.transform(tb, m)
            items.append((occ.name, b.name, b, bb_w, tb))

    print("Collected visible bodies:", len(items))

    # Quick sanity check on tbm.copy world coords
    test_06 = [it for it in items if "06 Encoder" in it[0]]
    if test_06:
        print("06 sanity world_bb vs tb_bb:", fbb(test_06[0][3]), "vs", fbb(test_06[0][4].boundingBox))

    unexpected = []
    expected_cnt = 0
    checked_pairs = 0
    for i in range(len(items)):
        n1, bn1, b1, bb1, tb1 = items[i]
        for j in range(i + 1, len(items)):
            n2, bn2, b2, bb2, tb2 = items[j]
            if n1 == n2:
                continue
            if not bb_overlap(bb1, bb2):
                continue
            checked_pairs += 1
            if is_expected_pair(n1, n2):
                expected_cnt += 1
                continue
            c1 = tbm.copy(tb1)
            c2 = tbm.copy(tb2)
            ok = tbm.booleanOperation(c1, c2, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if ok and c1.volume * 1000.0 > 0.5:
                vol = c1.volume * 1000.0
                unexpected.append((vol, n1, bn1, n2, bn2, fbb(c1.boundingBox)))

    print(f"Checked BB-overlapping pairs: {checked_pairs}, expected skipped: {expected_cnt}, unexpected (>0.5 mm3): {len(unexpected)}")
    for vol, n1, bn1, n2, bn2, ibb in sorted(unexpected, reverse=True):
        print(f"  OVERLAP {vol:8.2f} mm3 | {n1}::{bn1} <-> {n2}::{bn2} | {ibb}")
