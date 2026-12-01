"""Imports the Blender props (tools/blender/*.py -> HollowKin/SourceArt/Props/SM_HK_*.fbx) into /Game/HollowKin/Props,
makes the surface materials (SourceArt/Surfaces/T_Surf_* -> MI_Surf_* on M_HK_Art) and assigns a material to every
named slot. Collision: complex-as-simple (stairs, rails and desk are walkable / solid exactly as modelled).
Existing meshes are skipped (deleting one breaks every placed copy); --force replaces them.\nRefuses to run during PIE.  usage: python3 import_props.py [--force] [Name ...]   (default: every FBX)"""
import os, sys, json
from ui_lib import call, O, D
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
A = 'editor_toolset.toolsets.asset.AssetTools'; SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools'
TT = 'editor_toolset.toolsets.texture.TextureTools'; MI = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools'
SRC = os.path.abspath(os.path.join(D, '../../HollowKin/SourceArt'))
F = '/Game/HollowKin/Props'; FM = '/Game/HollowKin/Materials/Surfaces'
R = lambda p: {'refPath': p if '.' in p.split('/')[-1] else p + '.' + p.split('/')[-1]}
# ---- surface materials ----
for f in sorted(os.listdir(os.path.join(SRC, 'Surfaces'))):
    if not f.endswith('.png'): continue
    n = f[:-4]; mi = n.replace('T_Surf_', 'MI_Surf_')
    for p in (FM + '/' + n, FM + '/' + mi):
        if call(A, 'exists', {'path': p}).get('returnValue'): call(A, 'delete', {'path': p})
    call(TT, 'import_file', {'folder_path': FM, 'asset_name': n, 'source_file': os.path.join(SRC, 'Surfaces', f)})
    inst = call(MI, 'create', {'folder_path': FM, 'asset_name': mi, 'parent': R('/Game/HollowKin/Materials/Art/M_HK_Art')})['returnValue']
    call(MI, 'set_texture_parameter', {'instance': inst, 'name': 'Art', 'value': R(FM + '/' + n)})
    call(A, 'save_assets', {'asset_paths': [FM + '/' + n, FM + '/' + mi]}); print('surface', mi)
# simple parametric materials for surfaces the packs have no good match for
MT = 'editor_toolset.toolsets.material.MaterialTools'
def base_material(name, emissive=False):
    path = FM + '/' + name
    if call(A, 'exists', {'path': path}).get('returnValue'): return
    m = call(MT, 'create_material', {'folder_path': FM, 'asset_name': name})['returnValue']
    def add(cls, x, y, **props):
        e = call(MT, 'add_expression', {'material_or_function': m, 'expression_class': {'refPath': '/Script/Engine.MaterialExpression' + cls}, 'x': x, 'y': y})['returnValue']
        if props: call(O, 'set_properties', {'instance': e, 'values': json.dumps(props)})
        return e
    colp = add('VectorParameter', -600, 0, ParameterName='Color', DefaultValue={'r': 0.5, 'g': 0.5, 'b': 0.5, 'a': 1})
    if emissive:
        k = add('ScalarParameter', -600, 200, ParameterName='Intensity', DefaultValue=40.0)
        mul = add('Multiply', -300, 100)
        call(MT, 'connect_expressions', {'from_expression': colp, 'from_output_name': '', 'to_expression': mul, 'to_input_name': 'A'})
        call(MT, 'connect_expressions', {'from_expression': k, 'from_output_name': '', 'to_expression': mul, 'to_input_name': 'B'})
        call(MT, 'connect_to_output', {'expression': mul, 'output_name': '', 'material_property': 'MP_EmissiveColor'})
        call(MT, 'connect_to_output', {'expression': colp, 'output_name': '', 'material_property': 'MP_BaseColor'})
    else:
        r = add('ScalarParameter', -600, 200, ParameterName='Roughness', DefaultValue=0.6)
        mt = add('ScalarParameter', -600, 350, ParameterName='Metallic', DefaultValue=0.0)
        call(MT, 'connect_to_output', {'expression': colp, 'output_name': '', 'material_property': 'MP_BaseColor'})
        call(MT, 'connect_to_output', {'expression': r, 'output_name': '', 'material_property': 'MP_Roughness'})
        call(MT, 'connect_to_output', {'expression': mt, 'output_name': '', 'material_property': 'MP_Metallic'})
    call(MT, 'recompile', {'material_or_function': m}); call(A, 'save_assets', {'asset_paths': [path]})
base_material('M_HK_Solid'); base_material('M_HK_Emissive', emissive=True)
SOLIDS = {'Rust': ((0.32, 0.14, 0.06), 0.85, 0.5), 'Cardboard': ((0.42, 0.29, 0.16), 0.92, 0.0), 'PlasticBlack': ((0.012, 0.012, 0.014), 0.3, 0.0),
          'Water': ((0.01, 0.014, 0.018), 0.03, 0.0)}
