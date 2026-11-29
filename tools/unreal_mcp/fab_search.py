"""Fab search helper: prints free listings for each keyword (title, seller, formats, id). usage: fab_search.py "kw" ..."""
import sys, json
from ui_lib import call
F = 'FabToolset.FabToolset'
for kw in sys.argv[1:]:
    r = call(F, 'SearchFabListings', {'keywords': kw, 'count': 24})
    rv = r.get('returnValue', r) if isinstance(r, dict) else r
    if isinstance(rv, str):
        try: rv = json.loads(rv)
        except Exception: print(kw, rv[:300]); continue
    res = rv.get('results', [])
    print('==', kw, len(res))
    for x in res:
        if not x.get('free'): continue
        fm = sorted({o.get('assetFormat') for o in x.get('installOptions', [])})
        print('   %-55s | %-22s | %s | %s' % (x.get('title', '')[:55], str(x.get('seller', x.get('sellerName', '')))[:22], ','.join(f for f in fm if f), x.get('listingId')))
