"""iPad move / look sticks: TI_HollowKin (copy of the engine's DefaultVirtualJoysticks, kept in the project so it is
always cooked: DefaultGame.ini DirectoriesToAlwaysCook /Game/HollowKin/UI/Touch; Config/IOS/IOSInput.ini points to it
and BP_Max.AddTouchHUD activates it). Bigger sticks, further in from the corners, fixed in place (no recentring), each reacting only in its own 3 m x 3 m
corner zone; they fade when not touched."""
from ui_lib import call, O
import json
A = 'editor_toolset.toolsets.asset.AssetTools'
P = '/Game/HollowKin/UI/Touch/TI_HollowKin'
if not call(A, 'exists', {'path': P}).get('returnValue'):
    call(A, 'duplicate', {'path': '/Engine/MobileResources/HUD/DefaultVirtualJoysticks', 'new_path': P})
ref = {'refPath': P + '.TI_HollowKin'}
c = json.loads(call(O, 'get_properties', {'instance': ref, 'properties': ['Controls']})['returnValue'])['Controls']
for ctl, cx in zip(c, (230, -230)):
    ctl.update({'center': {'x': cx, 'y': -230}, 'visualSize': {'x': 250, 'y': 250}, 'thumbSize': {'x': 120, 'y': 120},
                'interactionSize': {'x': 300, 'y': 300}})   # only its own corner: buttons stay clear of it
# bPreventRecenter: the stick stays where it is drawn instead of jumping to wherever the thumb lands (it used to wander
# over the action buttons); 2026-11-29
print(call(O, 'set_properties', {'instance': ref, 'values': json.dumps({'Controls': c, 'InactiveOpacity': 0.35, 'ActiveOpacity': 0.9,
                                                                        'bPreventRecenter': True, 'TimeUntilReset': 0.2})}))
print(call(A, 'save_assets', {'asset_paths': [P]}))
