"""iPad swipe-to-look (2026-11-30). Replaces the right virtual stick (touch_sticks.py): a finger that lands on the
right part of the screen (not on a button: UMG buttons consume their touches, so they never reach here) turns the
camera by how far it moves, like dragging the view. BP_Max.TouchLook runs on a fast looping timer started by
AddTouchHUD on iOS; it follows up to three fingers (Touch1..Touch3) and remembers which one is the look finger.
Sensitivity: a full-width swipe turns ~200 degrees (~120 while aiming, for steadier shots). The project uses legacy
input scales (DefaultInput.ini: yaw x2.5, pitch x-2.5), so the input is divided by 2.5; dragging up looks up."""
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools'; A = 'editor_toolset.toolsets.asset.AssetTools'
MAX = '/Game/HollowKin/Blueprints/Player/BP_Max.BP_Max'
SENS, SENS_AIM, MINX = 200.0, 120.0, 0.42
def w(g, dsl):
    r = call(BT, 'write_graph_dsl', {'graph': {'refPath': g}, 'code': dsl}); print(g.split(':')[-1], 'ok' if isinstance(r, dict) and r.get('returnValue') is None else r)
def fn(name, dsl, params=()):
    call(BT, 'add_function_graph', {'blueprint': {'refPath': MAX}, 'graph_name': name})
    for pn, pt in params: call(BT, 'add_function_param', {'graph': {'refPath': MAX + ':' + name}, 'param_name': pn, 'param_type': pt, 'input_param': True})
    w(MAX + ':' + name, dsl)
have = call(BT, 'list_variables', {'blueprint': {'refPath': MAX}}).get('returnValue') or []
for n, t in (('LookFinger', 'int'), ('LookLX', 'float'), ('LookLY', 'float'), ('LookK', 'float'), ('LookMinX', 'float')):
    if n not in have: call(BT, 'add_variable', {'blueprint': {'refPath': MAX}, 'name': n, 'type_name': t})
call(BT, 'compile_blueprint', {'blueprint': {'refPath': MAX}, 'warnings_as_errors': False})
G = lambda v: '(Variables|Default|Get%s)' % v
fn('TouchLookFinger', '''(fn TouchLookFinger (Idx X Y Pressed)
  (if (== %(lf)s Idx)
    (if Pressed
      (Pawn|Input|AddControllerYawInput :self self :Val (* (- X %(lx)s) %(k)s))
      (Pawn|Input|AddControllerPitchInput :self self :Val (* (- Y %(ly)s) %(k)s))
      (Variables|Default|SetLookLX X)
      (Variables|Default|SetLookLY Y)
      (else (Variables|Default|SetLookFinger -1)))
    (elif (and (== %(lf)s -1) (and Pressed (> X %(minx)s)))
      (Variables|Default|SetLookFinger Idx)
      (Variables|Default|SetLookLX X)
      (Variables|Default|SetLookLY Y))))''' % {'lf': G('LookFinger'), 'lx': G('LookLX'), 'ly': G('LookLY'), 'k': G('LookK'), 'minx': G('LookMinX')},
   params=[('Idx', 'int'), ('X', 'float'), ('Y', 'float'), ('Pressed', 'bool')])
fn('TouchLook', '''(fn TouchLook ()
  (bind pc (Game|GetPlayerController 0))
  (bind (vw vh) (Math|Vector2D|BreakVector2D (Viewport|GetViewportSize)))
  (if (> vw 0.0)
    (Variables|Default|SetLookMinX (* vw %(minx)s))
    (Variables|Default|SetLookK (/ (select (Variables|Default|GetAiming) %(sa)s %(s)s) (* vw 2.5)))
    (bind (x1 y1 p1) (Game|Player|GetInputTouchState :self pc :FingerIndex "Touch1"))
    (CallFunction|TouchLookFinger :Idx 0 :X x1 :Y y1 :Pressed p1)
    (bind (x2 y2 p2) (Game|Player|GetInputTouchState :self pc :FingerIndex "Touch2"))
    (CallFunction|TouchLookFinger :Idx 1 :X x2 :Y y2 :Pressed p2)
    (bind (x3 y3 p3) (Game|Player|GetInputTouchState :self pc :FingerIndex "Touch3"))
    (CallFunction|TouchLookFinger :Idx 2 :X x3 :Y y3 :Pressed p3)))''' % {'minx': MINX, 's': SENS, 'sa': SENS_AIM})
cdo = call(BT, 'get_default_object', {'blueprint': {'refPath': MAX}})['returnValue']
call('editor_toolset.toolsets.object.ObjectTools', 'set_properties', {'instance': cdo, 'values': '{"LookFinger": -1}'})
print(call(BT, 'compile_blueprint', {'blueprint': {'refPath': MAX}, 'warnings_as_errors': False}))
print(call(A, 'save_assets', {'asset_paths': [MAX.split('.')[0]]}))