for k, (c, rgh, met) in SOLIDS.items():
    mi = 'MI_Solid_' + k
    if not call(A, 'exists', {'path': FM + '/' + mi}).get('returnValue'):
        inst = call(MI, 'create', {'folder_path': FM, 'asset_name': mi, 'parent': R(FM + '/M_HK_Solid')})['returnValue']
        call(MI, 'set_vector_parameter', {'instance': inst, 'name': 'Color', 'value': {'r': c[0], 'g': c[1], 'b': c[2], 'a': 1}})
        call(MI, 'set_scalar_parameter', {'instance': inst, 'name': 'Roughness', 'value': rgh}); call(MI, 'set_scalar_parameter', {'instance': inst, 'name': 'Metallic', 'value': met})
        call(A, 'save_assets', {'asset_paths': [FM + '/' + mi]})
if not call(A, 'exists', {'path': FM + '/MI_Emit_NeonRed'}).get('returnValue'):
    inst = call(MI, 'create', {'folder_path': FM, 'asset_name': 'MI_Emit_NeonRed', 'parent': R(FM + '/M_HK_Emissive')})['returnValue']
    call(MI, 'set_vector_parameter', {'instance': inst, 'name': 'Color', 'value': {'r': 1.0, 'g': 0.04, 'b': 0.05, 'a': 1}})
    call(A, 'save_assets', {'asset_paths': [FM + '/MI_Emit_NeonRed']})
BASE = {'Rust': FM + '/MI_Solid_Rust', 'Cardboard': FM + '/MI_Solid_Cardboard', 'PlasticBlack': FM + '/MI_Solid_PlasticBlack',
        'Water': FM + '/MI_Solid_Water', 'Neon': FM + '/MI_Emit_NeonRed', 'NeonFrame': FM + '/MI_Solid_PlasticBlack','Wood': '/Game/RestaurantScene/Materials/MI_WoodTrim', 'WoodDark': FM + '/MI_HK_WoodDark',   # MI_WoodTrim x0.45 (the VFX pack's M_Wood is a debris-particle material: it looked like splinters)
        'Brass': '/Game/AssetsvilleTown/Materials/MI_Gold', 'Marble': '/Game/AssetsvilleTown/Materials/MI_Tiles_01',
        'Metal': '/Game/RestaurantScene/Materials/MI_Metal', 'MetalGreen': '/Game/AssetsvilleTown/Materials/MI_FenceMetal_01',
        'Plastic': '/Game/HollowKin/Materials/MI_HK_Prop', 'Fabric': FM + '/MI_Surf_Runner', 'Glass': '/Game/RestaurantScene/Materials/MI_Glass_LampOn',
        'Bulb': '/Game/RestaurantScene/Materials/MI_Glass_LampOn', 'Tape': FM + '/MI_Surf_Tape', 'Ceiling': '/Game/HollowKin/Materials/MI_HK_Ceiling',
        'Cable': '/Game/HollowKin/Materials/MI_HK_Prop', 'Paint': '/Game/HollowKin/Materials/MI_HK_Wall'}
OVERRIDE = {'PrivacyCurtain': {'Fabric': FM + '/MI_Surf_Curtain'}, 'IVStand': {'Glass': '/Game/RestaurantScene/Materials/MI_Glass'}}
FORCE = '--force' in sys.argv; args = [a for a in sys.argv[1:] if a != '--force']
names = args or sorted(f[6:-4] for f in os.listdir(os.path.join(SRC, 'Props')) if f.startswith('SM_HK_') and f.endswith('.fbx'))
for n in names:
    asset = 'SM_HK_' + n; path = F + '/' + asset
    if call(A, 'exists', {'path': path}).get('returnValue'):
        if not FORCE: print(n, 'exists (placed copies use it; pass --force to replace)'); continue
        call(A, 'delete', {'path': path})
    r = call(SM, 'import_file', {'folder_path': F, 'asset_name': asset, 'source_file': os.path.join(SRC, 'Props', asset + '.fbx'),
                                 'import_materials': False, 'import_textures': False, 'combine_meshes': True})
    if not (isinstance(r, dict) and r.get('returnValue')): print('IMPORT FAIL', n, str(r)[:200]); continue
    mesh = R(path)
    slots = call(SM, 'get_material_slots', {'mesh': mesh}).get('returnValue') or []
    for s in slots:
        key = s.split('.')[0]; m = OVERRIDE.get(n, {}).get(key, BASE.get(key))
        if m: call(SM, 'set_material', {'mesh': mesh, 'slot_name': s, 'material': R(m)})
        else: print('  no material for slot', s)
    body = call(O, 'get_properties', {'instance': mesh, 'properties': ['BodySetup']})
    try:
        bs = json.loads(body['returnValue'])['BodySetup']['refPath']
        call(O, 'set_properties', {'instance': {'refPath': bs}, 'values': json.dumps({'CollisionTraceFlag': 'CTF_UseComplexAsSimple'})})
    except Exception as e: print('  collision?', str(body)[:150])
    print(n, 'slots', slots, call(SM, 'get_bounds', {'mesh': mesh}).get('returnValue'))
    call(A, 'save_assets', {'asset_paths': [path]})
