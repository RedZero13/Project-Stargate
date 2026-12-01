"""In-place repair for levels built before 2026-11-30: beds, desks, cabinets and medical barriers were placed with mesh
PARTS (SM_Bed_01_p03 is a 17 cm fragment; the 'desk' a 20 cm drawer), so rooms looked empty and desk monitors floated.
Swaps each to the complete mesh (same as build_floors.KINDS now) and centres it where the part stood, standing on the
floor. Run declip.py and props_pass.py afterwards (separation; monitors settle onto the new desks).
usage: python3 furniture_fix.py [clinic wards deep]. Refuses to run during PIE."""
import sys, json
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
S = 'editor_toolset.toolsets.scene.SceneTools'; A = 'editor_toolset.toolsets.asset.AssetTools'
LV = {'clinic': 'Clinic/Lvl_Clinic', 'wards': 'Wards/Lvl_Wards', 'deep': 'Deep/Lvl_DeepLabs'}
HH = '/Game/Horror_Hospital/Meshes/'
SWAP = {'_bed_': 'SM_Bed_01_v03', '_desk_': 'SM_Desk_01_v01', '_cabinet_': 'SM_Cabinet_01_v1', '_barrier_': 'SM_Medical_Barrier_01_v01'}
TEMPLATE = r'''
import json
SWAP = %(swap)r
def T(name, args):
    return execute_tool(name, json.dumps(args))
def run():
    n = 0; bad = []
    for key, mesh in SWAP.items():
        for a in T("editor_toolset.toolsets.scene.SceneTools.find_actors", {"name": key, "tag": "", "collision_channels": []})["returnValue"]:
            try:
                lbl = T("editor_toolset.toolsets.actor.ActorTools.get_label", {"actor": a})["returnValue"] or ""
                if key not in lbl: continue
                comp = {"refPath": a["refPath"] + ".StaticMeshComponent0"}
                cur = json.loads(T("editor_toolset.toolsets.object.ObjectTools.get_properties", {"instance": comp, "properties": ["StaticMesh"]})["returnValue"])["StaticMesh"]
                curp = cur.get("refPath", "") if isinstance(cur, dict) else str(cur)
                if mesh in curp: continue
                b = T("editor_toolset.toolsets.actor.ActorTools.get_actor_bounds", {"actor": a})["returnValue"]
                cx = (b["min"]["x"] + b["max"]["x"]) / 2; cy = (b["min"]["y"] + b["max"]["y"]) / 2; floor = b["min"]["z"]
                T("editor_toolset.toolsets.object.ObjectTools.set_properties", {"instance": comp, "values": json.dumps({"StaticMesh": {"refPath": %(hh)r + mesh + "." + mesh}})})
                xf = T("editor_toolset.toolsets.actor.ActorTools.get_actor_transform", {"actor": a})["returnValue"]
                nb = T("editor_toolset.toolsets.actor.ActorTools.get_actor_bounds", {"actor": a})["returnValue"]
                loc = xf["location"]
                xf["location"] = {"x": loc["x"] + cx - (nb["min"]["x"] + nb["max"]["x"]) / 2, "y": loc["y"] + cy - (nb["min"]["y"] + nb["max"]["y"]) / 2,
                                  "z": loc["z"] + floor - nb["min"]["z"]}
                T("editor_toolset.toolsets.actor.ActorTools.set_actor_transform", {"actor": a, "xform": xf, "worldspace": True})
                n += 1
            except Exception as e:
                bad.append(str(e)[:120])
    return {"swapped": n, "errors": bad[:5]}
'''
for m in (sys.argv[1:] or ['clinic', 'wards', 'deep']):
    call(A, 'save_assets', {'asset_paths': []}); call(S, 'load_level', {'level_path': '/Game/HollowKin/Maps/' + LV[m]})
    if not str(call(S, 'get_current_level', {})['returnValue']).endswith(LV[m].split('/')[-1]): print('could not open', m); continue
    r = call('editor_toolset.toolsets.programmatic.ProgrammaticToolset', 'execute_tool_script', {'script': TEMPLATE % {'swap': SWAP, 'hh': HH}})
    print(m, str(r)[:500])
    print(m, 'save', call(A, 'save_assets', {'asset_paths': []}))
