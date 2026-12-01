"""Re-applies selected top-level statements of a build script without re-running all of it.
usage: python3 apply_parts.py <script.py> "<marker>" ["<marker>" ...]
Runs the script's imports, defs and plain assignments (no editor calls) (its helpers and constants), then every top-level statement
whose source contains one of the markers, in file order, then compiles nothing by itself (the statements usually do).
Refuses to run while Play-In-Editor is active (recompiling a Blueprint with a live PIE world crashed the editor)."""
import ast, sys
from ui_lib import call
if call('EditorToolset.EditorAppToolset', 'IsPIERunning', {}).get('returnValue'):
    raise SystemExit('PIE is running - stop it first')
path, markers = sys.argv[1], sys.argv[2:]
src = open(path).read()
mod = ast.parse(src)
g = {'__name__': 'apply_parts', '__file__': path}
picked = 0
for st in mod.body:
    seg = ast.get_source_segment(src, st)
    SAFE = {'col', 'hexc', 'lin', 'dict', 'str', 'int', 'float', 'round', 'tuple', 'list', 'set', 'range', 'join', 'dumps', 'format', 'replace', 'abspath', 'dirname'}
    is_helper = isinstance(st, (ast.Import, ast.ImportFrom, ast.FunctionDef)) or (
        isinstance(st, ast.Assign) and (isinstance(st.value, ast.Lambda) or all(getattr(n.func, 'id', getattr(n.func, 'attr', '')) in SAFE for n in ast.walk(st.value) if isinstance(n, ast.Call))))
    if any(m in seg for m in markers):
        print('>> applying:', seg.split('\n')[0][:110]); exec(compile(ast.Module([st], []), path, 'exec'), g); picked += 1
    elif is_helper:
        try: exec(compile(ast.Module([st], []), path, 'exec'), g)
        except Exception as e: print('   (skipped helper line %d: %s)' % (st.lineno, type(e).__name__))
print('applied %d statement(s)' % picked)
