"""Dumps the actors of a reference map (e.g. the Dekogon train's Demonstration map) to JSON so place_flashbacks.py can
rebuild the same arrangement as a memory set in another level: static meshes (mesh, scale, material overrides),
pack Blueprints (class), decals and lights.  usage: python3 dump_set.py /Game/Map/Path out.json [minX maxX minY maxY]"""
import sys, json
from ui_lib import call, O
S = 'editor_toolset.toolsets.scene.SceneTools'; AT = 'editor_toolset.toolsets.actor.ActorTools'; A = 'editor_toolset.toolsets.asset.AssetTools'
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
lv, out = sys.argv[1], sys.argv[2]
box = list(map(float, sys.argv[3:7])) if len(sys.argv) > 6 else None
if not str(call(S, 'get_current_level', {})['returnValue']).endswith(lv.split('/')[-1]):
    call(A, 'save_assets', {'asset_paths': []}); call(S, 'load_level', {'level_path': lv})
def gp(ref, prop):
    r = call(O, 'get_properties', {'instance': {'refPath': ref}, 'properties': [prop]})
    try: return json.loads(r['returnValue'])[prop]
    except Exception: return None
items = []
for a in call(S, 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})['returnValue']:
    cls = (call(O, 'get_class', {'instance': a}).get('returnValue') or {}).get('refPath', '')
    short = cls.split('.')[-1]
    if short in ('CameraActor', 'SphereReflectionCapture', 'InstancedFoliageActor', 'WorldSettings', 'Brush', 'PostProcessVolume',
                 'SkyLight', 'DirectionalLight', 'ExponentialHeightFog', 'SkyAtmosphere', 'PlayerStart', 'LightmassImportanceVolume'): continue
    xf = call(AT, 'get_actor_transform', {'actor': a}).get('returnValue')
    if not xf: continue
    loc = xf.get('location') or xf.get('translation')
    if box and not (box[0] <= loc['x'] <= box[1] and box[2] <= loc['y'] <= box[3]): continue
    it = {'label': call(AT, 'get_label', {'actor': a}).get('returnValue'), 'class': cls, 'xf': xf}
    root = a['refPath']
    if short == 'StaticMeshActor':
        c = root + '.StaticMeshComponent0'
        m = gp(c, 'StaticMesh'); it['mesh'] = m['refPath'] if isinstance(m, dict) else m
        it['mats'] = [x['refPath'] if isinstance(x, dict) else x for x in (gp(c, 'OverrideMaterials') or [])]
        if not it['mesh']: continue
    elif short == 'DecalActor':
        c = root + '.NewDecalComponent'
        m = gp(c, 'DecalMaterial'); it['decal'] = m['refPath'] if isinstance(m, dict) else m; it['size'] = gp(c, 'DecalSize')
    elif short in ('PointLight', 'SpotLight', 'RectLight'):
        c = root + '.LightComponent0'
        it['light'] = {k: gp(c, k) for k in ('Intensity', 'LightColor', 'AttenuationRadius', 'OuterConeAngle', 'InnerConeAngle', 'SourceRadius')}
    elif not cls.startswith('/Game/'):
        continue
    items.append(it)
json.dump(items, open(out, 'w'), indent=1)
print(len(items), 'items ->', out)
