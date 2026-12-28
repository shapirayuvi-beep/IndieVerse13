"""Game Match rules must stay as they are: right (+1) is wishlist, left (-1) is pass. Written before the M4 rebuild of the arena.
Run from the project root: py -3.13 -m unittest discover -s tests/unit/match"""
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'game'))
from cozy import stages  # noqa: E402
from cozy.game import Game  # noqa: E402

GAME_ID, GENRE = 'rookruin', 'pvp'


class FakeSave(dict):
    writes = 0

    def write(self):
        self.writes += 1


def make_game(taste=0, swipes=0, wish=(), mode='stage', busy=False, cur=GAME_ID):
    st = stages.MatchArena.__new__(stages.MatchArena); st.busy, st.cur, st.sliced = busy, cur, []
    st.slice = st.sliced.append
    ui = types.SimpleNamespace(said=[]); ui.toast = lambda text, t=0: ui.said.append(text)
    save = FakeSave(seen=[], swipes=swipes, taste={GENRE: taste}, wish=list(wish), last_liked=None, passed=[])
    return types.SimpleNamespace(stage=st, mode=mode, save=save, ui=ui)


class MatchRules(unittest.TestCase):
    def test_right_adds_to_wishlist_and_raises_taste(self):
        g = make_game(); Game.swipe(g, 1)
        self.assertEqual((g.save['wish'], g.save['passed'], g.save['last_liked']), ([GAME_ID], [], GAME_ID))
        self.assertEqual((g.save['taste'][GENRE], g.save['swipes'], g.save['seen']), (1, 1, [GAME_ID]))
        self.assertEqual((g.stage.sliced, g.save.writes), ([1], 1))

    def test_left_passes_and_lowers_taste_by_half(self):
        g = make_game(); Game.swipe(g, -1)
        self.assertEqual((g.save['wish'], g.save['passed'], g.save['last_liked']), ([], [GAME_ID], None))
        self.assertEqual((g.save['taste'][GENRE], g.save['swipes'], g.stage.sliced), (-0.5, 1, [-1]))

    def test_taste_never_goes_below_minus_three(self):
        g = make_game(taste=-3); Game.swipe(g, -1); self.assertEqual(g.save['taste'][GENRE], -3)

    def test_a_game_is_wished_only_once(self):
        g = make_game(wish=[GAME_ID]); Game.swipe(g, 1); self.assertEqual(g.save['wish'], [GAME_ID])

    def test_swipe_is_ignored_while_busy_without_a_card_or_outside_the_arena(self):
        for kw in (dict(busy=True), dict(cur=None), dict(mode='foot')):
            g = make_game(**kw); Game.swipe(g, 1); self.assertEqual((g.save['swipes'], g.stage.sliced), (0, []), kw)

    def test_fifth_swipe_finishes_the_quest(self):
        g = make_game(swipes=4); Game.swipe(g, 1); self.assertTrue(any('Quest done' in s for s in g.ui.said))


class OneSwingOneCard(unittest.TestCase):
    """The arena's clock can lag behind the real one on slow frames, so an old swing must not reach the next card."""
    WIDTH, SWING = 1000, 300     # a swing counts from 22% of the window width

    def setUp(self):
        for name in ('make_card', 'Parallel', 'LerpPosInterval', 'LerpScaleInterval'):
            p = mock.patch.object(stages, name); p.start(); self.addCleanup(p.stop)
        g = mock.MagicMock(); g.save = FakeSave(seen=[], owned=[], taste={}); g.win.getXSize.return_value = self.WIDTH
        self.swipes = []; g.swipe = self.swipes.append
        st = stages.MatchArena.__new__(stages.MatchArena)
        for name in ('root', 'portal', 'sword', 'title', 'info', 'card', 'lamps'):
            setattr(st, name, mock.MagicMock())
        st.g, st.t, st.swing, st.hist, st.busy, st.rings, st.bars = g, 0.0, 0.0, [], False, [], {}
        st.signs = {-1: mock.MagicMock(), 1: mock.MagicMock()}; st.cam_hpr = stages.Vec3(0, 0, 0)
        p = mock.patch.object(stages.Stage, 'update', lambda s, dt, x, y: setattr(s, 't', s.t + dt)); p.start(); self.addCleanup(p.stop)
        self.st = st

    def test_a_swing_counts_once(self):
        self.st.update(0.02, self.SWING, 0); self.assertEqual(self.swipes, [1])

    def test_the_end_of_a_swing_does_not_judge_the_next_card(self):
        self.st.update(0.02, self.SWING, 0)
        self.st.busy = True; self.st.update(0.02, self.SWING, 0)     # the hand is still moving while the card is cut
        self.st.next_card(); self.st.update(0.02, 0, 0)
        self.assertEqual(self.swipes, [1])

    def test_a_new_swing_still_judges_the_next_card(self):
        self.st.update(0.02, self.SWING, 0); self.st.next_card(); self.st.update(0.02, -self.SWING, 0)
        self.assertEqual(self.swipes, [1, -1])


if __name__ == '__main__':
    unittest.main()
