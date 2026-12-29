"""Counts what came along against the old game, by another way than tools/bring_words.py took:  py -3.13 godot/tests/count_words.py

1. Every sentence that stands in a list of the old content files must stand in godot/data.   2. So must everything of Appendix A of COZY_LIFE_GODOT_PROMPT.md.   3. The numbers must agree."""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; OLD = ROOT / 'game/cozy'; DATA = ROOT / 'godot/data'; wrong = []; fine = 0
sys.path.insert(0, str(ROOT / 'godot/tools'))
files = {f.stem: json.loads(f.read_text(encoding='utf8')) for f in DATA.glob('*.json')}; have = set()


def walk(v):
    if isinstance(v, str):
        have.add(v)
    elif isinstance(v, (list, dict)):
        [walk(x) for x in (v.values() if isinstance(v, dict) else v)]


# a list of a file must have come along as data; a list inside a class may stand in words.json, like everything else inside the code
[walk(v) for k, v in files.items() if k != 'words']; blob = '\n'.join(sorted(have))
spoken = {s for q in files['words']['rows'] for s in q['words']}
RENAMED = dict(Moss='Burdock', Tock='Presto', Fern='Bracken', Tumble='Thistledown', Glim='Glint', Moth='Vesper'); RENAMED['Pip-Pip'] = 'Dot'; RENAMED |= {'Fern the fox': 'Russet the fox', 'Bramble the bear': 'Burr the bear', 'Pip the rabbit': 'Thimble the rabbit'}


def there(s):
    s = s.replace('St..', 'St.')          # a full stop too many in the old shop
    if s in have or s in blob:
        return True
    return any(re.sub(rf'(?<![\w-]){a}(?![\w-])', b, s) in blob for a, b in RENAMED.items())


def need(ok, what):
    global fine
    if ok:
        fine += 1
    else:
        wrong.append(what)


# 1. every list of every file of the old game, also inside classes; pictures' programs are no sentences
for f in sorted(OLD.glob('*.py')):
    for n in ast.parse(f.read_text(encoding='utf8')).body if f.stem != 'autotest' else ():
        for a in [n] if isinstance(n, ast.Assign) else [b for b in n.body if isinstance(b, ast.Assign)] if isinstance(n, ast.ClassDef) else []:
            for c in ast.walk(a.value):
                if isinstance(c, ast.Constant) and isinstance(c.value, str) and re.search(r"[A-Za-z']{2,}[,.!?]* [A-Za-z]{2,}", c.value) and re.search('[A-Z.!?]', c.value) and '#version' not in c.value and 'void ' not in c.value and '{t}' not in c.value:
                    need(there(c.value) or isinstance(n, ast.ClassDef) and c.value in spoken, f'{f.stem}.{ast.unparse(a.targets[0])}: {c.value[:90]}')
first = fine; print(f'{first} sentences of the old lists are here')

# 2. Appendix A
A = (ROOT / 'COZY_LIFE_GODOT_PROMPT.md').read_text(encoding='utf8').split('# Appendix A.')[1]
for part in re.split(r'\n(?=##? A?\d* ?)', A):
    for line in part.splitlines():
        got = re.findall(r'\*\*(.+?)\*\*', line)
        got += re.findall(r'(?<!\w)"((?:[^"]|"(?=\w))+?)"(?=$|[\s.,;)])', line) if line.startswith(('- **', '1.', '2.', '3.', '4.', '5.')) and line.count('"') == 2 else []
        if line.startswith('|') and not line.startswith('|---') and '| Title |' not in line and '| Role |' not in line:
            got += [x for x in line.strip('| ').split(' | ') if ' ' in x and '#' not in x and not x.startswith('$')]
        if 'Hidden games stand at' in line or 'Known places' in line:
            got += line.split(': ')[-1].rstrip('.').split(', ')
        for g in got:
            g = g.strip(); hosts = g.split(', ') if g.count(', ') == 2 and len(g) < 40 and not g.endswith('.') else [g]
            [need(there(h) or h in ('What the hosts say in the welcome films',), f'Appendix A: {h[:100]}') for h in hosts if len(h) > 2]
for t in re.findall(r'(?m)^\*\*(?:Ships|Paint|Trails|Engine|For|Cabin|Keep|Light)[^*]*\*\*: (.+)\.$', A):
    for name, price in re.findall(r'(?:^|; )(.+?) \((\d+)\)', t):
        need(any(i['name'] == name and i['price'] == int(price) for i in files['shop']['rows']), f'shop: {name} for {price}')

print(f'{fine - first} names, lines and prices of Appendix A are here')

# 3. numbers
from cozy_counts import counts  # noqa: E402
for k, n in counts().items():
    need(len(files[k]['rows']) == n, f'{k}: {len(files[k]["rows"])} came along, the old game has {n}')
    print(f'{k:14}{n:5} in the old game {len(files[k]["rows"]):5} here')
lines = sum(len(q['lines']) for q in files['people']['rows']); print(f'lines people say: {lines}')
print(f'{fine} fine, {len(wrong)} wrong'); print('\n'.join(wrong[:60])); sys.exit(bool(wrong))
