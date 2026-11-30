"""Props pass (owner 2026-11-30: 'items strewn around make it difficult to traverse, the character gets stuck on them';
'there are still things, especially the monitors, that are floating'). Per level, one batched tool script:
1) Settle: desk-top items (monitor, micro, mug, keyboard, phone, lamp...) are dropped onto whatever is really under them
   (desk, counter, cabinet or the floor). The item is moved away for a moment so the downward trace cannot hit it.
2) Clutter collision: small static props (under 70 cm tall, or under 70 x 70 cm) stop blocking Max - collision profile
   OverlapAll - so he walks through litter, boxes, bottles, stools and papers instead of snagging on them. Beds, desks,
   cabinets, shelves and other large furniture keep blocking.
Structure (SM_Cube walls / floors), lifts, doors, signs, puzzle props and flashback sets are never touched.
usage: python3 props_pass.py [clinic wards deep wing city]   (default: clinic wards deep). Refuses to run during PIE."""
import sys, json
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
S = 'editor_toolset.toolsets.scene.SceneTools'; A = 'editor_toolset.toolsets.asset.AssetTools'
LV = {'clinic': 'Clinic/Lvl_Clinic', 'wards': 'Wards/Lvl_Wards', 'deep': 'Deep/Lvl_DeepLabs', 'wing': 'Containment/Lvl_ContainmentWing', 'city': 'City/Lvl_City'}
SETTLE = ['monitor', 'micro', 'mug', 'keyboard', 'phone', 'Monitor', 'Keyboard', 'Laptop', 'laptop', 'tablelamp', 'Lamp_', 'radio', 'Radio']
KEEP = ['SM_Cube', 'Lift', 'lift', 'Door', 'door', 'sign', 'Sign', 'Breaker', 'Dial', 'Console', 'Generator', 'Keycard', 'Switch', 'FB_',
        'clinicstair', 'entrance', 'Stair', 'stair', 'Shutter', 'Gate', 'Trigger', 'Terminal', 'Floor', 'Wall', 'Ceil']
TEMPLATE = r'''
import json
SETTLE = %(settle)r; KEEP = %(keep)r
def T(name, args):
    return execute_tool(name, json.dumps(args))
def run():
    settled = 0; soft = 0; seen = 0
    for a in T("editor_toolset.toolsets.scene.SceneTools.find_actors", {"name": "", "tag": "", "collision_channels": []})["returnValue"]:
        if not a["refPath"].split(".")[-1].startswith("StaticMeshActor"): continue
        lbl = T("editor_toolset.toolsets.actor.ActorTools.get_label", {"actor": a})["returnValue"] or ""
        comp = {"refPath": a["refPath"] + ".StaticMeshComponent0"}
        try: mesh = json.loads(T("editor_toolset.toolsets.object.ObjectTools.get_properties", {"instance": comp, "properties": ["StaticMesh"]})["returnValue"])["StaticMesh"]
        except Exception: continue
        mp = (mesh or {}).get("refPath", "") if isinstance(mesh, dict) else str(mesh)
        if any(k in lbl or k in mp for k in KEEP): continue
        seen += 1
        b = T("editor_toolset.toolsets.actor.ActorTools.get_actor_bounds", {"actor": a})["returnValue"]
        lo, hi = b["min"], b["max"]
        dx, dy, dz = hi["x"] - lo["x"], hi["y"] - lo["y"], hi["z"] - lo["z"]
        if any(k in lbl or k in mp for k in SETTLE):
            xf = T("editor_toolset.toolsets.actor.ActorTools.get_actor_transform", {"actor": a})["returnValue"]
            loc = xf["location"]
            away = dict(xf); away["location"] = {"x": loc["x"], "y": loc["y"], "z": loc["z"] + 200000}
            T("editor_toolset.toolsets.actor.ActorTools.set_actor_transform", {"actor": a, "xform": away, "worldspace": True})
            cx, cy = (lo["x"] + hi["x"]) / 2, (lo["y"] + hi["y"]) / 2
            st = lo["z"] + 120   # above a 91 cm desk top even for an item lying on the floor beside it: a trace that starts inside a mesh passes through it
            d = T("editor_toolset.toolsets.scene.SceneTools.trace_world", {"start": {"x": cx, "y": cy, "z": st}, "end": {"x": cx, "y": cy, "z": st - 400}})["returnValue"]
            nz = loc["z"]
            if d is not None:
                delta = (st - d) - lo["z"]
                if abs(delta) > 1.0: nz = loc["z"] + delta; settled += 1
            back = dict(xf); back["location"] = {"x": loc["x"], "y": loc["y"], "z": nz}
            T("editor_toolset.toolsets.actor.ActorTools.set_actor_transform", {"actor": a, "xform": back, "worldspace": True})
        if dz <= 70 or (dx <= 70 and dy <= 70):
            T("editor_toolset.toolsets.object.ObjectTools.set_properties", {"instance": comp, "values": json.dumps({"BodyInstance": {"collisionProfileName": "OverlapAll"}})})
            soft += 1
    return {"seen": seen, "settled": settled, "soft": soft}
'''
for m in (sys.argv[1:] or ['clinic', 'wards', 'deep']):
    call(A, 'save_assets', {'asset_paths': []}); call(S, 'load_level', {'level_path': '/Game/HollowKin/Maps/' + LV[m]})
    if not str(call(S, 'get_current_level', {})['returnValue']).endswith(LV[m].split('/')[-1]): print('could not open', m); continue
    r = call('editor_toolset.toolsets.programmatic.ProgrammaticToolset', 'execute_tool_script', {'script': TEMPLATE % {'settle': SETTLE, 'keep': KEEP}})
    print(m, str(r)[:600])
    print(m, 'save', call(A, 'save_assets', {'asset_paths': []}))
