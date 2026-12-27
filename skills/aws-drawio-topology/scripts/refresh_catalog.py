#!/usr/bin/env python3
"""Rebuild references/aws-catalog.json from draw.io's AWS sidebar sources (the library behind
draw.io's "AWS" shapes, which tracks the official AWS Architecture Icons releases).

  refresh_catalog.py                 # download from github.com/jgraph/drawio (dev branch) and write
  refresh_catalog.py --dry-run       # only print what would change
  refresh_catalog.py --src DIR       # offline: DIR holds Sidebar-AWS4.js and Sidebar-AWS4b.js

The JS is parsed as text, never executed. Sidebar-AWS4.js = current icons, Sidebar-AWS4b.js =
2019 legacy resource icons (kept and flagged legacy so validate.py can reject them)."""
import argparse, json, os, re, sys, urllib.request

BASE = 'https://raw.githubusercontent.com/jgraph/drawio/dev/src/main/webapp/js/diagramly/sidebar/'
CAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'references', 'aws-catalog.json')
TOKEN = re.compile(r"""[A-Za-z_]\w*\('(?:[^'\\]|\\.)*'\)|'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|[A-Za-z_][\w.]*|\d+(?:\.\d+)?|[+*]""")


def evaluate(expr, env):
    """Evaluate a JS expression made of string/number literals, variables, + and *."""
    out, op = None, '+'
    for t in TOKEN.findall(expr):
        if t in '+*':
            op = t; continue
        call = re.fullmatch(r"(\w+)\('(.*)'\)", t)
        if call and callable(env.get(call.group(1))): v = env[call.group(1)](call.group(2))
        elif t[0] in '\'"': v = t[1:-1].replace("\\'", "'").replace('\\"', '"').replace('\\n', ' ')
        elif t == 'null': v = None
        elif t[0].isdigit(): v = float(t)
        elif t == 'mxConstants.STYLE_SHAPE': v = 'shape'
        elif t in env: v = env[t]
        else: raise ValueError(f'unknown token {t!r} in {expr!r}')
        out = v if out is None else (out * v if op == '*' else out + v)
    return out


def call_args(src, start):
    """Split the arguments of a call whose '(' is at src[start]."""
    args, depth, quote, cur, i = [], 0, None, '', start + 1
    while i < len(src):
        ch = src[i]
        if quote:
            cur += ch
            if ch == '\\': cur += src[i + 1]; i += 1
            elif ch == quote: quote = None
        elif ch in '\'"': quote = ch; cur += ch
        elif ch in '([{': depth += 1; cur += ch
        elif ch in ')]}' and depth: depth -= 1; cur += ch
        elif ch == ')': args.append(cur.strip()); return args
        elif ch == ',' and not depth: args.append(cur.strip()); cur = ''
        else: cur += ch
        i += 1
    raise ValueError('unterminated call')


def parse(src, legacy):
    entries, env0 = [], {}
    for chunk in re.split(r'Sidebar\.prototype\.addAWS4b?', src)[1:]:
        env = dict(env0)
        for name, arg, body in re.findall(r'var (\w+) = function\((\w+)\)\s*\{\s*return (.*?);\s*\};', chunk, re.S):
            env[name] = lambda v, arg=arg, body=body, env=env: evaluate(body, {**env, arg: v})
        for name, expr in re.findall(r'^\s*var (\w+)\s*=\s*(.*);\s*$', chunk, re.M):
            try: env[name] = evaluate(expr, env)
            except ValueError: pass
        if chunk.startswith('Palette') or chunk.startswith('bPalette'): env0 = env  # root palette vars feed sub-palettes
        dt = re.sub(r'^aws amazon web service\s*', '', env.get('dt', '')).strip()
        for m in re.finditer(r'createVertexTemplateEntry\s*\(', chunk):
            try:
                args = call_args(chunk, m.end() - 1)
                style, w, h, value, title = (evaluate(args[i], env) for i in (0, 1, 2, 3, 4))
                title = title or value or ''
            except (ValueError, IndexError):
                continue
            if not isinstance(style, str) or 'mxgraph.aws4.' not in style: continue
            title, fill = title.strip(), re.search(r'fillColor=([^;]+)', style)
            res, gr = re.search(r'resIcon=mxgraph\.aws4\.(\w+)', style), re.search(r'grIcon=mxgraph\.aws4\.(\w+)', style)
            if res:
                e = {'k': 'icon', 'id': res.group(1), 'title': title, 'cat': dt if legacy else f'{dt} {title}'.strip(),
                     'fill': fill.group(1) if fill else None}
            elif legacy:
                continue
            elif gr and 'container=1' in style:
                e = {'k': 'group', 'title': title, 'grIcon': gr.group(1)}
            else:
                shp = re.search(r'shape=mxgraph\.aws4\.(\w+)', style)
                if not shp: continue
                e = {'k': 'shape', 'id': shp.group(1), 'title': title, 'cat': f'{dt} {title}'.strip()}
            e['style'] = style
            if e['k'] != 'group': e['w'], e['h'] = round(w), round(h)
            e['legacy'] = legacy
            if chunk.startswith('RetiredPalette'): e['retired'] = True  # service retired by AWS; draw.io keeps it for old diagrams
            entries.append(e)
    return entries


def key(e):
    return (e['k'], e.get('id') or f"{e['grIcon']}:{e['title']}", e['legacy'])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--src', help='directory with Sidebar-AWS4.js and Sidebar-AWS4b.js (offline)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    def load(name):
        if a.src: return open(os.path.join(a.src, name), encoding='utf-8').read()
        with urllib.request.urlopen(BASE + name, timeout=60) as r: return r.read().decode('utf-8')

    new = {}
    for e in parse(load('Sidebar-AWS4.js'), False) + parse(load('Sidebar-AWS4b.js'), True):
        new.setdefault(key(e), e)
    cur = {key(e): e for e in json.load(open(CAT, encoding='utf-8'))} if os.path.exists(CAT) else {}
    diff = {'added': sorted(new.keys() - cur.keys()), 'removed': sorted(cur.keys() - new.keys()),
            'changed': sorted(k for k in new.keys() & cur.keys() if new[k]['style'] != cur[k]['style'])}
    n_icon = sum(1 for e in new.values() if e['k'] == 'icon' and not e['legacy'])
    n_group = sum(1 for e in new.values() if e['k'] == 'group')
    print(f'{len(new)} entries ({n_icon} current service icons, {n_group} groups); '
          + ', '.join(f'{len(v)} {k}' for k, v in diff.items()))
    for label, ks in diff.items():
        for k in ks[:40]: print(f'  {label:7} {k[0]:5} {k[1]}{" (legacy)" if k[2] else ""}')
        if len(ks) > 40: print(f'  ... {len(ks) - 40} more {label}')
    if n_icon < 300 or n_group < 10:
        sys.exit('Parse looks wrong (too few icons or groups); catalog NOT written. draw.io source format may have changed.')
    if a.dry_run: return
    with open(CAT, 'w', encoding='utf-8') as f: json.dump(list(new.values()), f, separators=(',', ':'))
    print('wrote', os.path.normpath(CAT))


if __name__ == '__main__':
    main()
