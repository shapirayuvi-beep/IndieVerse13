"""Kettleton as a full city (stage C2): the numbers the owner asked for, counted from the plan, and the rules for what people say."""
import sys
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[3] / 'game'; sys.path.insert(0, str(GAME))
from cozy import kettleton as plan          # noqa: E402
from cozy import townrooms, townsfolk          # noqa: E402


class Plan(unittest.TestCase):
    def test_size_and_districts(self):
        w = max(d['box'][2] for d in plan.DISTRICTS) - min(d['box'][0] for d in plan.DISTRICTS); h = max(d['box'][3] for d in plan.DISTRICTS) - min(d['box'][1] for d in plan.DISTRICTS)
        self.assertGreaterEqual(w, 360); self.assertGreaterEqual(h, 360); self.assertGreaterEqual(len(plan.DISTRICTS), 6)

    def test_places(self):
        keys = [p['key'] for p in plan.PLACES]; self.assertEqual(len(keys), len(set(keys)))
        inside = [k for k in keys if k != 'tea']; self.assertGreaterEqual(len(inside) + 1, 12); self.assertEqual(set(inside), set(townrooms.ROOMS))
        for k, ways in townrooms.WAYS.items():
            self.assertIn(k, keys); self.assertTrue(all(len(w) == 4 for w in ways.values()))
        for d in plan.DISTRICTS:
            if d['key'] != 'square':          # the old centre has the tea house
                self.assertTrue(any(d['box'][0] <= p['at'][0] <= d['box'][2] and d['box'][1] <= p['at'][1] < d['box'][3] for p in plan.PLACES), d['key'])

    def test_people(self):
        names = [q['name'] for q in plan.PEOPLE] + list(plan.MORE); self.assertEqual(len(names), len(set(names))); self.assertGreaterEqual(len(names), 30); self.assertGreaterEqual(len({q['fig'] for q in plan.PEOPLE}), 10)
        lines = [ln for q in plan.PEOPLE for ln in q['lines']] + [ln for v in plan.MORE.values() for ln in v]; self.assertEqual(len(lines), len(set(lines)))
        for q in plan.PEOPLE:
            with self.subTest(q['name']):
                self.assertGreaterEqual(len(q['lines']), 4); self.assertTrue(('in' in q) != ('at' in q)); self.assertTrue(all(ln.isascii() and 10 < len(ln) < 260 for ln in q['lines']))
        places = {p['key'] for p in plan.PLACES if p['key'] != 'tea'}; self.assertEqual({q['in'] for q in plan.PEOPLE if 'in' in q}, places)
        for k in places:
            self.assertTrue(1 <= sum(q.get('in') == k for q in plan.PEOPLE) <= 4)

    def test_people_talk_about_each_other(self):
        first = {q['name']: q['name'].split()[-1 if q['name'].split()[0] in ('Captain', 'Old', 'Mister') else 0] for q in plan.PEOPLE}; first.update({n: n for n in plan.MORE})
        about = [q['name'] for q in plan.PEOPLE if any(f in ln for n, f in first.items() if n != q['name'] for ln in q['lines'])]; self.assertGreaterEqual(len(about), 10)

    def test_stories_can_be_finished(self):
        names = {q['name'] for q in plan.PEOPLE} | set(plan.MORE); self.assertGreaterEqual(len(plan.THREADS), 5)
        for t in plan.THREADS:
            self.assertGreaterEqual(len(t['steps']), 3); self.assertTrue({s[0] for s in t['steps']} <= names, t['key']); done = {}
            for k, (who, line) in enumerate(t['steps']):
                for _ in range(len(plan.THREADS) + 1):          # they may have a piece of another story first
                    p = townsfolk.piece(plan, done, who, True)
                    self.assertIsNotNone(p, (t['key'], who)); done[p[0]['key']] = p[1] + 1
                    if p[0] is t:
                        break
                self.assertEqual(done[t['key']], k + 1)

    def test_events(self): self.assertGreaterEqual(len(plan.EVENTS), 4); self.assertLessEqual(plan.EVERY[1], 300)


class Lines(unittest.TestCase):
    def test_no_line_comes_back_while_new_ones_are_left(self):
        said = []; got = [townsfolk.next_line('abcde', said) for _ in range(5)]; self.assertEqual(sorted(got), [0, 1, 2, 3, 4])
        last = got[-1]; self.assertNotEqual(townsfolk.next_line('abcde', said), last)

    def test_one_line_is_enough(self): self.assertEqual([townsfolk.next_line('a', []) for _ in range(2)], [0, 0])

    def test_a_story_does_not_begin_with_a_stranger(self):
        t = plan.THREADS[0]; self.assertIsNone(townsfolk.piece(plan, {}, t['steps'][0][0], False))

    def test_a_path_knows_its_length_and_direction(self):
        p = townsfolk.Path([(0, 0), (3, 0), (3, 4)]); self.assertEqual(p.long, 7); self.assertEqual(p.at(5), (3.0, 2.0, 0.0, 1.0)); self.assertEqual(p.at(-1)[:2], (0.0, 0.0)); self.assertEqual(p.at(99)[:2], (3.0, 4.0))


if __name__ == '__main__':
    unittest.main()
