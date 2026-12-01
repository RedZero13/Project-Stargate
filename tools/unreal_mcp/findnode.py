"""Searches Blueprint node types by name for the graph DSL. usage: findnode.py <BP path> <graph> query [query ...]"""
import sys, json
from ui_lib import call
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools'
G = {'refPath': sys.argv[1] + ':' + sys.argv[2]}
for q in sys.argv[3:]:
    r = call(BT, 'find_node_types', {'graph': G, 'type_id_filter': q, 'context_pins': []})
    rv = r.get('returnValue', r) if isinstance(r, dict) else r
    print('==', q); print(json.dumps(rv)[:700])
