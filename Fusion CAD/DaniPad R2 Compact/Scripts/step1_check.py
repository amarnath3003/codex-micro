import adsk.core, adsk.fusion

def is_ident(m):
    arr = m.asArray()
    ident = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
    return max(abs(a-b) for a,b in zip(arr, ident)) < 1e-6

def run(_context: str):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    print("NAME:", doc.name)
    print("MODIFIED:", doc.isModified)
    print("FOLDER:", doc.dataFile.parentFolder.name if doc.dataFile else None, doc.dataFile.parentFolder.id if doc.dataFile else None)
    des = adsk.fusion.Design.cast(app.activeProduct)
    root = des.rootComponent
    mech = root.occurrences.itemByName("DaniPad mechanical assembly:1")
    print("MECH_IDENT:", is_ident(mech.transform2))
    non_ident = []
    for o in mech.component.occurrences:
        if not is_ident(o.transform2):
            t = o.transform2.translation
            non_ident.append((o.name, round(t.x*10,2), round(t.y*10,2), round(t.z*10,2)))
    print("NON_IDENT_MECH_CHILDREN_COUNT:", len(non_ident))
    for item in non_ident[:40]:
        print(" ", item)
    for n in ["01 Lower chassis:1", "02 Sculpted upper shell:1", "03 Removable MX switch plate:1",
              "04 LCD retaining cradle:1", "05 Display bezel:1", "06 Encoder and halo saddle:1",
              "07 Opal encoder halo:1", "11 Front light guide:1", "12 Hand wiring carrier:1",
              "13 Fluted volume dial:1", "14 Slider thumb:1"]:
        o = mech.component.occurrences.itemByName(n)
        print("CHECK", n, "ident=", is_ident(o.transform2) if o else "MISSING")
