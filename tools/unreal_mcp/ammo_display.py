"""The on-body ammo counter (WBP_GunDisplay on the 'Gun' widget component) showed '06 / 16' from the very start, before
Max has the pistol, floating by his right arm (owner, 2026-11-30). Now it shows only while he holds the pistol AND aims;
the HUD ring (WBP_ScreenFX) already appears only once he has it."""
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools'; MAX = '/Game/HollowKin/Blueprints/Player/BP_Max.BP_Max'
T = lambda tag: '(Utilities|Array|Get(acopy) (Actor|GetComponentsByTag :ComponentClass "/Script/Engine.ActorComponent" :Tag "%s") 0)' % tag
r = call(BT, 'write_graph_dsl', {'graph': {'refPath': MAX + ':TickDiegetic'}, 'code': '''(fn TickDiegetic ()
  (bind wr (Utilities|Casting|CastToWidgetComponent %s))
  (Rendering|SetVisibility wr)
  (bind gc (Utilities|Casting|CastToWidgetComponent %s))
  (Rendering|SetVisibility :self gc :bNewVisibility (and (Variables|Default|GetAiming) (Variables|Default|GetHasPistol)))
  (bind gw (Utilities|Casting|CastToWBP_GunDisplay (UserInterface|GetUserWidgetObject gc)))
  (Class|WBPGunDisplay|UpdateGun gw (Variables|Default|GetAmmo) (Variables|Default|GetReserveAmmo)))''' % (T('Wrist'), T('Gun'))})
print(r)
print(call(BT, 'compile_blueprint', {'blueprint': {'refPath': MAX}, 'warnings_as_errors': False}))
print(call('editor_toolset.toolsets.asset.AssetTools', 'save_assets', {'asset_paths': [MAX.split('.')[0]]}))
