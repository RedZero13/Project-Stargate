"""Atmosphere pass (2026-11-29), after the owner's mood references: graded colour, volumetric haze that catches the
lamps, vignette and grain. Per level, in the existing unbound post-process volume (exposure from lighting_pass.py is
kept) plus an exponential height fog with volumetric fog (added if missing, tag HKAtmos) and stronger volumetric
scattering on every point / spot light so beams and halos show in the haze.
  City         wet night: cold blue-teal shadows, warm sodium highlights, denser haze
  Clinic       warm, slightly grimy; light haze
  Containment  cold teal
  Wards        sickly green fog, teal shadows
  Deep Labs    red emergency grade, heavy haze
usage: python3 atmosphere.py [Lvl_Name ...]   (default: all). Refuses to run during PIE."""
import sys, json
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
S = 'editor_toolset.toolsets.scene.SceneTools'; O = 'editor_toolset.toolsets.object.ObjectTools'; AT = 'editor_toolset.toolsets.actor.ActorTools'
A = 'editor_toolset.toolsets.asset.AssetTools'
V4 = lambda x, y, z, w=1.0: {'x': x, 'y': y, 'z': z, 'w': w}
MOOD = {   # tint (shadows gain, highlights gain), saturation, contrast, fog colour, fog density, volumetric scattering, vignette
    'Lvl_City': dict(sh=V4(0.82, 0.95, 1.12), hi=V4(1.08, 0.98, 0.86), sat=0.9, con=1.12, fog=(0.05, 0.07, 0.09), dens=0.035, vol=2.5, vig=0.55),
    'Lvl_Clinic': dict(sh=V4(0.92, 0.98, 1.0), hi=V4(1.06, 1.0, 0.9), sat=0.88, con=1.08, fog=(0.07, 0.065, 0.055), dens=0.012, vol=1.6, vig=0.45),
    'Lvl_ContainmentWing': dict(sh=V4(0.85, 1.0, 1.05), hi=V4(0.95, 1.02, 1.03), sat=0.8, con=1.12, fog=(0.04, 0.06, 0.06), dens=0.02, vol=2.0, vig=0.55),
    'Lvl_Wards': dict(sh=V4(0.86, 1.04, 0.95), hi=V4(0.98, 1.05, 0.9), sat=0.78, con=1.12, fog=(0.04, 0.07, 0.05), dens=0.025, vol=2.2, vig=0.55),
    'Lvl_DeepLabs': dict(sh=V4(1.08, 0.78, 0.78), hi=V4(1.12, 0.9, 0.85), sat=0.85, con=1.15, fog=(0.09, 0.02, 0.02), dens=0.03, vol=2.6, vig=0.6),
}
PATH = {'Lvl_City': 'City/Lvl_City', 'Lvl_Clinic': 'Clinic/Lvl_Clinic', 'Lvl_ContainmentWing': 'Containment/Lvl_ContainmentWing',
        'Lvl_Wards': 'Wards/Lvl_Wards', 'Lvl_DeepLabs': 'Deep/Lvl_DeepLabs'}
def find_all(name=''):
    for _ in range(5):
        try: return call(S, 'find_actors', {'name': name, 'tag': '', 'collision_channels': []})['returnValue']
        except Exception: pass
    return []
for lv in (sys.argv[1:] or list(MOOD)):
    md = MOOD[lv]
    call(A, 'save_assets', {'asset_paths': []}); call(S, 'load_level', {'level_path': '/Game/HollowKin/Maps/' + PATH[lv]})
    if not str(call(S, 'get_current_level', {})['returnValue']).endswith(lv): print('could not open', lv); continue
    # ---- grade ----
    for a in find_all('PostProcess'):
        st = json.loads(call(O, 'get_properties', {'instance': a, 'properties': ['Settings']})['returnValue'])['Settings']
        st.update({'bOverride_ColorGainShadows': True, 'colorGainShadows': md['sh'], 'bOverride_ColorGainHighlights': True, 'colorGainHighlights': md['hi'],
                   'bOverride_ColorSaturation': True, 'colorSaturation': V4(md['sat'], md['sat'], md['sat']),
                   'bOverride_ColorContrast': True, 'colorContrast': V4(md['con'], md['con'], md['con']),
                   'bOverride_VignetteIntensity': True, 'vignetteIntensity': md['vig'],
                   'bOverride_FilmGrainIntensity': True, 'filmGrainIntensity': 0.18,
                   'bOverride_BloomIntensity': True, 'bloomIntensity': 0.9,
                   'bOverride_SceneFringeIntensity': True, 'sceneFringeIntensity': 0.6})
        print(lv, 'grade', call(O, 'set_properties', {'instance': a, 'values': json.dumps({'Settings': st})}).get('returnValue'))
    # ---- fog ----
    fogs = [a for a in find_all('Fog') if 'ExponentialHeightFog' in a['refPath']]
    if not fogs:
        f = call(S, 'add_to_scene_from_class', {'actor_type': {'refPath': '/Script/Engine.ExponentialHeightFog'}, 'name': 'HK_Fog',
                                                'xform': {'location': {'x': 0, 'y': 0, 'z': -12000}}})['returnValue']
        call(AT, 'add_tag', {'actor': f, 'tag': 'HKAtmos'}); fogs = [f]
    for f in fogs:
        comp = {'refPath': f['refPath'] + '.HeightFogComponent0'}
        c = md['fog']
        r = call(O, 'set_properties', {'instance': comp, 'values': json.dumps({
            'FogDensity': md['dens'], 'FogHeightFalloff': 0.001, 'FogInscatteringLuminance': {'r': c[0], 'g': c[1], 'b': c[2], 'a': 1},
            'bEnableVolumetricFog': True, 'VolumetricFogScatteringDistribution': 0.6, 'VolumetricFogExtinctionScale': 1.4,
            'VolumetricFogAlbedo': {'r': 230, 'g': 230, 'b': 230, 'a': 255}, 'VolumetricFogDistance': 4500.0})})
        print(lv, 'fog', r.get('returnValue') if isinstance(r, dict) else str(r)[:200])
    # ---- lights scatter into the haze ----
    n = 0
    for a in find_all():
        cls = a['refPath'].split('.')[-1]
        if not (cls.startswith('PointLight') or cls.startswith('SpotLight')): continue
        comp = {'refPath': a['refPath'] + '.LightComponent0'}
        r = call(O, 'set_properties', {'instance': comp, 'values': json.dumps({'VolumetricScatteringIntensity': md['vol']})})
        if isinstance(r, dict) and r.get('returnValue'): n += 1
    print(lv, 'lights scattering', n)
    print(call(A, 'save_assets', {'asset_paths': []}))
