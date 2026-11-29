"""Lists actors whose bounds overlap a world box (current level). usage: probe_box.py x0 x1 y0 y1 z0 z1"""
import sys, json
from ui_lib import call
S = 'editor_toolset.toolsets.scene.SceneTools'; AT = 'editor_toolset.toolsets.actor.ActorTools'
x0, x1, y0, y1, z0, z1 = map(float, sys.argv[1:7])
acts = []
for _ in range(5):
    try: acts = call(S, 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})['returnValue']; break
    except Exception: pass
for a in acts:
    b = call(AT, 'get_actor_bounds', {'actor': a})
    b = b.get('returnValue') if isinstance(b, dict) else None
    if not b: continue
    mn, mx = b['min'], b['max']
    if mx == mn: continue
    if mx['x'] > x0 and mn['x'] < x1 and mx['y'] > y0 and mn['y'] < y1 and mx['z'] > z0 and mn['z'] < z1:
        lb = call(AT, 'get_label', {'actor': a}).get('returnValue', '')
        print('%-34s z %5.0f..%5.0f  x %5.0f..%5.0f  y %5.0f..%5.0f' % (lb[:34], mn['z'], mx['z'], mn['x'], mx['x'], mn['y'], mx['y']))
