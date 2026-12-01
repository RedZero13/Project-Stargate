"""iPad HUD layout (owner 2026-11-30: 'the ipad UI looks very cramped'; subtitles ran under the JUMP button, the ammo ring
sat where the right thumb rests). WBP_ScreenFX.TouchLayout, called by BP_Max.AddTouchHUD on iOS only:
- WeaponHUD (ammo ring): from the bottom-right corner to under the top-right pills, 70 %.
- MsgBox (subtitles / messages): from bottom-centre (between the thumbs) to upper-centre, 85 %.
- ObjBox (objective): 80 %, pinned to its top-left corner.
The bottom corners are then left to the move stick (left) and the action buttons (right)."""
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools'; A = 'editor_toolset.toolsets.asset.AssetTools'
SFX = '/Game/HollowKin/UI/Diegetic/WBP_ScreenFX.WBP_ScreenFX'
V2 = lambda x, y: '(Math|Vector2D|MakeVector2D %s %s)' % (x, y)
def place(w, ax, ay, px, py, alx, aly, scale):
    s = '(Slot|SlotasCanvasSlot (Variables|WBP_ScreenFX|Get%s))' % w
    return '''  (Layout|CanvasSlot|SetAnchors :self %(s)s :InAnchors (Utilities|Struct|MakeAnchors :Minimum %(an)s :Maximum %(an)s))
  (Layout|CanvasSlot|SetAlignment :self %(s)s :InAlignment %(al)s)
  (Layout|CanvasSlot|SetPosition :self %(s)s :InPosition %(p)s)
  (Widget|Transform|SetRenderTransformPivot :self (Variables|WBP_ScreenFX|Get%(w)s) :Pivot %(al)s)
  (Widget|Transform|SetRenderScale :self (Variables|WBP_ScreenFX|Get%(w)s) :Scale %(sc)s)
''' % {'s': s, 'w': w, 'ax': ax, 'ay': ay, 'al': V2(alx, aly), 'an': V2(ax, ay), 'p': V2(px, py), 'sc': V2(scale, scale)}
call(BT, 'add_function_graph', {'blueprint': {'refPath': SFX}, 'graph_name': 'TouchLayout'})
dsl = '(fn TouchLayout ()\n' + place('WeaponHUD', 1.0, 0.0, -44.0, 112.0, 1.0, 0.0, 0.7) + place('MsgBox', 0.5, 0.0, 0.0, 190.0, 0.5, 0.0, 0.85) \
      + place('ObjBox', 0.0, 0.0, 36.0, 30.0, 0.0, 0.0, 0.8) + ')'
r = call(BT, 'write_graph_dsl', {'graph': {'refPath': SFX + ':TouchLayout'}, 'code': dsl}); print('TouchLayout', r)
print(call(BT, 'compile_blueprint', {'blueprint': {'refPath': SFX}, 'warnings_as_errors': False}))
print(call(A, 'save_assets', {'asset_paths': [SFX.split('.')[0]]}))
