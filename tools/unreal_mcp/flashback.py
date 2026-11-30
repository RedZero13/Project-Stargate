"""BP_Flashback: a memory cutscene (docs/narrative/FLASHBACKS.md). When Max comes within Radius (once):
controls lock, the screen fades to black, the view cuts to a camera at MemCam looking at MemLook (a memory set built
off-map in the same level, with its own fog and grade), Line1..Line6 play as subtitles with Voice1..Voice6 for Hold1..6
seconds each while the camera drifts slowly toward MemLook, then it fades to black and cuts back to Max.
Memory sets and triggers are placed by place_flashbacks.py. Refuses to run during PIE."""
import json
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools'; A = 'editor_toolset.toolsets.asset.AssetTools'; O = 'editor_toolset.toolsets.object.ObjectTools'
FB = '/Game/HollowKin/Blueprints/Interactables/BP_Flashback.BP_Flashback'
MAXC = '(Utilities|Casting|CastToBP_Max (Game|GetPlayerPawn 0))'
FADE = lambda a, b, d: '(CameraFades|StartCameraFade :self (Game|GetPlayerCameraManager 0) :FromAlpha %s :ToAlpha %s :Duration %s :bHoldWhenFinished true)' % (a, b, d)
def w(g, dsl):
    r = call(BT, 'write_graph_dsl', {'graph': {'refPath': g}, 'code': dsl}); print(g.split(':')[-1], 'ok' if isinstance(r, dict) and r.get('returnValue') is None else r)
def fn(name, dsl):
    call(BT, 'add_function_graph', {'blueprint': {'refPath': FB}, 'graph_name': name}); w(FB + ':' + name, dsl)
if not call(A, 'exists', {'path': FB.split('.')[0]}).get('returnValue'):
    print(call(BT, 'create', {'folder_path': '/Game/HollowKin/Blueprints/Interactables', 'asset_name': 'BP_Flashback', 'asset_type': {'refPath': '/Script/Engine.Actor'}}))
have = call(BT, 'list_variables', {'blueprint': {'refPath': FB}}).get('returnValue') or []
editable = [('Radius', 'float'), ('MemCam', 'vector'), ('MemLook', 'vector'), ('Title', 'string')] + \
           [('Line%d' % i, 'string') for i in range(1, 7)] + [('Hold%d' % i, 'float') for i in range(1, 7)]
for n, t in editable:
    if n not in have: call(BT, 'add_variable', {'blueprint': {'refPath': FB}, 'name': n, 'type_name': t})
    call(BT, 'set_variable_instance_editable', {'blueprint': {'refPath': FB}, 'variable_name': n, 'instance_editable': True})
for i in range(1, 7):
    if 'Voice%d' % i not in have:
        call(BT, 'add_object_variable', {'blueprint': {'refPath': FB}, 'name': 'Voice%d' % i, 'object_class': {'refPath': '/Script/Engine.SoundBase'}})
    call(BT, 'set_variable_instance_editable', {'blueprint': {'refPath': FB}, 'variable_name': 'Voice%d' % i, 'instance_editable': True})
for n, t in (('Done', 'bool'), ('Playing', 'bool'), ('Step', 'int'), ('SavedMul', 'float')):
    if n not in have: call(BT, 'add_variable', {'blueprint': {'refPath': FB}, 'name': n, 'type_name': t})
if 'Cam' not in have: call(BT, 'add_object_variable', {'blueprint': {'refPath': FB}, 'name': 'Cam', 'object_class': {'refPath': '/Script/Engine.CameraActor'}})
call(BT, 'compile_blueprint', {'blueprint': {'refPath': FB}, 'warnings_as_errors': False})
G = lambda v: '(Variables|Default|Get%s)' % v
def pick(prefix, default):
    e = default
    for i in range(6, 0, -1): e = '(select (== st %d) %s %s)' % (i, G('%s%d' % (prefix, i)), e)
    return e
voice_chain = ''
for i in range(6, 0, -1):
    play = '(Utilities|IsValid %s (:"Is Valid" (Audio|PlaySound2D :Sound %s :VolumeMultiplier 1.0)))' % (G('Voice%d' % i), G('Voice%d' % i))
    voice_chain = '(if (== st %d) %s%s)' % (i, play, (' (else %s)' % voice_chain) if voice_chain else '')

# HUD off during a memory (owner 2026-11-30 test: the objective box, crosshair, ammo ring, touch buttons and tutorial
# cards stayed on screen). Render opacity, except the ammo ring (its per-frame update resets opacity): collapsed, then SetRingShown(HasPistol) on exit.
call(BT, 'add_function_graph', {'blueprint': {'refPath': FB}, 'graph_name': 'FBHud'}); call(BT, 'add_function_param', {'graph': {'refPath': FB + ':FBHud'}, 'param_name': 'Show', 'param_type': 'bool', 'input_param': True})
w(FB + ':FBHud', '''(fn FBHud (Show)
  (bind a (select Show 1.0 0.0))
  (bind m %s
    (:then
      (for fxw (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/HollowKin/UI/Diegetic/WBP_ScreenFX.WBP_ScreenFX_C" :TopLevelOnly true)
        (bind fx (Utilities|Casting|CastToWBP_ScreenFX fxw)
          (:then
            (Widget|SetRenderOpacity :self (Class|WBPScreenFX|GetObjBox :self fx) :InOpacity a)
            (Widget|SetRenderOpacity :self (Class|WBPScreenFX|GetCross :self fx) :InOpacity a)
            (if Show
              (Class|WBPScreenFX|SetRingShown :self fx :Shown (Class|BPMax|GetHasPistol :self m))
              (else (Widget|SetVisibility :self (Class|WBPScreenFX|GetWeaponHUD :self fx) :InVisibility "Collapsed"))))
          (:CastFailed)))
      (Class|BPMax|SetCinematic :self m :bCinematic (not Show))
      (Class|BPMax|SetNextTutT :self m :NextTutT (+ (Utilities|Time|GetGameTimeinSeconds) (select Show 6.0 9999.0)))
      (for w (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/HollowKin/UI/HUD/WBP_TouchHUD.WBP_TouchHUD_C" :TopLevelOnly true)
        (Widget|SetRenderOpacity :self w :InOpacity a))
      (for w (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/HollowKin/UI/HUD/WBP_Tutorial.WBP_Tutorial_C" :TopLevelOnly true)
        (Widget|SetRenderOpacity :self w :InOpacity a))
      (for w (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/HollowKin/UI/HUD/WBP_HUD.WBP_HUD_C" :TopLevelOnly true)
        (Widget|SetRenderOpacity :self w :InOpacity a)))
    (:CastFailed)))''' % MAXC)
