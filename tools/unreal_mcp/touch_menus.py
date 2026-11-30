"""Menus on the iPad (owner 2026-11-30: some menus could only be closed with Esc on a keyboard; some still showed
'B  Backpack', 'M  Map', 'ESC  Close' key hints).
- WBP_Journal (map / journal) and WBP_Backpack get an on-screen CLOSE button (top-right) that calls their close
  function; it is there on every platform (a mouse can use it too).
- Every menu with a keyboard hint line gets TouchTidy, run from PreConstruct: on iOS the hint is collapsed, and on the
  Settings controls page the key names are replaced by the touch control that does the same thing.
Re-runnable. Refuses to run during PIE."""
import json
from menu_common import *
import menu_logic as ml
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'): raise SystemExit('stop PIE first')
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools'; A = 'editor_toolset.toolsets.asset.AssetTools'
F_SEMI = {'refPath': '/Game/HollowKin/UI/Fonts/BarlowSemiCondensed-SemiBold_Font.BarlowSemiCondensed-SemiBold_Font'}
M = '/Game/HollowKin/UI/Menus/'
# Settings > Controls rows (options_spec.KEYS order) -> what does it on the iPad
TOUCH_KEYS = ['Left thumb: drag', 'Right side: swipe', 'Push the stick fully', '-', 'JUMP', 'TORCH', 'AIM (toggles)', 'FIRE', 'FIRE (no gun)',
              'RELOAD', '-', 'II  /  CLOSE']
MENUS = [('WBP_Journal', ['Hint'], 'CloseJournal'), ('WBP_Backpack', ['Hints'], 'CloseCase'), ('WBP_Settings', ['Hints'], None),
         ('WBP_Credits', ['Hint'], None), ('WBP_Chapters', ['Hint'], None), ('WBP_Achievements', ['Hint'], None)]
def style():
    def b(c, a):
        return {'drawAs': 'RoundedBox', 'imageType': 'FullColor', 'resourceName': 'None',
                'tintColor': {'specifiedColor': col(c, a), 'colorUseRule': 'UseColor_Specified'},
                'outlineSettings': {'width': 2.0, 'cornerRadii': {'x': 10, 'y': 10, 'z': 10, 'w': 10},
                                    'color': {'specifiedColor': col(TEAL, 0.7), 'colorUseRule': 'UseColor_Specified'},
                                    'roundingType': 'FixedRadius', 'bUseBrushTransparency': True}}
    return {'normal': b(PANEL, 0.6), 'hovered': b(TEAL, 0.25), 'pressed': b(TEAL, 0.5), 'disabled': b(PANEL, 0.6)}
for name, hints, close in MENUS:
    WT = M + name + '.' + name
    W = Wbp(WT)
    have = [w['widgetName'] for w in call(U, 'GetWidgets', {'widgetBlueprint': W.ref})['returnValue']['widgets']]
    if close and 'BtnClose' not in have:
        W.count = {'Root': 0}   # first child; zOrder 50 draws it on top
        b, s = W.add('Button', 'BtnClose', 'Root')
        setp(s, {'layoutData': {'offsets': {'left': -48, 'top': 40, 'right': 170, 'bottom': 64}, 'anchors': {'minimum': {'x': 1, 'y': 0}, 'maximum': {'x': 1, 'y': 0}},
                                'alignment': {'x': 1, 'y': 0}}, 'zOrder': 50})
        setp(b, {'widgetStyle': style(), 'TouchMethod': 'Down', 'IsFocusable': False})
        t, ts = W.add('TextBlock', 'BtnCloseL', 'BtnClose')
        setp(t, {'text': 'CLOSE', 'justification': 'Center', 'font': {'fontObject': F_SEMI, 'typefaceFontName': 'Default', 'size': 20, 'letterSpacing': 200},
                 'colorAndOpacity': {'specifiedColor': col(WHITE, 0.95), 'colorUseRule': 'UseColor_Specified'}})
        setp(ts, {'horizontalAlignment': 'HAlign_Center', 'verticalAlignment': 'VAlign_Center'})
        call(U, 'ToggleWidgetAsVariable', {'widgetBlueprint': W.ref, 'widget': {'refPath': W.widget('BtnClose')}, 'bIsVariable': True})
        print(name, 'close button', call(U, 'CompileWidgetBlueprint', {'widgetBlueprint': W.ref}))
        ml.wire(WT, 'BtnClose', close, 0)
        ml.connect_clicks(WT, {'BtnClose': close})
    keys = []
    if name == 'WBP_Settings':
        keys = [('Key%dK' % k, txt) for k, txt in enumerate(TOUCH_KEYS) if 'Key%dK' % k in have]
    for n in hints + [k for k, _ in keys]:
        if n in have: call(U, 'ToggleWidgetAsVariable', {'widgetBlueprint': W.ref, 'widget': {'refPath': W.widget(n)}, 'bIsVariable': True})
    call(U, 'CompileWidgetBlueprint', {'widgetBlueprint': W.ref})
    body = ''.join('\n    (Widget|SetVisibility :self (Variables|%s|Get%s) :InVisibility "Collapsed")' % (name, n) for n in hints if n in have)
    body += ''.join('\n    (Widget|SetText(Text) :self (Variables|%s|Get%s) :InText "%s")' % (name, k, v) for k, v in keys)
    call(BT, 'add_function_graph', {'blueprint': {'refPath': WT}, 'graph_name': 'TouchTidy'})
    r = call(BT, 'write_graph_dsl', {'graph': {'refPath': WT + ':TouchTidy'}, 'code': '''(fn TouchTidy ()
  (if (Utilities|String|EqualExactly(String) (Game|GetPlatformName) "IOS")%s))''' % body})
    print(name, 'TouchTidy', r)
    # PreConstruct.then -> TouchTidy (once)
    g = {'refPath': WT + ':EventGraph'}
    for info in call(BT, 'get_node_infos', {'nodes': call(BT, 'find_nodes', {'graph': g, 'title': 'PreConstruct'})['returnValue']})['returnValue']:
        then = [p for p in info['output_pins'] if p['name'] == 'then'][0]
        if then['connected_pins']: print(name, 'PreConstruct already wired'); continue
        cf = call(BT, 'create_node', {'graph': g, 'type_id': 'CallFunction|TouchTidy', 'pos': {'x': 400, 'y': -300}})['returnValue']
        print(name, 'wire', call(BT, 'connect_pins', {'output_pin': then['pin_id'], 'input_pin': {'direction': 'EGPD_Input', 'index_id': 0, 'node': cf}}))
    print(name, call(BT, 'compile_blueprint', {'blueprint': {'refPath': WT}, 'warnings_as_errors': False}))
    call(A, 'save_assets', {'asset_paths': [M + name]})
