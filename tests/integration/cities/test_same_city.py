"""The new look must not change how a city plays: what you bump into, stand on, use, and where people and games are is the same in both looks."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[3] / 'game'


def both(genre, folder):
    run = [subprocess.Popen([sys.executable, 'tools/peek_city.py', genre, folder, '0,3,0,0'], cwd=GAME, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, COZY_ART='1', COZY_LISTS=os.path.join(folder, k + '.json'), **e))
           for k, e in (('new', {}), ('old', {'COZY_OLD_CITY': '1'}))]
    out = [r.communicate(timeout=170)[0].decode(errors='replace') for r in run]
    if any(r.returncode for r in run) and not all(os.path.exists(os.path.join(folder, k + '.json')) for k in ('new', 'old')):
        raise AssertionError('a city did not build:\n' + '\n'.join(q[-900:] for q in out))
    return out, [json.load(open(os.path.join(folder, k + '.json'))) for k in ('new', 'old')]


class SamePlay(unittest.TestCase):
    def same(self, genre):
        with tempfile.TemporaryDirectory() as d:
            out, (new, old) = both(genre, d)
        self.assertIn('new look', out[0]); self.assertNotIn('new look', out[1]); self.assertEqual(set(new), set(old))
        for k in old:
            if k != 'chimneys':          # the smoke rises where the new chimneys are
                with self.subTest(k):
                    self.assertEqual(new[k], old[k])

    def grown(self, genre):
        """the city has grown: all that stood in the old town still stands there, only its back and side walls are gone"""
        with tempfile.TemporaryDirectory() as d:
            out, (new, old) = both(genre, d)
        self.assertIn('new look', out[0]); self.assertEqual(set(new), set(old))
        for k in old:
            if k in ('chimneys', 'bounds'):
                continue
            with self.subTest(k):
                if k in ('route', 'seek', 'shrines', 'boards', 'talkers', 'tokens'):          # what has an order or a number keeps it
                    self.assertEqual(new[k][:len(old[k])], old[k])
                else:
                    have = [json.dumps(q) for q in new[k]]; gone = [q for q in old[k] if json.dumps(q) not in have]; self.assertLessEqual(len(gone), 3 if k == 'rects' else 0, gone[:5])
        self.assertLess(new['bounds'][0], old['bounds'][0] - 60); self.assertGreater(new['bounds'][3], old['bounds'][3] + 100)

    def test_kettleton(self): self.grown('cozy')          # since stage C2
    def test_hollow_town(self): self.grown('horror')      # since stage C3
    def test_prism_city(self): self.grown('puzzle')       # since stage C3
    def test_ironhold(self): self.same('pvp')
    def test_bounce_town(self): self.same('platformer')
    def test_the_wildlands(self): self.same('open')


if __name__ == '__main__':
    unittest.main()
