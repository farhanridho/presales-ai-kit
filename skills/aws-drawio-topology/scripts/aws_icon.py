#!/usr/bin/env python3
"""Look up draw.io AWS shapes: aws_icon.py <keyword...> [--kind icon|shape|group] [-n 8] [--json]
Prints id, category, size and the ready-to-paste style string from references/aws-catalog.json."""
import argparse, json, os, sys
CAT = os.path.join(os.path.dirname(__file__), '..', 'references', 'aws-catalog.json')
ap = argparse.ArgumentParser()
ap.add_argument('q', nargs='+'); ap.add_argument('--kind'); ap.add_argument('-n', type=int, default=8)
ap.add_argument('--json', action='store_true')
a = ap.parse_args()
words = [w.lower().replace('-', '_') for w in a.q]
def score(e):
    hay = ' '.join([e.get('id', e.get('grIcon', '')), e['title'], e.get('cat', '')]).lower().replace(' ', '_')
    if not all(w in hay for w in words): return 0
    s = 1 + (3 if e.get('id', e.get('grIcon', '')) == '_'.join(words) else 0)
    return s + (2 if e['k'] == 'icon' else 0) - (5 if e.get('legacy') else 0) - (4 if e.get('retired') else 0)
hits = sorted((e for e in json.load(open(CAT)) if (not a.kind or e['k'] == a.kind) and score(e)), key=lambda e: -score(e))[:a.n]
if not hits: sys.exit('no match for: ' + ' '.join(a.q))
for e in hits:
    if a.json: print(json.dumps(e)); continue
    w, h = e.get('w', 130), e.get('h', 130)
    if e['k'] != 'group': w, h = (48, 48) if e['k'] == 'icon' else (round(48 * w / max(w, h)), round(48 * h / max(w, h)))
    tag = ' LEGACY-2019 style, avoid' if e.get('legacy') else ' RETIRED from AWS icon set, look for the renamed/replacement icon' if e.get('retired') else ''
    print(f"[{e['k']}] {e.get('id', e.get('grIcon'))}  \"{e['title']}\"  {e.get('cat', '')}  size {w}x{h}{tag}\n  {e['style']}{'labelPerimeter=1;' if e['k'] != 'group' else ''}\n")
