"""Starlights: twelve little lanterns drifting in open space between the planets. Each one glows from far away,
gives points when your ship flies through it and carries a short note about the solar system. They are the first
reason to fly off the straight lines between planets. The Journal counts them."""
import math
import numpy as np
from panda3d.core import Vec3, Point3, CardMaker, NodePath
from . import look

NOTES = [
    "Hearth's campfire has never gone out. Someone always comes back to it.",
    "The Lantern Ring was built by people who wanted to read at night without waking anyone.",
    "On Kettle the tea is never too hot. The planet waits for you to be ready.",
    "Ironpeak's duellists bow before every match, and again after, whoever wins.",
    "Hollowmoon's ghosts are mostly shy. They only want someone to finish their stories.",
    "Bloomfall grows a new flower for every place nobody has walked yet.",
    "Tessera's cubes fold themselves at night, practising puzzles for the morning.",
    "Skyhop's platforms drift a little closer whenever someone is about to give up.",
    "Lumen keeps a telescope pointed at games nobody has found yet.",
    "Astra at the Bazaar remembers every ship she ever painted.",
    "The edge of the solar system is soft on purpose. Nobody here gets lost for long.",
    "Every indie game started as one person thinking: what if it felt like this?",
]


def _spots(world, n, rng):
    """places in open space: between pairs of planets, pushed off the straight line, never inside an atmosphere"""
    pl = world.planets
    out = []
    tries = 0
    while len(out) < n and tries < 2000:
        tries += 1
        a, b = rng.choice(len(pl), 2, replace=False)
        A, B = np.array(pl[a].center), np.array(pl[b].center)
        t = rng.uniform(0.3, 0.7)
        p = A + (B - A) * t
        side = np.cross(B - A, rng.normal(size=3)); side /= np.linalg.norm(side) + 1e-6
        p = p + side * rng.uniform(40, 110)
        if np.linalg.norm(p) > 640:
            continue
        if any(np.linalg.norm(p - np.array(q.center)) < q.atmo_top + 35 for q in pl):
            continue
        if any(np.linalg.norm(p - o) < 90 for o in out):
            continue
        out.append(p)
    return out


class Starlights:
    def __init__(self, g):
        self.g = g
        self.root = g.render.attachNewNode('starlights')
        rng = np.random.default_rng(42)
        from .world import glow_texture
        tex = glow_texture(64, (1, 1, 1))
        self.items = []
        cm = CardMaker('starlight'); cm.setFrame(-1, 1, -1, 1)
        got = set(g.save.get('starlights') or [])
        for i, p in enumerate(_spots(g.world, len(NOTES), rng)):
            n = self.root.attachNewNode('sl%d' % i)
            n.setPos(Point3(*p))
            core = n.attachNewNode(cm.generate()); core.setTexture(tex); core.setBillboardPointEye(); core.setScale(1.4)
            core.setColorScale(1.0, 0.92, 0.6, 1)
            halo = n.attachNewNode(cm.generate()); halo.setTexture(tex); halo.setBillboardPointEye(); halo.setScale(5.0)
            halo.setColorScale(1.0, 0.75, 0.4, 0.5)
            look.additive(n)
            if i in got:
                n.hide()
            self.items.append(dict(i=i, n=n, core=core, halo=halo, pos=Vec3(*p), got=i in got, ph=rng.uniform(0, 6.3)))
        self.t = 0.0

    def count(self):
        return sum(1 for it in self.items if it['got']), len(self.items)

    def update(self, dt):
        g = self.g
        self.t += dt
        t = self.t
        ship = g.ship.getPos(g.render)
        flying = g.mode in ('ship', 'auto')
        for it in self.items:
            if it['got']:
                continue
            k = 1.0 + 0.18 * math.sin(t * 2.2 + it['ph'])
            it['halo'].setScale(5.0 * k)
            it['n'].setZ(it['pos'].z + math.sin(t * 0.6 + it['ph']) * 1.2)
            if flying and (ship - it['n'].getPos()).length() < 7.0:
                self.collect(it)

    def collect(self, it):
        g = self.g
        it['got'] = True
        got = sorted(set((g.save.get('starlights') or []) + [it['i']]))
        g.save['starlights'] = got
        g.particles.burst(g.render, it['n'].getPos(), (1.0, 0.85, 0.5), 50, 8, 1.1, 0.35, 0)
        it['n'].hide()
        g.sfx('chime4', 0.5)
        have, total = self.count()
        g.add_points(120, f'Starlight {have} of {total}')
        g.ui.toast(f'Starlight {have} of {total}:  "{NOTES[it["i"]]}"', 7)
        if hasattr(g, 'journal_check'):
            g.journal_check()
