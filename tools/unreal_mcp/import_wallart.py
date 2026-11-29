"""Imports the wall artwork (tools/make_wallart.py) and makes one material instance per piece:
/Game/HollowKin/Materials/Art/T_Art_<name> (texture), M_HK_Art (base: texture parameter 'Art' -> base colour, rough 0.6),
MI_Art_<name>. dress_floors.py puts them on thin canvases ('art_*' props). Re-runnable. Refuses to run during PIE."""
import os, json
from ui_lib import call, O, D
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
A = 'editor_toolset.toolsets.asset.AssetTools'; TT = 'editor_toolset.toolsets.texture.TextureTools'
MT = 'editor_toolset.toolsets.material.MaterialTools'; MI = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools'
SRC = os.path.abspath(os.path.join(D, '../../HollowKin/SourceArt/WallArt'))
F = '/Game/HollowKin/Materials/Art'
names = sorted(f[6:-4] for f in os.listdir(SRC) if f.startswith('T_Art_') and f.endswith('.png'))
saved = []
for n in names:
    t = 'T_Art_' + n
    if call(A, 'exists', {'path': F + '/' + t}).get('returnValue'): call(A, 'delete', {'path': F + '/' + t})
    r = call(TT, 'import_file', {'folder_path': F, 'asset_name': t, 'source_file': os.path.join(SRC, t + '.png')})
    ok = isinstance(r, dict) and r.get('returnValue') is not None
    if ok: call(O, 'set_properties', {'instance': {'refPath': '%s/%s.%s' % (F, t, t)}, 'values': json.dumps({'MaxTextureSize': 1024})}); saved.append(F + '/' + t)
    print(t, ok)
# base material
BASE = F + '/M_HK_Art'
if call(A, 'exists', {'path': BASE}).get('returnValue'): call(A, 'delete', {'path': BASE})
m = call(MT, 'create_material', {'folder_path': F, 'asset_name': 'M_HK_Art'})['returnValue']
def add(cls, x, y, **props):
    e = call(MT, 'add_expression', {'material_or_function': m, 'expression_class': {'refPath': '/Script/Engine.MaterialExpression' + cls}, 'x': x, 'y': y})['returnValue']
    if props: call(O, 'set_properties', {'instance': e, 'values': json.dumps(props)})
    return e
tex = add('TextureSampleParameter2D', -500, 0, ParameterName='Art', Texture={'refPath': '%s/T_Art_%s.T_Art_%s' % (F, names[0], names[0])})
rough = add('Constant', -300, 200, R=0.6)
print(call(MT, 'connect_to_output', {'expression': tex, 'output_name': 'RGB', 'material_property': 'MP_BaseColor'}))
print(call(MT, 'connect_to_output', {'expression': rough, 'output_name': '', 'material_property': 'MP_Roughness'}))
print('recompile', call(MT, 'recompile', {'material_or_function': m}))
saved.append(BASE)
for n in names:
    mi = 'MI_Art_' + n
    if call(A, 'exists', {'path': F + '/' + mi}).get('returnValue'): call(A, 'delete', {'path': F + '/' + mi})
    inst = call(MI, 'create', {'folder_path': F, 'asset_name': mi, 'parent': {'refPath': BASE + '.M_HK_Art'}})['returnValue']
    print(mi, call(MI, 'set_texture_parameter', {'instance': inst, 'name': 'Art', 'value': {'refPath': '%s/T_Art_%s.T_Art_%s' % (F, n, n)}}))
    saved.append(F + '/' + mi)
print(call(A, 'save_assets', {'asset_paths': saved}))
