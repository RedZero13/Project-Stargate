"""Installs free Fab listings one at a time and saves them (the editor only autosaves Fab imports).
For listings with several files it picks the mid-quality one (name contains '_mid' / 'medium'), else the first.
Waits until the editor log has been quiet about that listing for 20 s, then saves everything. No other editor work
should run meanwhile (compiling during an import can deadlock the editor). usage: fab_install.py <listingId[:format]> ..."""
import sys, json, time, os, re
from ui_lib import call
F = 'FabToolset.FabToolset'; A = 'editor_toolset.toolsets.asset.AssetTools'
LOG = os.path.expanduser('~/Library/Logs/Unreal Engine/HollowKinEditor/HollowKin.log')
def tail_has(lid, since):
    with open(LOG, 'rb') as f:
        f.seek(since); data = f.read().decode('utf-8', 'ignore')
    return data.count(lid), len(data)
for arg in sys.argv[1:]:
    lid, fmt = (arg.split(':') + ['gltf'])[:2]
    start = os.path.getsize(LOG)
    r = json.loads(call(F, 'InstallFabListing', {'listingId': lid, 'assetFormat': fmt})['returnValue'])
    if r.get('status') == 'choose-file':
        files = r['files']; pick = next((x for x in files if re.search(r'_mid|medium', x['fileName'], re.I)), files[0])
        r = json.loads(call(F, 'InstallFabListing', {'listingId': lid, 'assetFormat': fmt, 'fileId': pick['fileId']})['returnValue'])
        print(lid, 'file', pick['fileName'])
    print(lid, r.get('status'), r.get('title', '')[:60], r.get('message', '')[:120], flush=True)
    if r.get('status') != 'handed-to-editor': continue
    last, quiet, t0 = 0, 0, time.time()
    while time.time() - t0 < 900:
        n, _ = tail_has(lid, start)
        quiet = quiet + 1 if (n == last and n > 0) else 0
        if quiet >= 4: break
        last = n; time.sleep(5)
    print(lid, 'log mentions', last, 'after %.0fs' % (time.time() - t0), flush=True)
    print('save', call(A, 'save_assets', {'asset_paths': []}), flush=True)
