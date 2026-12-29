"""Asks the old game 400 times which games suit, and writes its answers for tests/run.gd:  py -3.13 godot/tests/make_ranking.py"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'game'))
from cozy import finds  # noqa: E402
from cozy.data import GAMES, GENRES  # noqa: E402

r = random.Random(20); ids = [g[0] for g in GAMES]; out = []


class Still:
    def random(self): return 0.0


for n in range(400):
    some = lambda k: r.sample(ids, r.randint(0, k))  # noqa: E731
    save = dict(taste={g: r.choice((-3, -1.5, -0.5, 0, 1, 2.5, 6, 8)) for g in GENRES if r.random() < .6}, heard=some(8), wish=some(5), owned=some(4), passed=some(5), offered=[r.choice(ids) for _ in range(r.randint(0, 24))])
    wants = r.sample(list(finds.SAYS), r.randint(0, 4)); genre = r.choice((None, *GENRES)); skip = some(3)
    order = finds.rank(save, wants, genre, skip, Still()); out.append(dict(save=save, wants=wants, genre=genre or '', skip=skip, order=order, why=[finds.why(g, wants) for g in order[:3]]))
(Path(__file__).parent / 'data/ranking.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf8', newline='\n'); print(len(out), 'answers')
