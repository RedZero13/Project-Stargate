"""Flashbacks (docs/narrative/FLASHBACKS.md): builds each memory set off-map in its level and places a BP_Flashback
trigger on Max's path. A set is a black enclosure (keeps level light out), its dressing, practical lights, a local fog
volume in the memory's colour and a bounded post-process volume (grade, exposure, grain) that only the memory camera
is inside. Everything is tagged HKFlash (re-runnable: old pieces are removed first).
  1 carousel  B1  Lvl_ContainmentWing  at the Hollow Child       red fog, the swing ride turning, young Max watching
  2 train     B3  Lvl_Wards            mid corridor               the Dekogon carriage (dumped by dump_set.py), night
  3 letter    B8  Lvl_Wards            east corridor              kitchen table, one bulb, the letter
  4 torch     B10 Lvl_DeepLabs         mid corridor               white cell, Emilia, her drawing, the figure in the corner
  5 dorm      B13 Lvl_DeepLabs         mid corridor               five beds, the children, a torch sweeping
  6 always    B15 Lvl_DeepLabs         before the cells           the carousel again in cold blue, Emilia watching
usage: python3 place_flashbacks.py [carousel train ...]  (default: all). Refuses to run during PIE.
Needs: BP_Flashback (flashback.py), VO_flash_* imported, data/train_demo.json (dump_set.py)."""
import sys, os, json, wave, math
from ui_lib import call, O
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
S = 'editor_toolset.toolsets.scene.SceneTools'; AT = 'editor_toolset.toolsets.actor.ActorTools'; A = 'editor_toolset.toolsets.asset.AssetTools'
D = os.path.dirname(os.path.abspath(__file__)); VODIR = os.path.join(D, '../voice/out/vo')
FB = '/Game/HollowKin/Blueprints/Interactables/BP_Flashback.BP_Flashback'
CUBE = '/Engine/BasicShapes/Cube.Cube'; BLACK = '/Game/HollowKin/Materials/Surfaces/MI_Solid_PlasticBlack.MI_Solid_PlasticBlack'
CAROUSEL = '/Game/Fab/ed3896a4-a964-4293-88fb-1f6d966a06f9/rollercoaster/StaticMeshes/rollercoaster.rollercoaster'
CAR_C = (182, -382, -452)      # carousel mesh: centre x/y and lowest z (its pivot is off-centre)
CHILD = '/Game/HollowKin/Blueprints/Props/BP_Child.BP_Child'; EMILIA = '/Game/HollowKin/Blueprints/Props/BP_Emilia.BP_Emilia'
HH = '/Game/Horror_Hospital/Meshes/'; RS = '/Game/RestaurantScene/Meshes/'
LV = {'Lvl_ContainmentWing': 'Containment/Lvl_ContainmentWing', 'Lvl_Wards': 'Wards/Lvl_Wards', 'Lvl_DeepLabs': 'Deep/Lvl_DeepLabs'}
GAIN = 5.0   # set lights are written at 'mood' values; the levels' lamps run 80-180 cd, so scale to match their exposure
R = lambda p: p if '.' in p.split('/')[-1] else p + '.' + p.split('/')[-1]

def secs(vo):
    with wave.open(os.path.join(VODIR, 'VO_%s.wav' % vo)) as w: return w.getnframes() / float(w.getframerate())

