"""iPad movement stick: TI_HollowKin (copy of the engine's DefaultVirtualJoysticks, kept in the project so it is always
cooked: DefaultGame.ini DirectoriesToAlwaysCook /Game/HollowKin/UI/Touch; Config/IOS/IOSInput.ini points to it and
BP_Max.AddTouchHUD activates it).
2026-11-30 redesign (owner: sticks drift, overlap the buttons, look is not smooth):
- ONE stick only, for moving. Looking is a swipe on the right half of the screen (touch_look.py), the pattern used by
  current mobile shooters; the old right stick (rate-based, with an exponential curve) felt laggy and sat on the buttons.
- The move stick floats: it recentres wherever the thumb lands inside its zone (the lower-left corner), so the thumb is
  always at the centre and there is no drift from landing off-centre. The zone ends well before the screen middle.
- IA_Move keeps its radial dead zone (0.3) in IMC_Sandbox."""
from ui_lib import call, O
import json
A = 'editor_toolset.toolsets.asset.AssetTools'
P = '/Game/HollowKin/UI/Touch/TI_HollowKin'
if not call(A, 'exists', {'path': P}).get('returnValue'):
    call(A, 'duplicate', {'path': '/Engine/MobileResources/HUD/DefaultVirtualJoysticks', 'new_path': P})
ref = {'refPath': P + '.TI_HollowKin'}
c = json.loads(call(O, 'get_properties', {'instance': ref, 'properties': ['Controls']})['returnValue'])['Controls']
move = c[0]
move.update({'center': {'x': 210, 'y': -210}, 'visualSize': {'x': 190, 'y': 190}, 'thumbSize': {'x': 90, 'y': 90},
             'interactionSize': {'x': 420, 'y': 420}})
call(O, 'set_properties', {'instance': ref, 'values': json.dumps({'Controls': []})})   # shrink first (removing and editing in one set is refused)
print(call(O, 'set_properties', {'instance': ref, 'values': json.dumps({'Controls': [move], 'InactiveOpacity': 0.25, 'ActiveOpacity': 0.8,
                                                                        'bPreventRecenter': False, 'TimeUntilReset': 0.05,
                                                                        'ActivationDelay': 0.0, 'StartupDelay': 0.0})}))
print(call(A, 'save_assets', {'asset_paths': [P]}))
