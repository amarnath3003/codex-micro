import adsk.core

def run(_context: str):
    app = adsk.core.Application.get()
    doc = app.activeDocument
    folder = doc.dataFile.parentFolder
    res = doc.saveAs("DaniPad R2 Compact", folder, "Compact re-layout of DaniPad (enclosure only)", "")
    print("SAVEAS_OK:", res)
    print("NEW_NAME:", app.activeDocument.name)
    print("NEW_ID:", app.activeDocument.dataFile.id if app.activeDocument.dataFile else None)
