"""Aim assist (owner 2026-11-30: 'add aim assist, auto aim'). Only while Max aims the pistol; never at the Hollow
Children (sparing them is a choice) - targets are BP_HollowDrone and its children (guards, nurses, elites), alive, in
line of sight, within 28 m.
- Auto-aim snap: for 0.22 s after raising the gun the camera swings onto the nearest target within 30 degrees of the
  crosshair (fast).
- Aim assist (pull): while aiming, a target within the assist cone draws the crosshair gently toward its chest.
  iPad (touch): 12 degree cone, strong pull. Mac / controller: 6 degree cone, light pull.
- Off switch: BP_Max.bAimAssist (default on); the Settings page can drive it later.
BP_Max.AimAssistTick runs on a 60 Hz looping timer started at level start (AddTouchHUD, every platform).
Refuses to run during PIE."""
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools'; A = 'editor_toolset.toolsets.asset.AssetTools'; O = 'editor_toolset.toolsets.object.ObjectTools'
MAX = '/Game/HollowKin/Blueprints/Player/BP_Max.BP_Max'
DRONE = '/Game/HollowKin/Blueprints/AI/BP_HollowDrone.BP_HollowDrone_C'
RANGE, SNAP_T, SNAP_CONE, SNAP_SPEED = 2800.0, 0.22, 30.0, 18.0
CONE_TOUCH, SPEED_TOUCH, CONE_PC, SPEED_PC, DT = 12.0, 6.0, 6.0, 2.5, 1.0 / 60
def w(name, dsl, params=()):
    call(BT, 'add_function_graph', {'blueprint': {'refPath': MAX}, 'graph_name': name})
    for pn, pt in params: call(BT, 'add_function_param', {'graph': {'refPath': MAX + ':' + name}, 'param_name': pn, 'param_type': pt, 'input_param': True})
    r = call(BT, 'write_graph_dsl', {'graph': {'refPath': MAX + ':' + name}, 'code': dsl}); print(name, 'ok' if isinstance(r, dict) and r.get('returnValue') is None else r)
have = call(BT, 'list_variables', {'blueprint': {'refPath': MAX}}).get('returnValue') or []
for n, t in (('WasAiming', 'bool'), ('SnapUntil', 'float'), ('BestAng', 'float'), ('bAimAssist', 'bool')):
    if n not in have: call(BT, 'add_variable', {'blueprint': {'refPath': MAX}, 'name': n, 'type_name': t})
if 'AssistTarget' not in have:
    call(BT, 'add_object_variable', {'blueprint': {'refPath': MAX}, 'name': 'AssistTarget', 'object_class': {'refPath': '/Script/Engine.Actor'}})
call(BT, 'compile_blueprint', {'blueprint': {'refPath': MAX}, 'warnings_as_errors': False})
cdo = call(BT, 'get_default_object', {'blueprint': {'refPath': MAX}})['returnValue']
call(O, 'set_properties', {'instance': cdo, 'values': '{"bAimAssist": true}'})
w('FindAimTarget', '''(fn FindAimTarget (Cone)
  (Variables|Default|SetAssistTarget)
  (Variables|Default|SetBestAng Cone)
  (bind cam (Game|GetPlayerCameraManager 0))
  (bind cl (Camera|GetCameraLocation cam))
  (bind fwd (Math|Vector|GetForwardVector (Camera|GetCameraRotation cam)))
  (for e (Actor|GetAllActorsOfClass "%(drone)s")
    (bind dr (Utilities|Casting|CastToBP_HollowDrone e)
      (:then
        (if (not (Class|BPHollowDrone|GetDead :self dr))
          (bind tp (+ (Transformation|GetActorLocation e) (Math|Vector|MakeVector 0.0 0.0 30.0)))
          (bind v (- tp cl))
          (bind ang (Math|Trig|Acos(Degrees) (Math|Vector|DotProduct (Math|Vector|Normalize v) fwd)))
          (if (and (< (Math|Vector|VectorLength v) %(range)s) (< ang (Variables|Default|GetBestAng)))
            (bind (hit ok) (Collision|LineTraceByChannel :Start cl :End tp :TraceChannel "TraceTypeQuery1" :bIgnoreSelf true :DrawDebugType "None"))
            (bind (_a _b _c _d _e _f _g _h _i hitActor) (Collision|BreakHitResult hit))
            (if (or (not ok) (== hitActor e))
              (Variables|Default|SetBestAng ang)
              (Variables|Default|SetAssistTarget e)))))
      (:CastFailed))))''' % {'drone': DRONE, 'range': RANGE}, params=[('Cone', 'float')])
w('AimAssistTick', '''(fn AimAssistTick ()
  (bind now (Utilities|Time|GetGameTimeinSeconds))
  (bind aiming (and (and (Variables|Default|GetAiming) (Variables|Default|GetHasPistol)) (Variables|Default|GetAimAssist)))
  (if (and aiming (not (Variables|Default|GetWasAiming)))
    (Variables|Default|SetSnapUntil (+ now %(snapt)s)))
  (Variables|Default|SetWasAiming aiming)
  (if aiming
    (bind ios (Utilities|String|EqualExactly(String) (Game|GetPlatformName) "IOS"))
    (bind snap (< now (Variables|Default|GetSnapUntil)))
    (CallFunction|FindAimTarget :Cone (select snap %(sc)s (select ios %(ct)s %(cp)s)))
    (Utilities|IsValid (Variables|Default|GetAssistTarget)
      (:"Is Valid"
        (bind cam (Game|GetPlayerCameraManager 0))
        (bind want (Math|Rotator|FindLookatRotation (Camera|GetCameraLocation cam) (+ (Transformation|GetActorLocation (Variables|Default|GetAssistTarget)) (Math|Vector|MakeVector 0.0 0.0 30.0))))
        (bind pc (Pawn|GetController))
        (Pawn|SetControlRotation :self pc :NewRotation (Math|Interpolation|RInterpTo :Current (Pawn|GetControlRotation :self pc) :Target want :DeltaTime %(dt)s
                                                                   :InterpSpeed (select snap %(ss)s (select ios %(st)s %(sp)s))))))))''' % {
    'snapt': SNAP_T, 'sc': SNAP_CONE, 'ct': CONE_TOUCH, 'cp': CONE_PC, 'dt': DT, 'ss': SNAP_SPEED, 'st': SPEED_TOUCH, 'sp': SPEED_PC})
print(call(BT, 'compile_blueprint', {'blueprint': {'refPath': MAX}, 'warnings_as_errors': False}))
print(call(A, 'save_assets', {'asset_paths': [MAX.split('.')[0]]}))
