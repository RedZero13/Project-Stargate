"""Captures the level viewport from a given pose. usage: capvp_at.py out.png x y z yaw [pitch]"""
import sys, json, base64, urllib.request
from ui_lib import SID
x, y, z, yaw = map(float, sys.argv[2:6]); pitch = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
args = {'captureTransform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}},
        'annotations': {'gridSpacing': 0}}
p = {'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call', 'params': {'name': 'call_tool', 'arguments': {'toolset_name': 'EditorToolset.EditorAppToolset', 'tool_name': 'CaptureViewport', 'arguments': args}}}
r = urllib.request.Request('http://127.0.0.1:8000/mcp', json.dumps(p).encode(), {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'Mcp-Session-Id': SID})
d = json.load(urllib.request.urlopen(r, timeout=120))
for c in d['result']['content']:
    if c.get('type') == 'image': open(sys.argv[1], 'wb').write(base64.b64decode(c['data'])); print('saved'); break
    t = c.get('text', '')
    try:
        j = json.loads(t); im = j['returnValue']; im = im.get('image', im); open(sys.argv[1], 'wb').write(base64.b64decode(im['data'])); print('saved'); break
    except Exception: print(t[:300])
