"""Prices and purchase rules of the Star Shop must stay as they are. Written before the M5 rebuild of Bazaar.
Run from the project root: py -3.13 -m unittest discover -s tests/unit/shop"""
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'game'))
from cozy import store  # noqa: E402
from cozy.game import Game  # noqa: E402

# every item and its price on 2026-12-24, before M5
PRICES = {'ship:acorn': 0,
 'ship:manta': 1400,
 'ship:needle': 1800,
 'ship:lantern': 1600,
 'ship:whale': 2400,
 'ship:saucer': 1500,
 'ship:bumble': 1200,
 'ship:prism': 3000,
 'ship:teapot': 2000,
 'paint:factory': 0,
 'paint:midnight': 500,
 'paint:sakura': 600,
 'paint:mint': 500,
 'paint:ember': 600,
 'paint:royal': 900,
 'paint:aurora': 800,
 'paint:snow': 500,
 'trail:classic': 0,
 'trail:ion': 400,
 'trail:rose': 400,
 'trail:emerald': 400,
 'trail:violet': 500,
 'trail:gold': 700,
 'decor:aquarium': 1200,
 'decor:jukebox': 1100,
 'decor:arcade': 1500,
 'decor:telescope': 900,
 'decor:beanbag': 400,
 'decor:planetlamp': 600,
 'decor:bonsai': 700,
 'decor:rocket': 800,
 'decor:piano': 1300,
 'decor:startree': 1000,
 'mood:warm': 0,
 'mood:aurora': 600,
 'mood:sakura': 600,
 'mood:ocean': 600,
 'mood:galaxy': 800,
 'cauldron': 900,
 'crystal': 600,
 'ghost': 300,
 'globe': 450,
 'cocoa': 150,
 'lamp': 350,
 'fern': 200,
 'rug': 500,
 'record': 700,
 'wp-isles': 180,
 'wp-pines': 180,
 'wp-paper': 220,
 'code-skin': 400,
 'code-level': 350,
 'code-ost': 300,
 'book-lantern': 650,
 'book-fold': 400}


class FakeSave(dict):
    writes = 0

    def write(self):
        self.writes += 1


def make_game(points, items=()):
    g = types.SimpleNamespace(save=FakeSave(points=points, items=list(items), ship='acorn', paint='factory', trail='classic', mood='classic'),
                              ui=types.SimpleNamespace(toast=lambda *a, **k: None), halls={}, inside=None,
                              _refresh_hud=lambda: None, apply_ship=lambda: None, shop_item=lambda iid: None)
    g.shop_equip = lambda iid, **k: Game.shop_equip(g, iid, **k)
    return g


class ShopRules(unittest.TestCase):
    def test_every_item_keeps_its_price(self):
        self.assertEqual({i['id']: i['price'] for i in store.ITEMS}, PRICES)

    def test_every_item_can_be_bought_with_exactly_its_price(self):
        for iid, price in PRICES.items():
            if price == 0:
                continue
            with self.subTest(iid):
                g = make_game(price); Game.shop_buy(g, iid)
                self.assertEqual((g.save['points'], g.save['items']), (0, [iid]))
                self.assertTrue(store.owned(g.save, iid)); self.assertGreaterEqual(g.save.writes, 1)

    def test_one_point_short_buys_nothing(self):
        for iid, price in PRICES.items():
            if price == 0:
                continue
            with self.subTest(iid):
                g = make_game(price - 1); Game.shop_buy(g, iid)
                self.assertEqual((g.save['points'], g.save['items'], g.save.writes), (price - 1, [], 0))

    def test_an_owned_item_is_not_paid_for_twice(self):
        iid = next(i for i, p in PRICES.items() if p)
        g = make_game(99999, [iid]); Game.shop_buy(g, iid)
        self.assertEqual((g.save['points'], g.save['items']), (99999, [iid]))

    def test_buying_something_to_wear_puts_it_on(self):
        for iid, price in PRICES.items():
            it = store.ITEM[iid]
            if price and it['cat'] in store.EQUIP_KEY:
                with self.subTest(iid):
                    g = make_game(price); Game.shop_buy(g, iid)
                    self.assertEqual(g.save[store.EQUIP_KEY[it['cat']]], it['ref'])


if __name__ == '__main__':
    unittest.main()