class Set:
    def __init__(self, key, origin):
        self.key, self.o = key, origin
    def tag(self, a, label):
        call(AT, 'add_tag', {'actor': a, 'tag': 'HKFlash'}); call(AT, 'set_label', {'actor': a, 'label': 'FB_%s_%s' % (self.key, label)})
        call(S, 'set_actor_folder', {'actor': a, 'folder_path': 'Flashbacks/' + self.key})
        return a
    def mesh(self, path, label, x, y, z, yaw=0.0, scale=(1, 1, 1), mats=(), pitch=0.0, roll=0.0, movable=False):
        ox, oy, oz = self.o
        a = call(S, 'add_to_scene_from_asset', {'asset_path': R(path), 'name': 'FB_%s_%s' % (self.key, label), 'xform': {
            'location': {'x': ox + x, 'y': oy + y, 'z': oz + z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': roll},
            'scale': {'x': scale[0], 'y': scale[1], 'z': scale[2]}}})
        a = a.get('returnValue') if isinstance(a, dict) else None
        if not a: print('  FAIL', label, path); return None
        comp = {'refPath': a['refPath'] + '.StaticMeshComponent0'}
        props = {}
        if mats: props['OverrideMaterials'] = [{'refPath': R(m)} if m else None for m in mats]
        if movable: props['Mobility'] = 'Movable'
        if props: call(O, 'set_properties', {'instance': comp, 'values': json.dumps(props)})
        return self.tag(a, label)
    def actor(self, cls, label, x, y, z, yaw=0.0, scale=1.0):
        ox, oy, oz = self.o
        a = call(S, 'add_to_scene_from_asset', {'asset_path': cls, 'name': 'FB_%s_%s' % (self.key, label), 'xform': {
            'location': {'x': ox + x, 'y': oy + y, 'z': oz + z}, 'rotation': {'pitch': 0, 'yaw': yaw, 'roll': 0}, 'scale': {'x': scale, 'y': scale, 'z': scale}}})
        a = a.get('returnValue') if isinstance(a, dict) else None
        return self.tag(a, label) if a else print('  FAIL', label, cls)
    def cls(self, klass, label, x, y, z, pitch=0.0, yaw=0.0, scale=(1, 1, 1)):
        ox, oy, oz = self.o
        a = call(S, 'add_to_scene_from_class', {'actor_type': {'refPath': klass}, 'name': 'FB_%s_%s' % (self.key, label), 'xform': {
            'location': {'x': ox + x, 'y': oy + y, 'z': oz + z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0},
            'scale': {'x': scale[0], 'y': scale[1], 'z': scale[2]}}})
        a = a.get('returnValue') if isinstance(a, dict) else None
        return self.tag(a, label) if a else print('  FAIL', label, klass)
    def light(self, label, x, y, z, col, cd, radius, spot=None, scatter=3.0, shadows=True, movable=False):
        a = self.cls('/Script/Engine.SpotLight' if spot else '/Script/Engine.PointLight', label, x, y, z,
                     pitch=spot[0] if spot else 0.0, yaw=spot[1] if spot else 0.0)
        if not a: return None
        p = {'Intensity': cd * GAIN, 'IntensityUnits': 'Candelas', 'LightColor': {'r': int(col[0] * 255), 'g': int(col[1] * 255), 'b': int(col[2] * 255), 'a': 255},
             'AttenuationRadius': radius, 'VolumetricScatteringIntensity': scatter, 'CastShadows': shadows, 'Mobility': 'Movable'}
        if spot: p.update({'OuterConeAngle': spot[2], 'InnerConeAngle': spot[2] * 0.6})
        call(O, 'set_properties', {'instance': {'refPath': a['refPath'] + '.LightComponent0'}, 'values': json.dumps(p)})
        return a
    def box(self, sx, sy, sz, mat=BLACK, floor_mat=None):
        """Closed room centred on the origin (inside sx * sy, floor at z 0, ceiling at sz), 50 cm slabs."""
        t = 50
        for label, x, y, z, a, b, c, m in (('Floor', 0, 0, -t / 2, sx + 2 * t, sy + 2 * t, t, floor_mat or mat), ('Ceil', 0, 0, sz + t / 2, sx + 2 * t, sy + 2 * t, t, mat),
                                         ('WallN', 0, sy / 2 + t / 2, sz / 2, sx + 2 * t, t, sz, mat), ('WallS', 0, -sy / 2 - t / 2, sz / 2, sx + 2 * t, t, sz, mat),
                                         ('WallE', sx / 2 + t / 2, 0, sz / 2, t, sy, sz, mat), ('WallW', -sx / 2 - t / 2, 0, sz / 2, t, sy, sz, mat)):
            self.mesh(CUBE, label, x, y, z, scale=(a / 100, b / 100, c / 100), mats=[m])
    def fog(self, sx, sy, sz, col, ext=1.2, emissive=0.0):
        a = self.cls('/Script/Engine.LocalFogVolume', 'Fog', 0, 0, sz / 2, scale=(sx / 100, sy / 100, sz / 100))
        if a:
            call(O, 'set_properties', {'instance': {'refPath': a['refPath'] + '.LocalFogVolumeComponent'}, 'values': json.dumps({
                'RadialFogExtinction': ext, 'HeightFogExtinction': ext * 0.6, 'HeightFogFalloff': 600.0,
                'FogAlbedo': {'r': int(col[0] * 255), 'g': int(col[1] * 255), 'b': int(col[2] * 255), 'a': 255},
                'FogEmissive': {'r': col[0] * emissive, 'g': col[1] * emissive, 'b': col[2] * emissive, 'a': 1}})})
    def grade(self, sx, sy, sz, sh, hi, sat=0.8, con=1.15, ev=0.0, temp=6500.0):
        a = self.cls('/Script/Engine.PostProcessVolume', 'Grade', 0, 0, sz / 2, scale=(sx / 200, sy / 200, sz / 200))
        if not a: return
        st = json.loads(call(O, 'get_properties', {'instance': a, 'properties': ['Settings']})['returnValue'])['Settings']
        V = lambda v: {'x': v[0], 'y': v[1], 'z': v[2], 'w': 1.0}
        st.update({'bOverride_ColorGainShadows': True, 'colorGainShadows': V(sh), 'bOverride_ColorGainHighlights': True, 'colorGainHighlights': V(hi),
                   'bOverride_ColorSaturation': True, 'colorSaturation': V((sat, sat, sat)), 'bOverride_ColorContrast': True, 'colorContrast': V((con, con, con)),
                   'bOverride_VignetteIntensity': True, 'vignetteIntensity': 0.85, 'bOverride_FilmGrainIntensity': True, 'filmGrainIntensity': 0.35,
                   'bOverride_BloomIntensity': True, 'bloomIntensity': 1.4, 'bOverride_SceneFringeIntensity': True, 'sceneFringeIntensity': 1.5,
                   'bOverride_WhiteTemp': True, 'whiteTemp': temp, 'bOverride_AutoExposureBias': True, 'autoExposureBias': ev + 1.0,   # +1 stop: the first PIE test read too dark
                   'bOverride_DepthOfFieldFstop': True, 'depthOfFieldFstop': 2.0, 'bOverride_DepthOfFieldFocalDistance': True, 'depthOfFieldFocalDistance': 450.0})
        call(O, 'set_properties', {'instance': a, 'values': json.dumps({'Settings': st, 'bUnbound': False, 'Priority': 50.0, 'BlendRadius': 10.0})})
    def spin(self, a, yaw_rate):
        call(AT, 'add_component', {'owner': a, 'component_type': {'refPath': '/Script/Engine.RotatingMovementComponent'}, 'name': 'Spin'})
        call(O, 'set_properties', {'instance': {'refPath': a['refPath'] + '.Spin'}, 'values': json.dumps({'RotationRate': {'pitch': 0, 'yaw': yaw_rate, 'roll': 0}})})

# ---------------------------------------------------------------- the memory sets (each returns (cam, look) relative to its origin)
def carousel_set(s, cold=False):
    W = 3600
    s.box(W, W, 1800)
    col = (0.55, 0.7, 1.0) if cold else (1.0, 0.18, 0.12)
    c = s.mesh(CAROUSEL, 'Carousel', -CAR_C[0], -CAR_C[1], -CAR_C[2], movable=True)
    if c: s.spin(c, 9.0 if cold else 16.0)
    bulb = (0.75, 0.85, 1.0) if cold else (1.0, 0.72, 0.42)
    for k in range(10):   # string lights on poles round the ride
        a = 2 * math.pi * k / 10; x, y = 1050 * math.cos(a), 1050 * math.sin(a)
        s.mesh(CUBE, 'Pole%d' % k, x, y, 210, scale=(0.08, 0.08, 4.2), mats=[BLACK])
        s.light('Bulb%d' % k, x, y, 430, bulb, 6.0 if cold else 9.0, 900, scatter=4.0, shadows=False)
    s.light('Key', 0, 0, 1500, col, 520.0 if not cold else 300.0, 2600, spot=(-90, 0, 38), scatter=5.0)
    s.light('Rim', -1500, 900, 300, col, 120.0, 2400, spot=(-5, -30, 30), scatter=5.0)
    s.fog(W, W, 1800, col, ext=0.9 if cold else 1.4, emissive=0.04 if cold else 0.12)   # red haze glows (first test read too faint)
    s.grade(W, W, 1800, (1.1, 0.75, 0.75) if not cold else (0.75, 0.9, 1.15), (1.1, 0.85, 0.8) if not cold else (0.85, 0.95, 1.1), sat=0.75, ev=0.5,
            temp=4800.0 if not cold else 9000.0)
    who = EMILIA if cold else CHILD          # the one left watching: young Max (red), then Emilia (blue)
    s.actor(who, 'Watcher', 0, -1150, 2, yaw=90.0, scale=1.0 if cold else 1.12)
    return (60, -1650, 150), (0, 0, 380)

def train_set(s):
    items = json.load(open(os.path.join(D, 'data/train_demo.json')))
    s.box(5200, 2000, 1000, floor_mat=BLACK)   # the demo floor sits at z -243; everything else is the carriage
    oz = 250
    for i, it in enumerate(items):
        if it.get('label') == 'Floor': continue
        xf = it['xf']; l = xf['location']; r = xf['rotation']; sc = xf['scale']
        args = (l['x'], l['y'], l['z'] + oz)
        if it.get('mesh'):
            s.mesh(it['mesh'], 'm%d' % i, *args, yaw=r['yaw'], pitch=r['pitch'], roll=r['roll'], scale=(sc['x'], sc['y'], sc['z']), mats=[m for m in it.get('mats') or []])
        elif it.get('light'):
            L = it['light']; c = L.get('LightColor') or {'r': 1, 'g': 1, 'b': 1}
            spot = (r['pitch'], r['yaw'], L.get('OuterConeAngle') or 60) if it['class'].endswith('SpotLight') else None
            fl = 0.2 if i % 4 else 0.04             # night: strip lights dim, a few nearly dead (first PIE test read as daytime)
            s.light('l%d' % i, *args, (c['r'], c['g'] * 0.97, c['b']), (L.get('Intensity') or 10) * fl, L.get('AttenuationRadius') or 500, spot=spot, scatter=2.0, shadows=False)
        elif it.get('decal'):
            a = s.cls('/Script/Engine.DecalActor', 'd%d' % i, *args, pitch=r['pitch'], yaw=r['yaw'], scale=(sc['x'], sc['y'], sc['z']))
            if a: call(O, 'set_properties', {'instance': {'refPath': a['refPath'] + '.NewDecalComponent'}, 'values': json.dumps({'DecalMaterial': {'refPath': it['decal']}, 'DecalSize': it.get('size')})})
        elif it['class'].startswith('/Game/'):
            bp = it['class'][:-2] if it['class'].endswith('_C') else it['class']
            a = s.actor(bp.rsplit('.', 1)[0] + '.' + bp.rsplit('.', 1)[1], 'b%d' % i, *args, yaw=r['yaw'])
            if a and (sc['x'], sc['y'], sc['z']) != (1, 1, 1): call(AT, 'set_actor_transform', {'actor': a, 'worldspace': True, 'xform': {'location': {'x': s.o[0] + args[0], 'y': s.o[1] + args[1], 'z': s.o[2] + args[2]}, 'rotation': r, 'scale': sc}})
    s.light('Night', 1100, 0, oz + 230, (0.45, 0.6, 1.0), 4.0, 900, scatter=2.0)
    s.fog(5200, 2000, 1000, (0.35, 0.45, 0.6), ext=0.25)
    s.grade(5200, 2000, 1000, (0.72, 0.9, 1.15), (0.95, 0.97, 1.05), sat=0.55, ev=-0.8, temp=9500.0)
    s.actor(EMILIA, 'Em', 300, 120, oz - 46, yaw=180.0, scale=0.88)       # in the window seat, half lost in the dark
    return (760, -20, oz + 95), (-300, 60, oz + 60)

def letter_set(s):
    W = 700
    s.box(W, W, 320, mat='/Game/HollowKin/Materials/MI_HK_Wall', floor_mat='/Game/HollowKin/Materials/Surfaces/MI_HK_WoodDark')
    s.mesh(RS + 'SM_Table', 'Table', 0, 0, 0)
    s.mesh(RS + 'SM_Chair', 'Chair', 0, -75, 0, yaw=0.0)
    s.mesh(RS + 'SM_Chair', 'Chair2', 85, 40, 0, yaw=205.0)
    s.mesh(HH + 'SM_Paper_01_v02', 'Letter', 5, -12, 80, yaw=12.0)
    s.mesh(HH + 'SM_Paper_02_v01', 'Envelope', -32, 10, 80, yaw=-30.0)
    s.mesh('/Game/HollowKin/Props/SM_HK_PendantLamp', 'Bulb', 0, 0, 320)
    s.light('BulbLight', 0, 0, 180, (1.0, 0.78, 0.5), 30.0, 700, scatter=3.0)
    s.light('Window', -330, 200, 210, (0.4, 0.55, 0.9), 3.0, 600, scatter=2.0, shadows=False)
    s.light('Fill', 150, -150, 250, (0.8, 0.7, 0.6), 3.0, 600, scatter=0.0, shadows=False)
    s.fog(W, W, 320, (0.5, 0.45, 0.35), ext=0.5)
    s.grade(W, W, 320, (0.85, 0.9, 1.05), (1.1, 0.95, 0.8), sat=0.65, ev=0.2, temp=5200.0)
    return (-150, -190, 150), (5, -12, 80)

def torch_set(s):
    W = 450
    s.box(W, W, 300, mat='/Game/HollowKin/Materials/MI_HK_Ceiling', floor_mat='/Game/HollowKin/Materials/MI_HK_Ceiling')
    s.mesh(CUBE, 'Drawing', 0, W / 2 - 1, 150, scale=(1.2, 0.01, 0.9), mats=['/Game/HollowKin/Materials/Art/MI_Art_kid_lantern'])
    s.actor(EMILIA, 'Em', 0, 90, 2, yaw=90.0, scale=0.92)
    s.actor(CHILD, 'Figure', -175, 160, 2, yaw=-30.0, scale=1.3)          # the dark figure in the corner
    s.mesh(HH + 'SM_Bed_01_v03', 'Bed', 210, -200, 0, yaw=90.0)
    s.light('Slit', -W / 2 + 10, -120, 120, (0.95, 0.95, 1.0), 40.0, 700, spot=(0, 0, 6), scatter=6.0)
    s.light('Drawing', 0, 0, 280, (1.0, 0.9, 0.75), 6.0, 400, spot=(-55, 90, 30), scatter=2.0)
    s.light('Fill', 0, -100, 250, (0.75, 0.82, 1.0), 20.0, 600, scatter=0.0, shadows=False)   # white cell should read white
    s.fog(W, W, 300, (0.8, 0.85, 0.9), ext=0.6)
    s.grade(W, W, 300, (0.85, 0.95, 1.05), (1.0, 1.0, 1.0), sat=0.4, con=1.25, ev=0.5, temp=7000.0)
    return (0, -150, 120), (0, W / 2, 150)

def dorm_set(s):
    W, Dp = 1200, 700
    s.box(W, Dp, 320, mat='/Game/HollowKin/Materials/MI_HK_Wall', floor_mat='/Game/HollowKin/Materials/MI_HK_Ceiling')
    kids = [(CHILD, 1.0), (CHILD, 0.9), (EMILIA, 0.9), (CHILD, 0.95), (CHILD, 0.85)]
    for k, (who, sc) in enumerate(kids):
        x = -440 + 220 * k
        s.mesh(HH + 'SM_Bed_01_v03', 'Bed%d' % k, x + 50, 200, 0, yaw=180.0)
        s.actor(who, 'Kid%d' % k, x, 40, 2, yaw=-90.0, scale=sc)
        for e in (-4, 4):     # faint eyes in the dark
            s.light('Eye%d_%d' % (k, e), x + e, 25, 2 + 128 * sc, (1.0, 0.95, 0.7), 0.4, 60, scatter=0.0, shadows=False)
    t = s.light('Torch', 0, -320, 200, (1.0, 0.92, 0.8), 120.0, 1600, spot=(-12, 90, 12), scatter=6.0)   # the nurse's torch sweeping round
    if t: s.spin(t, 35.0)
    s.light('Fill', 0, 0, 290, (0.5, 0.6, 0.9), 5.0, 900, scatter=0.0, shadows=False)
    s.fog(W, Dp, 320, (0.35, 0.4, 0.55), ext=0.7)
    s.grade(W, Dp, 320, (0.8, 0.9, 1.15), (1.0, 1.0, 0.95), sat=0.55, ev=0.4, temp=8000.0)
    return (0, -300, 110), (0, 100, 90)

FLASH = [
    dict(key='carousel', level='Lvl_ContainmentWing', at='HollowChild', radius=700, origin=(-60000, 0, 0), build=carousel_set,
         title="MILLBROOK COUNTY FAIR. NINE YEARS AGO.",
         lines=[('EM, 6', 'carousel_1'), ('MAX, 12', 'carousel_2'), ('EM', 'carousel_3'), ('MAX', 'carousel_4')]),
    dict(key='train', level='Lvl_Wards', at=(2000, 0, -1500 + 90), radius=300, origin=(-60000, 0, -1500), build=train_set,
         title="THE NIGHT TRAIN. FOUR YEARS AGO. THE DAY OF THEIR MOTHER'S FUNERAL.",
         lines=[('MAX, 17', 'train_1'), ('SOCIAL WORKER', 'train_2'), ('MAX', 'train_3')]),
    dict(key='letter', level='Lvl_Wards', at=(3600, 0, -9000 + 90), radius=300, origin=(-60000, 8000, -9000), build=letter_set,
         title="SIX DAYS AGO.",
         lines=[('MAX', 'letter_1'), ('MAX', 'letter_2')]),
    dict(key='torch', level='Lvl_DeepLabs', at=(2000, 0, -2000 + 90), radius=300, origin=(-60000, 0, -2000), build=torch_set,
         title="CELL L-03. EMILIA.",
         lines=[('EMILIA', 'torch_1'), ('NURSE', 'torch_2'), ('EMILIA', 'torch_3')]),
    dict(key='dorm', level='Lvl_DeepLabs', at=(2000, 0, -6500 + 90), radius=300, origin=(-60000, 8000, -6500), build=dorm_set,
         title="THE CHILDREN'S DORM. LIGHTS OUT.",
         lines=[('SOFI', 'dorm_1'), ('THEO', 'dorm_2'), ('EMILIA', 'dorm_3')]),
    dict(key='always', level='Lvl_DeepLabs', at=(2600, 0, -9500 + 90), radius=300, origin=(-60000, 16000, -9500),
         build=lambda s: carousel_set(s, cold=True), title="EMILIA.",
         lines=[('EMILIA', 'always_1'), ('EMILIA', 'always_2')]),
]
sys.path.insert(0, os.path.join(D, '../voice'))
import lines as _L
TEXT = {k: v[2] for k, v in _L.LINES.items()}

want = sys.argv[1:] or [f['key'] for f in FLASH]
for lv in LV:
    todo = [f for f in FLASH if f['level'] == lv and f['key'] in want]
    if not todo: continue
    call(A, 'save_assets', {'asset_paths': []}); call(S, 'load_level', {'level_path': '/Game/HollowKin/Maps/' + LV[lv]})
    if not str(call(S, 'get_current_level', {})['returnValue']).endswith(lv): print('could not open', lv); continue
    for f in todo:
        for old in call(S, 'find_actors', {'name': 'FB_%s_' % f['key'], 'tag': 'HKFlash', 'collision_channels': []})['returnValue']:
            call(S, 'remove_from_scene', {'actor': old})
        s = Set(f['key'], f['origin'])
        cam, look = f['build'](s)
        at = f['at']
        if isinstance(at, str):
            hits = call(S, 'find_actors', {'name': at, 'tag': '', 'collision_channels': []})['returnValue']
            if not hits: print(f['key'], 'no', at, 'in level'); continue
            l = call(AT, 'get_actor_transform', {'actor': hits[0]})['returnValue']['location']; at = (l['x'], l['y'], l['z'])
        ox, oy, oz = f['origin']
        props = {'Radius': float(f['radius']), 'Title': f['title'],
                 'MemCam': {'x': ox + cam[0], 'y': oy + cam[1], 'z': oz + cam[2]}, 'MemLook': {'x': ox + look[0], 'y': oy + look[1], 'z': oz + look[2]},
                 'Line1': f['title'], 'Hold1': 3.6}
        for n, (who, vo) in enumerate(f['lines'], start=2):
            props['Line%d' % n] = '%s:  %s' % (who, TEXT['flash_' + vo])
            props['Hold%d' % n] = round(secs('flash_' + vo) + 0.9, 2)
            props['Voice%d' % n] = {'refPath': '/Game/HollowKin/Audio/VO/VO_flash_%s.VO_flash_%s' % (vo, vo)}
        for n in range(len(f['lines']) + 2, 7): props['Line%d' % n] = ''
        trig = call(S, 'add_to_scene_from_asset', {'asset_path': FB, 'name': 'FB_%s_Trigger' % f['key'],
                                                    'xform': {'location': {'x': at[0], 'y': at[1], 'z': at[2]}}})['returnValue']
        r = call(O, 'set_properties', {'instance': trig, 'values': json.dumps(props)})
        s.tag(trig, 'Trigger')
        print(f['key'], 'set + trigger at', [round(v) for v in at], r.get('returnValue') if isinstance(r, dict) else str(r)[:200])
    print(lv, 'save', call(A, 'save_assets', {'asset_paths': []}))
