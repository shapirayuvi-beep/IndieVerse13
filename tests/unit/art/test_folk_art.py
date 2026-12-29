"""People and animals in the new look (stage R6): the movements are sound, everybody with a name has a figure, tools and a job, and missing files mean the old shapes."""
import json
import os
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from panda3d.core import NodePath

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'game')); sys.path.insert(0, str(ROOT / 'art' / 'lib'))

import moves  # noqa: E402
from cozy import assets3d, citylife, folk, squash  # noqa: E402

MODELS = ROOT / 'game' / 'assets' / 'models'


class Moves(unittest.TestCase):
    def test_every_rig_is_small_enough_for_the_card(self):
        for rig, (bones, clips) in moves.RIGS.items():
            names = [b[0] for b in bones]
            self.assertLessEqual(len(names), 40, rig); self.assertEqual(len(names), len(set(names)), rig)
            for i, (n, parent, _) in enumerate(bones):
                self.assertTrue(parent is None or names.index(parent) < i, f'{rig} {n}: a parent comes first')

    def test_every_turn_is_whole_and_every_loop_closes(self):
        for rig, (bones, clips) in moves.RIGS.items():
            for clip, (pose, speed) in clips.items():
                far = 0.0; steps = []; old = None
                for k in range(moves.N + 1):
                    now = moves.solve(bones, pose((k % moves.N) / moves.N)); at = np.array([moves.qrot(q, b[2]) + s for (q, s), b in zip(now, bones)])
                    self.assertTrue(all(abs(np.linalg.norm(q) - 1) < 1e-6 for q, _ in now), (rig, clip))
                    if old is not None:
                        steps.append(np.abs(at - old).max())
                    old = at; far = max(far, np.abs(at).max())
                self.assertGreater(speed, 0)
                self.assertLess(steps[-1], max(.02, 1.6 * max(steps[:-1])), f'{rig} {clip} jumps where it starts again')

    def test_feet_stay_near_the_ground(self):
        bones, clips = moves.RIGS['biped']; names = [b[0] for b in bones]
        for clip in ('idle', 'idle2', 'walk', 'talk', 'wave', 'hammer', 'polish', 'stir', 'read', 'play', 'sweep'):
            for k in range(0, moves.N, 2):
                S = moves.solve(bones, clips[clip][0](k / moves.N)); low = min(moves.qrot(S[names.index('foot' + s)][0], (.11 if s == 'L' else -.11, -.02, 0))[2] + S[names.index('foot' + s)][1][2] for s in 'LR')
                self.assertLess(abs(low), .07, (clip, k))


class Who(unittest.TestCase):
    def test_everybody_with_a_name_has_a_part(self):
        for genre, P in citylife.PEOPLE.items():
            for i, (name, _) in enumerate(P['talkers']):
                self.assertIn(name, folk.ROLES, genre); fig, tools, job = folk.role(name)
                usual = 'ghost' if name == 'Pale Agnes' else 'traveller' if genre == 'open' else P['extra'] if i % 2 else P['walkers']
                kind = folk.kind_of(name, (P['walkers'], P['extra'], usual), usual)
                self.assertTrue(any(m.endswith('_' + fig) for m in folk.KINDS[kind]), name)
                rig = {'ghost': 'ghost', 'jelly': 'jelly'}.get(kind, 'biped'); self.assertIn(job, moves.RIGS[rig][1], name)
                for t in tools:
                    self.assertTrue((MODELS / f'folk_things_{t}.bmz').exists(), t); self.assertEqual(rig, 'biped')

    def test_same_name_same_clothes(self):
        self.assertEqual(folk.dyes('critter', None, None, 'Mabel'), folk.dyes('critter', None, None, 'Mabel')); self.assertEqual(folk.seed_of('Pip'), folk.seed_of('Pip'))
        self.assertGreater(len({folk.dyes('critter', None, None, f'walker{i}') for i in range(58)}), 5)

    def test_every_city_has_its_kinds(self):
        for P in citylife.PEOPLE.values():
            for k in (P['walkers'], P['extra'], P['animal']):
                self.assertIn(k, folk.KINDS)


class Files(unittest.TestCase):
    def test_models_keep_the_budget(self):
        info = json.loads((MODELS / 'folk_moves.json').read_text(encoding='utf8'))
        for n in sorted({m for v in folk.KINDS.values() for m in v}):
            node = NodePath(squash.read(MODELS / (n + '.bmz'))); tris = lambda k: sum(g.node().getGeom(i).getPrimitive(0).getNumPrimitives() for g in node.findAllMatches(f'**/{k}') for i in range(g.node().getNumGeoms()))
            near = tris('lod0') + tris('veil0'); self.assertLessEqual(near, 9500 if n == 'folk_horse_saddled' else 8000, n)          # your own horse: only one is ever there, and its neck is right before your eyes
            self.assertGreater(near, 900, n); self.assertLess(tris('lod2') + tris('veil2'), near * .2, n)
            top = node if node.hasTag('rig') else node.getChild(0); self.assertIn(top.getTag('rig'), info)

    def test_old_look_and_missing_files_give_nothing(self):
        with mock.patch.dict(os.environ):
            os.environ.pop('COZY_ART', None); self.assertIsNone(folk.figure(NodePath('p'), 'critter'))
            os.environ['COZY_ART'] = '1'; folk._models.clear()
            with mock.patch.object(assets3d, '_get', return_value=None), mock.patch.object(folk, '_moves', None), mock.patch('builtins.print'):
                self.assertIsNone(folk.figure(NodePath('p'), 'critter'))
            folk._models.clear()


if __name__ == '__main__':
    unittest.main()
