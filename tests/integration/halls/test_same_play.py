"""The new look may not change what a player can do: walls, steps, things to use, lamps, springs and the mini-game are the same as in the old look,
apart from the solid furniture named in ADDED. Opens a small window for each room (about ten seconds each); one room: test_same_play.py SamePlay.test_open"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[3] / 'game'
ADDED = {'cozy': 14, 'platformer': 3, 'puzzle': 7}           # new round things you cannot walk through: tea tables and posts, scaffolds, desks and globes


def lists(room, art):
    with tempfile.TemporaryDirectory() as d:
        e = dict(os.environ, COZY_LISTS=d + '/l.json', PEEK_QUIET='1'); e.pop('COZY_ART', None)
        if art:
            e['COZY_ART'] = '1'
        p = subprocess.run([sys.executable, 'tools/peek_hall.py', room, d, '0,2,0,0'], cwd=GAME, env=e, capture_output=True, text=True, timeout=110)
        assert os.path.exists(d + '/l.json'), p.stdout[-800:] + p.stderr[-800:]
        assert not art or 'new look' in p.stdout, 'the new look did not come on: ' + p.stdout[-300:]
        return json.load(open(d + '/l.json'))


class SamePlay(unittest.TestCase):
    def check(self, room):
        old, new = lists(room, False), lists(room, True); more = [c for c in new['circles'] if c not in old['circles']]
        self.assertEqual([c for c in new['circles'] if c in old['circles']], old['circles']); self.assertEqual(len(more), ADDED.get(room, 0))
        for k in old:
            if k != 'circles':
                self.assertEqual(old[k], new[k], k)


for _r in ('horror', 'pvp', 'open', 'cozy', 'puzzle', 'platformer', 'shop'):
    setattr(SamePlay, 'test_' + _r, lambda self, r=_r: self.check(r))

if __name__ == '__main__':
    unittest.main()
