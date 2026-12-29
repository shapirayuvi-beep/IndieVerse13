"""Writes docs/models.csv and docs/models.md: what becomes of each of the old models:  py -3.13 godot/tools/model_table.py

Decided by what a model was made for (the Blender script that made it) and by its triangles; nobody has looked at every single one yet. The phase that needs a model looks at it from the new camera first (20.2) and may decide otherwise."""
import csv
import io
import re
import zipfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]; DOCS = ROOT / 'godot/docs'
MANY = 4000          # triangles of the middle step (lod1), the one that suits 12 m; more is too much for a thing among others
RULES = [            # (scripts, what becomes of it, why)
    (r'(kettle|hollow|prism|iron|frontier|bounce)_walls', 'rebuild', 'pieces of tall house fronts for walking between them; from above we need low fronts and thick roofs'),
    (r'hall_(manor|lodge|tea|shop|clock|sky|arena|vale|common)|home_(walls|timber)', 'rebuild', 'shells of large rooms seen from inside; the new rooms have an open front'),
    (r'hearth_tree|great_tree|great_tree_bits', 'rebuild', 'rounder and shorter trees with leaf cards'),
    (r'range_things', 'rebuild', 'made for hands in front of the eyes'),
    (r'hearth_ground|kettle_ground|leaf_sheet|wild_sheet', 'rebuild', 'ground and sheets are made anew by the map'),
    (r'folk_(astra|cloak|critter|ghost|jelly|kettle|knight|robot|traveller)|traveller', 'proportions', 'larger head, shorter legs, new movements (bring_art.py does it)'),
    (r'folk_.*', 'keep', 'animals and things in the hand'),
    (r'.*', 'keep', 'reads well from above'),
]


def read(f):
    z = zipfile.ZipFile(f); q = {}
    for n in z.namelist():
        if n in ('set.npy', 'script.npy'):
            q[n[:-4]] = str(np.load(io.BytesIO(z.read(n))))
        elif n.endswith('_pos.npy'):
            with z.open(n) as h:
                q[n[:-8]] = int(re.search(rb"'shape': \((\d+)", h.read(128))[1]) // 3
    return q


def main():
    src = (Path(__file__).parent / 'bring_art.py').read_text(encoding='utf8'); here = set(re.findall(r"'((?:%s)_\w+|traveller)'" % '|'.join(sorted({f.stem.split('_')[0] for f in (ROOT / 'art/_out').glob('*.npz')})), src))
    shipped = {f.stem for f in (ROOT / 'game/assets/models').glob('*.bmz')}; rows = []; fam = {}
    for f in sorted((ROOT / 'art/_out').glob('*.npz')):
        q = read(f); s = q.get('script', '?'); verdict, why = next((v, w) for p, v, w in RULES if re.fullmatch(p, s)); mid = q.get('lod1', q.get('lod0', 0))
        if verdict == 'keep' and mid > MANY:
            verdict, why = 'simplify', f'more than {MANY} triangles at the middle step'
        rows.append([f.stem, s, q.get('set', ''), q.get('lod0', 0), q.get('lod1', ''), q.get('lod2', ''), verdict, 'yes' if f.stem in here else '', '' if f.stem in shipped else 'only a picture source']); g = fam.setdefault(s, dict(n=0, top=0, v={}, why=set(), here=0))
        g['n'] += 1; g['top'] = max(g['top'], mid); g['v'][verdict] = g['v'].get(verdict, 0) + 1; g['why'].add(why); g['here'] += f.stem in here
    gone = sorted(shipped - {r[0] for r in rows})
    rows += [[n, '', '', '', '', '', 'rebuild', '', 'old file without a Blender source left'] for n in gone]
    with open(DOCS / 'models.csv', 'w', encoding='utf8', newline='') as h:
        w = csv.writer(h, lineterminator='\n'); w.writerow('model,made by art/**/*.py,pictures,triangles near,middle,far,what becomes of it,in the new game,note'.split(',')); w.writerows(rows)
    total = {}; [total.__setitem__(r[6], total.get(r[6], 0) + 1) for r in rows]; o = ['# What becomes of the old models', '', f'{len(rows)} models: ' + ', '.join(f'**{v} {k}**' for k, v in sorted(total.items(), key=lambda q: -q[1])) + '. Each one stands in `models.csv`. Written by `tools/model_table.py`.', '',
         'This is a plan made from what each model was made for and from its triangles. **Not every model was looked at.** The phase that needs one looks at it from the new camera first and may decide otherwise.', '', '| Made by | Models | Largest, middle step | Becomes | Already in the new game | Why |', '|---|---|---|---|---|---|']
    o += [f"| {k} | {g['n']} | {g['top']:,} | {', '.join(f'{b} {a}' for a, b in g['v'].items())} | {g['here'] or ''} | {'; '.join(sorted(g['why']))} |" for k, g in sorted(fam.items())]
    (DOCS / 'models.md').write_text('\n'.join(o) + '\n', encoding='utf8', newline='\n'); print(len(rows), total, 'here:', sum(r[7] == 'yes' for r in rows), 'without source:', gone)


main()
