import json, urllib.request, sys, base64

U = "http://127.0.0.1:27182/mcp"

def post(body, sid=None):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sid:
        h["MCP-Session-Id"] = sid
    r = urllib.request.urlopen(urllib.request.Request(U, json.dumps(body).encode(), h), timeout=900)
    return r.headers.get("MCP-Session-Id"), r.read().decode()

def session():
    sid, _ = post({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "agy", "version": "1"}},
    })
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return sid

def call(sid, name, args):
    _, out = post({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": args}}, sid)
    return json.loads(out)

if __name__ == "__main__":
    sid = session()
    if sys.argv[1] == "shot":
        j = call(sid, "fusion_mcp_read", {"queryType": "screenshot", "direction": sys.argv[2], "width": 1400, "height": 1000, "transparentBackground": False})
        for c in j["result"]["content"]:
            if c.get("type") == "image":
                open(sys.argv[3], "wb").write(base64.b64decode(c["data"]))
    elif sys.argv[1] == "cam":
        ex, ey, ez = [float(v) for v in sys.argv[2].split(",")]
        tx, ty, tz = [float(v) for v in sys.argv[3].split(",")]
        ux, uy, uz = [float(v) for v in sys.argv[4].split(",")]
        script = f"""import adsk.core
def run(_context: str):
    app = adsk.core.Application.get()
    vp = app.activeViewport
    cam = vp.camera
    cam.eye = adsk.core.Point3D.create({ex}, {ey}, {ez})
    cam.target = adsk.core.Point3D.create({tx}, {ty}, {tz})
    cam.upVector = adsk.core.Vector3D.create({ux}, {uy}, {uz})
    cam.isFitView = True
    vp.camera = cam
    vp.refresh()
"""
        j = call(sid, "fusion_mcp_execute", {"featureType": "script", "object": {"script": script, "readOnly": True}})
        if "error" in j:
            print(j["error"])
    elif sys.argv[1] == "doc":
        op = sys.argv[2]
        args = {"queryType": "document", "operation": op}
        if len(sys.argv) > 3:
            args["name"] = sys.argv[3]
        j = call(sid, "fusion_mcp_read", args)
        print(json.dumps(j, indent=2))
    elif sys.argv[1] == "save":
        j = call(sid, "fusion_mcp_execute", {"featureType": "document", "object": {"operation": "save"}})
        print(json.dumps(j, indent=2))
    elif sys.argv[1] == "undo":
        j = call(sid, "fusion_mcp_update", {"featureType": "undo"})
        print(json.dumps(j, indent=2))
    else:
        j = call(sid, "fusion_mcp_execute", {
            "featureType": "script",
            "object": {"script": open(sys.argv[1], encoding="utf-8-sig").read().lstrip("\ufeff"), "readOnly": len(sys.argv) > 2}
        })
        for c in j.get("result", {}).get("content", []):
            t = json.loads(c.get("text", "{}"))
            print(t.get("message") or t)
        if "error" in j:
            print(j["error"])
