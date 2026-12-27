#!/usr/bin/env python3
"""Validate a .drawio AWS topology: validate.py file.drawio
Checks XML, unique ids, parent refs, edge geometry/endpoints, no comments, and that every
mxgraph.aws4 shape exists in the catalog and is not a legacy 2019 icon. Exit 1 on errors."""
import json, os, re, sys
import xml.etree.ElementTree as ET
f = sys.argv[1]; raw = open(f, encoding='utf-8').read()
CAT = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'references', 'aws-catalog.json')))
ok_res = {e['id'] for e in CAT if e['k'] == 'icon' and not e.get('legacy')}
ok_shape = {e['id'] for e in CAT if e['k'] == 'shape'}
retired = {e['id'] for e in CAT if e.get('retired')}
ok_gr = {e['grIcon'] for e in CAT if e['k'] == 'group'} | {'group_availability_zone', 'group_subnet', 'group_auto_scaling_group', 'group_elastic_load_balancing'}
err, warn = [], []
if '<!--' in raw: err.append('XML comments are forbidden')
try: root = ET.fromstring(raw)
except ET.ParseError as e: sys.exit(f'XML not well-formed: {e}')
cells = {}
for el in root.iter():
    if el.tag == 'mxCell' or el.tag in ('object', 'UserObject'):
        c = el if el.tag == 'mxCell' else el.find('mxCell')
        cid = el.get('id') if el.tag != 'mxCell' else el.get('id')
        if cid in cells: err.append(f'duplicate id {cid}')
        cells[cid] = (el, c)
if '0' not in cells or '1' not in cells: err.append('missing root cells id=0 / id=1')
geom = {}
for cid, (el, c) in cells.items():
    if c is None or cid in ('0', '1'): continue
    p = c.get('parent')
    if p not in cells: err.append(f'{cid}: parent {p!r} not found')
    st = c.get('style') or ''
    g = c.find('mxGeometry')
    if c.get('edge') == '1':
        if g is None: err.append(f'{cid}: edge without <mxGeometry relative="1" as="geometry"/>')
        for k in ('source', 'target'):
            if c.get(k) not in cells: err.append(f'{cid}: edge {k} {c.get(k)!r} not found')
        if 'edgeStyle=orthogonalEdgeStyle' not in st: warn.append(f'{cid}: edge not orthogonal')
        if g is not None and g.find('Array') is not None: warn.append(f'{cid}: hand-made waypoints, prefer routing')
    elif c.get('vertex') == '1':
        if g is not None: geom[cid] = (p, *[float(g.get(k, 0)) for k in ('x', 'y', 'width', 'height')])
    for m in re.finditer(r'shape=mxgraph\.aws4\.(\w+)', st):
        s = m.group(1)
        if s == 'resourceIcon':
            r = re.search(r'resIcon=mxgraph\.aws4\.(\w+)', st)
            if not r or r.group(1) not in ok_res: err.append(f'{cid}: resIcon {r and r.group(1)!r} unknown or legacy; use aws_icon.py')
            elif r.group(1) in retired: warn.append(f'{cid}: resIcon {r.group(1)} is retired from the AWS icon set; use its replacement')
        elif s in ('group', 'groupCenter'):
            r = re.search(r'grIcon=mxgraph\.aws4\.(\w+)', st)
            if not r or r.group(1) not in ok_gr: err.append(f'{cid}: grIcon {r and r.group(1)!r} unknown')
        elif s not in ok_shape: err.append(f'{cid}: shape aws4.{s} unknown; use aws_icon.py')
    if 'mxgraph.aws3d' in st or 'mxgraph.aws3.' in st or 'mxgraph.aws.' in st: err.append(f'{cid}: old AWS shape library')
    if c.get('vertex') == '1' and 'shape=mxgraph.aws4' in st and 'verticalLabelPosition=bottom' not in st and 'group' not in st: warn.append(f'{cid}: icon label not below icon')
# overlap among siblings (same parent, vertices only, ignore containers holding others)
parents = {v[0] for v in geom.values()}
sib = {}
for cid, (p, x, y, w, h) in geom.items():
    if cid in parents or p == cid: continue
    sib.setdefault(p, []).append((cid, x, y, w, h))
for p, L in sib.items():
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]:
                warn.append(f'overlap: {a[0]} and {b[0]}')
# edges whose center-to-center line crosses another icon (or its label) => likely drawn through a shape
def absxy(cid):
    x = y = 0
    while cid in geom:
        p, gx, gy, gw, gh = geom[cid]; x += gx; y += gy; cid = p
    return x, y
def box(cid):
    p, gx, gy, gw, gh = geom[cid]; x, y = absxy(cid); return x, y, gw, gh
def hit(a, b, r):
    x, y, w, h = r; lo, hi = 0.0, 1.0
    for d, o, n in ((b[0] - a[0], a[0], (x, x + w)), (b[1] - a[1], a[1], (y, y + h))):
        if abs(d) < 1e-9:
            if not n[0] <= o <= n[1]: return False
        else:
            t1, t2 = sorted(((n[0] - o) / d, (n[1] - o) / d)); lo, hi = max(lo, t1), min(hi, t2)
            if lo > hi: return False
    return True
anc = lambda c: {c} | ({geom[c][0]} if c in geom else set())
def ancestors(c):
    out = set()
    while c in geom: c = geom[c][0]; out.add(c)
    return out
for cid, (el, c) in cells.items():
    if c is None or c.get('edge') != '1' or c.get('source') not in geom or c.get('target') not in geom: continue
    sx, sy, sw, sh = box(c.get('source')); tx, ty, tw, th = box(c.get('target'))
    a, b = (sx + sw / 2, sy + sh / 2), (tx + tw / 2, ty + th / 2)
    for oid, (op, ox, oy, ow, oh) in geom.items():
        if oid in (c.get('source'), c.get('target')) or oid in parents or oid in ancestors(c.get('source')) | ancestors(c.get('target')): continue
        bx, by, bw, bh = box(oid)
        if hit(a, b, (bx - 4, by - 4, bw + 8, bh + 4 + (22 if 'verticalLabelPosition=bottom' in (cells[oid][1].get('style') or '') else 0))):
            warn.append(f'{cid}: straight line {c.get("source")}->{c.get("target")} passes through {oid}; move nodes or add a hub')
for m in warn: print('WARN ', m)
for m in err: print('ERROR', m)
n = sum(1 for k, (e, c) in cells.items() if c is not None and c.get('vertex') == '1')
print(f'{len(cells)} cells, {n} vertices, {len(err)} errors, {len(warn)} warnings')
sys.exit(1 if err else 0)