fn('FBEnter', '''(fn FBEnter ()
  (bind cam (Utilities|Casting|CastToCameraActor (Game|SpawnActorfromClass :Class "/Script/Engine.CameraActor" :SpawnTransform (Math|Transform|MakeTransform %(c)s (Math|Rotator|FindLookatRotation %(c)s %(l)s)))))
  (Variables|Default|SetCam cam)
  (Game|Player|SetViewTargetwithBlend :self (Game|GetPlayerController 0) :NewViewTarget cam :BlendTime 0.0)
  (Variables|Default|SetPlaying true)
  %(fin)s
  (Audio|PlaySound2D "/Game/HorrorAmbientSFX/HorrorAmbientSFX_cue/AMB_Drone_Beneath_Cue.AMB_Drone_Beneath_Cue" 0.6)
  (Variables|Default|SetStep 0)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FBStep" :Time 1.2 :bLooping false))''' % {'c': G('MemCam'), 'l': G('MemLook'), 'fin': FADE('1.0', '0.0', '1.2')})
fn('FBStep', '''(fn FBStep ()
  (Variables|Default|SetStep (+ (Variables|Default|GetStep) 1))
  (bind st (Variables|Default|GetStep))
  (bind msg %s)
  (bind hold %s)
  (bind m %s
    (:then
      (if (and (<= st 6) (not (Utilities|String|EqualExactly(String) msg "")))
        (Class|BPMax|Notify :self m :Msg msg :Seconds (- hold 0.2))
        (Class|BPMax|HKLog :self m :Msg (Utilities|String|Append "FLASHBACK line " msg))
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FBStep" :Time hold :bLooping false)
        %s
        (else
          %s
          (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FBExit" :Time 1.1 :bLooping false))))
    (:CastFailed)))''' % (pick('Line', '""'), pick('Hold', '4.0'), MAXC, voice_chain, FADE('0.0', '1.0', '1.0')))
fn('FBExit', '''(fn FBExit ()
  (Variables|Default|SetPlaying false)
  (bind m %s
    (:then
      (Game|Player|SetViewTargetwithBlend :self (Game|GetPlayerController 0) :NewViewTarget m :BlendTime 0.0)
      (Input|EnableInput :self m :PlayerController (Game|GetPlayerController 0))
      (Class|BPMax|SetDmgMul :self m :DmgMul (Variables|Default|GetSavedMul))
      (Class|BPMax|HKLog :self m :Msg "FLASHBACK end")
      (CallFunction|FBHud :Show true)
      %s
      (Actor|DestroyActor :self (Variables|Default|GetCam)))
    (:CastFailed)))''' % (MAXC, FADE('1.0', '0.0', '1.2')))
w(FB + ':EventGraph', '''(event EventTick (DeltaSeconds)
  (if (Variables|Default|GetPlaying)
    (Transformation|SetActorLocation (Variables|Default|GetCam) (Math|Interpolation|VInterptoConstant (Transformation|GetActorLocation (Variables|Default|GetCam)) %(l)s DeltaSeconds 6.0) false false)
    (else
      (bind m %(m)s
        (:then
          (if (and (and (not (Variables|Default|GetDone)) (> (Utilities|Time|GetGameTimeinSeconds) 2.5)) (< (Transformation|GetDistanceTo self m) (Variables|Default|GetRadius)))
            (Variables|Default|SetDone true)
            (Class|BPMax|HKLog :self m :Msg (Utilities|String|Append "FLASHBACK start " (Variables|Default|GetTitle)))
            (Input|DisableInput :self m :PlayerController (Game|GetPlayerController 0))
            (Variables|Default|SetSavedMul (Class|BPMax|GetDmgMul :self m))
            (Class|BPMax|SetDmgMul :self m :DmgMul 0.0)
            (CallFunction|FBHud :Show false)
            %(fout)s
            (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "FBEnter" :Time 0.9 :bLooping false)))
        (:CastFailed)))))''' % {'l': G('MemLook'), 'm': MAXC, 'fout': FADE('0.0', '1.0', '0.8')})
cdo = call(BT, 'get_default_object', {'blueprint': {'refPath': FB}})['returnValue']
call(O, 'set_properties', {'instance': cdo, 'values': json.dumps({'Radius': 300.0, **{'Hold%d' % i: 4.0 for i in range(1, 7)}})})
print(call(BT, 'compile_blueprint', {'blueprint': {'refPath': FB}, 'warnings_as_errors': False}))
print(call(A, 'save_assets', {'asset_paths': [FB.split('.')[0]]}))
