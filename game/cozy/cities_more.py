"""The other cities of the galaxy in the new look (stage R9): Hollow Town, Ironhold, Prism City, Bounce Town and The Wildlands.

Each is a Town (cities_art.py) with its own models (art/towns/<city>_*.py), its own houses, colours and set pieces. Everything a player can bump into, climb or use
still comes from cities.py; here it only gets its shape. Nothing here may change a rect, a circle, a platform or a point.
"""
import math
import numpy as np
from panda3d.core import LODNode, NodePath, Point3
from . import assets3d, geo, look
from .cities_art import FRONT, NEEDED, TOWNS, Look, One, Town, WALLS, ladder, size
from .halls_art import unit
from .nightlight import NEON

TILES = ('ket_street', 'ket_street_b', 'ket_middle', 'ket_pave', 'ket_square', 'ket_slab', 'ket_rill', 'ket_bridge')
COMMON = TILES + ('hall_board', 'hall_frame', 'prop_barrel', 'prop_crate', 'prop_logs', 'prop_sacks')
own = lambda pre, names: tuple(pre + n for n in names.split())
flats = lambda names: tuple('f' + n for n in names)


def landmark(T, items, x, y, near=60.0):
    """a great building of its own: every stone near you, its rough shape beyond. items: (name, x, y, z, deg, s, more)"""
    lod = LODNode('blocks'); on = T.city.node.attachNewNode(lod); lod.setCenter(Point3(x, y, 6)); k = 0
    for lv, (a, b) in ((1 if T.low else 0, (0.0, near * (0.6 if T.low else 1.0))), (2, (near * (0.6 if T.low else 1.0), 1500.0))):
        S = One(); S.light = False
        for name, u, v, z, dg, s, kw in items:
            S.put(name, x + u, y + v, z, dg, s, **{**dict(lv=lv), **kw})
        n = on.attachNewNode('step'); k += S.melt(n); lod.addSwitch(b, a)
    return k


# ================================================================ Hollow Town
HW = tuple('hol_' + n[4:] for n in WALLS)
NEEDED['horror'] = COMMON + HW + flats(HW) + own('hol_', 'post quoin ridge barge dormer turret chimney lamp fence bench board wall tower gate shrine well bell cart coach stall sign_a sign_b tree tree_b tree_c tomb millwheel candle tent cat lantern '
    'c_side c_end c_tower c_butt c_door c_spire c_truss') + ('hollow_grave_a', 'hollow_grave_b', 'hollow_grave_c', 'thorn_bush', 'kettle_pumpkin', 'kettle_pumpkin_b')
NEEDED['horror'] += own('hol_', 'span play belfry timegate market lampcart skiff barge lantree papermoon ticket posters waxpot candles parts perch sheets teatable barrow lampbox bookpost deck dstep dpost '
    's_bread s_clock s_eye s_raven s_candle s_key s_book s_puppet s_hat s_bell s_cup s_lantern') + own('ket_', 'quay middle square')          # the districts round it (hollowtown.py)


class HollowLook(Look):
    """steep roofs of slate over crooked timbers"""
    pre, rise, slope, lean = 'hol_', 6.82, 4.6, 0.036
    kinds = {0: ('cottage', 'cottage', 'long'), 1: ('bakery', 'home', 'cross', 'home', 'tower'), 2: ('merchant', 'home', 'merchant', 'tower', 'cross')}
    front = dict(FRONT, home=('ket_g_win', 'ket_g_door', 'ket_g_logs'), tower=('ket_g_brick', 'ket_g_door', 'ket_g_win'))
    sign, awnings = dict(bakery='b', merchant='a', tower='b'), ()
    plaster = ((1.0, 1.0, 1.0), (0.90, 0.96, 1.04), (1.04, 0.94, 0.84), (0.84, 0.94, 0.86)); tile = ((1.0, 1.0, 1.0), (0.90, 0.84, 0.94), (0.80, 0.96, 0.92)); paint = ((1.0, 1.0, 1.0), (1.06, 0.95, 0.9), (0.9, 1.0, 0.95), (0.95, 0.95, 1.08))
    by_door = (('prop_barrel', 0.9), ('kettle_pumpkin', 0.9), ('kettle_pumpkin_b', 1.0), ('thorn_bush', 0.9), (None, 1.0), ('prop_crate', 0.8)); by_side = (('prop_logs', 1.1, 0.7, 90), ('thorn_bush', 1.2, 0.8, 30), ('prop_crate', 1.0, 0.6, 12), ('hol_cart', 0.9, 1.0, 90), ('prop_barrel', 1.0, 0.6, 5))


class Hollow(Town):
    style = HollowLook; pre = 'hol_'
    tiles = dict(ket_street=(0.62, 0.70, 0.80), ket_street_b=(0.58, 0.68, 0.76), ket_middle=(0.60, 0.68, 0.78), ket_pave=(0.66, 0.74, 0.80), ket_square=(0.62, 0.71, 0.78), ket_slab=(0.62, 0.70, 0.78), ket_rill=(0.58, 0.68, 0.76), ket_bridge=(0.60, 0.68, 0.76))
    grass, hay = (0.20, 0.27, 0.16), (0.31, 0.30, 0.18); ground = ('grass', ((0.72, 0.84, 0.74, 0.35), (0.72, 0.74, 0.72, 0.3), (0.8, 0.86, 0.92, 0.4)), (0.36, 0.38, 0.40)); blades = ((0.16, 0.22, 0.13), (0.24, 0.30, 0.16), (0.36, 0.38, 0.22), (0.46, 0.44, 0.28)); flowers = 0.0
    rill = (0.05, 0.13, 0.12); halo = (0.20, 0.52, 0.30); pool_col = (0.36, 0.95, 0.56); woods = ('hol_tree_b', 'hol_tree_c', 'hol_tree_c', 'hol_tree_b'); wood_size = 1.6
    bulb_cols = ((1.0, 0.66, 0.30), (0.45, 1.0, 0.60)); flag_cols = ((0.30, 0.22, 0.36), (0.20, 0.32, 0.28), (0.42, 0.40, 0.34)); lamp_at = (0.62, 4.55); gate_lamps = ((4.7, 1.65, 4.5, 1.6),); fences = ('hol_fence', 'hol_fence'); carts = ('hol_coach', 'hol_cart')

    def tree(self, x, y, h):
        nm = self.woods[int(abs(x * 3 + y)) % 4]; self.things.put(nm, x, y, 0, (x * 57 + y * 31) % 360, h / size(nm)[1].z, big=True)

    def by_gate(self, s, y0): self.things.put('kettle_pumpkin', s * 5.0, y0 + 2.6, 0, 30 * s, 1.1); self.things.put('thorn_bush', s * 7.4, y0 + 2.4, 0, 50 * s, 1.6)

    def centre(self, X, Y):
        """the Old Chapel: nobody has mended its roof for a hundred years, grass and ivy have moved in"""
        if self.night is not None:
            self.night.block(X, Y + 4, 12, 20, 0, 9.5); self.night.block(X, Y - 7, 5, 5, 0, 19.9); self.night.lump(X, Y - 7, 2.6, 19.9, 20.0, 28.0)
        L = []; put = lambda name, u, v, z=0.0, dg=0.0, s=1.0, **kw: L.append((name, u, v, z, dg, s, kw))
        for i in range(4):
            for s in (-1, 1):
                put('hol_c_side', s * 6, -3.5 + 5 * i, 0, 90 * s); put('hol_c_side', s * 5.55, -3.5 + 5 * i, 0, -90 * s, lv=2, glow=False)          # its inner face, seen through the windows and the open roof
        put('hol_c_end', 0, 14, 0, 180); put('hol_c_end', 0, 13.55, 0, 0, lv=2, glow=False); put('hol_c_end', 0, -6, 0, 0, glow=False); put('hol_c_end', 0, -5.55, 0, 180, lv=2, glow=False)
        for i in range(4):
            put('hol_c_truss', 0, -3.2 + 5 * i, 0)
        rng = np.random.default_rng(12); a = math.radians(47); st = 4.6
        for s in (-1, 1):                       # what is left of its slates
            for i in range(6):
                for row in range(2):
                    if rng.random() < (0.72, 0.30)[row]:
                        o = 6.35 - row * 4.0 * math.sin(a); put('hol_roof' if i % 2 else 'hol_roof_b', s * o, -4.3 + 3.35 * i, 8.75 + row * 4.0 * math.cos(a), 90 * s, tilt=-47 + rng.uniform(-1.5, 1.5), sx=3.3 / 3.1, sz=4.0 / st, roll=rng.uniform(-2, 2))
        for dg in (0, 90, 180, 270):
            fx, fy = unit(dg); put('hol_c_tower', fx * 2.5, -7 + fy * 2.5, 0, dg, glow=None if dg != 180 else False)
        for sx in (-1, 1):
            for v in (-9.4, -4.7):
                put('hol_c_butt', sx * 2.6, v)
        put('hol_c_door', 0, -9.62); put('hol_c_spire', 0, -7, 19.9)
        landmark(self, L, X, Y); self.lamps += [(X + s * 1.9, Y - 10.2, 3.6, 1.2) for s in (-1, 1)]; self.site_pool(X, Y - 12, 5.0, 0.10); T = self.things
        for s in (-1, 1):
            T.put('hol_lamp', X + s * 3.6, Y - 11.4, 0.05, 0, 1.0, big=True); T.put('hol_tree_c' if s > 0 else 'hol_tree_b', X + s * 9.5, Y + 11, 0, 70 * s, 1.35, big=True)
            for v in (-4, 1, 6, 11):
                T.put('thorn_bush', X + s * 7.4, Y + v, 0.03, 40 * v, 1.5)

    def beds(self):
        T = self.things
        for i, (x, y) in enumerate(self.city.notes.graves):
            T.put('hollow_grave_' + 'abc'[int(abs(x * 7 + y * 3)) % 3], x, y, 0.02, 9 * math.sin(x * 3 + y), 1.0, tilt=5 * math.sin(x + y * 5), roll=5 * math.sin(x * 2 - y))
            if i % 3 == 0:
                T.put('thorn_bush', x + 0.8, y + 0.4, 0, 70 * i, 0.7)
        x, y = self.city.life.fortune; T.put('hol_tent', x, y, 0.03, -52, 1.0, big=True); self.lamps.append((x, y, 1.6, 1.4))

    def arena(self, pave, cx, cy, x0, y0, x1, y1):
        """Candle Night: ten stones with a candle each among the graves"""
        T = self.things
        for q in self.city.play.candles:
            T.put('hol_candle', q['x'], q['y'], 0.04, 37 * q['x'])
        for s in (-1, 1):
            T.put('hol_lamp', cx + s * 3.4, y0 + 1.2, 0.05, 0, 0.9, big=True)

    def place(self, n, cx, cy):
        T = self.things; c = self.city
        if n % 2 == 0:                          # Raven Square and Lantern Lane: a tree older than the town, black birds in one, lights in the other
            s = 12.5 / 14.4; T.put('hol_tree', cx, cy, 0, 200 * n, s, big=True)
            for i in range(6 if n else 3):
                a = (i + 0.5) / (6 if n else 3) * math.tau; x, y = cx + math.cos(a) * 7.6, cy + math.sin(a) * 7.6
                if n:
                    self.pole(x, y, 3.6); self.wire((x, y, 3.5), (cx + math.cos(a) * 0.7, cy + math.sin(a) * 0.7, 5.4), 0.5, 7)
                    b = a + math.tau / 6; self.wire((x, y, 3.5), (cx + math.cos(b) * 7.6, cy + math.sin(b) * 7.6, 3.5), 0.6, 6); T.put('hol_lantern', x * 0.5 + cx * 0.5, y * 0.5 + cy * 0.5, 3.45, 40 * i, 1.1); self.lamps.append((x * 0.5 + cx * 0.5, y * 0.5 + cy * 0.5, 3.6, 1.1))
                else:
                    T.put('hol_lantern', cx + math.cos(a) * 2.6, cy + math.sin(a) * 2.6, 3.6, 40 * i, 1.2); self.lamps.append((cx + math.cos(a) * 2.6, cy + math.sin(a) * 2.6, 3.7, 1.2))
        elif n == 1:                            # The Graveyard: the house of a family nobody remembers
            T.put('hol_tomb', cx, cy, 0.02, 0, 1.0, big=True)
            for i in range(10):
                a = i / 10 * math.tau + 0.3
                if abs(math.sin(a) + 1) > 0.15:
                    T.put('hollow_grave_' + 'abc'[i % 3], cx + math.cos(a) * 5.4, cy + math.sin(a) * 5.4, 0.02, 10 * math.sin(i * 7), 0.9, tilt=6 * math.sin(i * 3))
        else:                                   # Mill Pond: the wheel still turns when nobody looks
            T.put('hol_millwheel', cx, cy, 0.02, 25, 1.0, big=True); self.water.append((cx - 1.3, cy - 1.3, cx + 1.3, cy + 1.3, 0.26)); T.put('hol_cart', cx + 4.6, cy + 2.4, 0.03, 140); T.put('prop_sacks', cx + 3.4, cy + 3.2, 0.03, 20)
        for i in range(4):
            a = i / 4 * math.tau + 0.5; T.put('hol_bench', cx + math.cos(a) * 6.2, cy + math.sin(a) * 6.2, 0.06, math.degrees(a) - 90)

    def around(self, what, at, P):
        if 'Well' in what:
            at('hol_well', -4.8, 0.6, 14, 1.15); at('thorn_bush', 4.4, 1.4, 60, 1.6); at('prop_barrel', 4.6, -1.0, 20); at('kettle_pumpkin', -4.0, -2.4, 40)
        elif 'Bell' in what:
            at('hol_bell', 4.9, 1.0, -16, 1.25); at('prop_crate', -4.6, 0.8, 24); at('thorn_bush', -4.4, 2.6, 10, 1.5)
        elif 'Grave' in what:
            at('hol_tree_c', -5.2, 3.0, 40, 1.25); at('hol_tree_b', 5.4, 2.6, 200, 1.1); [at('hollow_grave_' + 'abc'[q % 3], (-1) ** q * (4.4 + 0.5 * (q % 3)), -4.2 + 1.7 * (q // 2), 8 * (-1) ** q) for q in range(8)]
        else:
            at('hol_cart', -5.0, 0.4, 24, 1.15); at('hol_stall', 5.3, 1.6, -30, 0.95); at('prop_crate', -4.8, -2.2, 10); at('prop_barrel', 4.2, -2.4, 70)

    def stall(self, i, x, y, dg, aw):
        fx, fy = unit(dg); self.things.put('hol_stall', x - fx * 0.46, y - fy * 0.46, 0, dg, 1.0, big=True, tint=((1.0, 1.0, 1.0), (0.84, 1.02, 0.96), (1.12, 0.96, 0.84))[i % 3])

    def lights(self):
        """a few lanterns on ropes, never a festival"""
        c = self.city; y0 = c.y0; T = self.things
        for i, y in enumerate((14.0, 26.5, 45.0, 57.0, 66.0)):
            a, b = self.hold(0, y0 + y, -1, 5.2), self.hold(0, y0 + y, 1, 5.2); self.wire((a, y0 + y, 5.2), (b, y0 + y, 5.2), 1.0, 0)
            for q in (0.22, 0.5, 0.78):
                x = a + (b - a) * q; z = 5.2 - 4 * q * (1 - q) - 0.36; T.put('hol_lantern', x, y0 + y, z, 30 * i, 1.0); self.lamps.append((x, y0 + y, z + 0.1, 0.9))
        for x in (-72.0, -36.0, 36.0, 72.0):
            for j in range(5):
                y = y0 + 36 * j + (13.0 if j % 2 else 24.0)
                if not (abs(x) == 36 and 72 < y - y0 < 144):
                    a, b = self.hold(x, y, -1, 4.8), self.hold(x, y, 1, 4.8); self.wire((a, y, 4.8), (b, y, 4.8), 0.6, int((b - a) * 0.8), flags=(j + int(x / 36)) % 2 == 0)


TOWNS['horror'] = Hollow


# ================================================================ Ironhold
IW = own('iro_', 'g_wall g_win g_forge g_door g_shop u_wall u_win u_slit u_banner u_banner_b u_gallery gable')
NEEDED['pvp'] = COMMON + IW + flats(IW) + ('ket_roof', 'ket_roof_b', 'fket_roof', 'fket_roof_b', 'ket_ridge') + own('iro_', 'parapet deck quoin post chimney turret stair lamp fence bench board wall tower gate shrine anvil forge lion rack stake dummy straw bows helmet stall cart sign_a sign_b ring ring_arch ring_gate stone') + (
    'arena_sword', 'arena_statue_a', 'arena_statue_b', 'iron_brazier', 'iron_banner_a', 'iron_banner_b', 'hearth_pine', 'hearth_pine_b', 'hearth_pine_c')
BAY, G, U = 3.1, 3.0, 2.6
FORT = dict(smith=('iro_g_forge', 'iro_g_door', 'iro_g_win'), arms=('iro_g_shop', 'iro_g_door', 'iro_g_shop'), hall=('iro_g_win', 'iro_g_door', 'iro_g_win'), guard=('iro_g_wall', 'iro_g_door', 'iro_g_forge'), craft=('iro_g_win', 'iro_g_door', 'iro_g_shop'))
OVER = (('u_win', 'u_gallery', 'u_win'), ('u_banner', 'u_win', 'u_banner_b'), ('u_win', 'u_win', 'u_win'), ('u_slit', 'u_gallery', 'u_slit'), ('u_banner_b', 'u_gallery', 'u_banner'))


def roofed(put, w, d, top, tint, rise, slope, panels, ridge, names=('gable', 'gable'), front=True, out=0.45, **kw):
    """two slopes of panels and two gables on a house w by d; front: a gable looks at the street"""
    S, R = (w, d) if front else (d, w); k = S / 9.2; q0 = 90 if front else 0; p = math.atan(rise / 4.6); ln = (S / 2 + out) / math.cos(p); rl = R + 2 * out if out else R; m = max(2, round(rl / BAY)); st = ln / 2 / slope; apex = top + rise * k
    along = lambda dg, t, o: (math.sin(math.radians(dg)) * o + math.cos(math.radians(dg)) * t, -math.cos(math.radians(dg)) * o + math.sin(math.radians(dg)) * t)
    for i, s in enumerate((0, 180)):
        put(names[i], *along(q0 + s + 90, 0, R / 2), top, q0 + s + 90, sx=k, sz=k, **kw)
        for row in range(2):
            o = S / 2 + out - row * ln / 2 * math.cos(p); z = top - out * rise / 4.6 + 0.12 + row * ln / 2 * math.sin(p)
            for j in range(m):
                put(panels, *along(q0 + s, (j + 0.5) * rl / m - rl / 2, o + 0.05), z, q0 + s, tilt=math.degrees(p) - 90, sx=rl / m / BAY, sz=st, tint=tint)
    for j in range(m):
        put(ridge, *along(q0, (j + 0.5) * rl / m - rl / 2, 0), apex + 0.08, q0, 'near', sx=rl / m / BAY, tint=tint)
    return apex, along, q0, S, R


def pieces(h):
    """the list a house is written into and the function that writes: name, sideways, backwards, up, turn, 'near' or None"""
    x, y, face = h['x'], h['y'], h['face']; a = math.radians(face); ca, sa = math.cos(a), math.sin(a); deep = []; z0 = h.get('z', 0.0)

    def put(name, u, v, z, dg=0.0, only=None, **kw):
        deep.append((name, x + u * ca - v * sa, y + u * sa + v * ca, z + z0, face + dg, 'side' if only is None and dg != 0 and '_g_' in name + '_' or only is None and dg != 0 and '_u_' in name else only, kw))
    return deep, put, lambda u, v, z=0.12: (x + u * ca - v * sa, y + u * sa + v * ca, z + z0)


def fort(T, h, far_only=False):
    """a house of Ironhold: squared red stone, a battlement or a crow-stepped gable on top"""
    w, d, H0 = h['w'], h['d'], h['h']; R = np.random.default_rng(int(abs(h['x']) * 131 + abs(h['y']) * 17)); deep, put, P = pieces(h); n = int(np.clip(round((H0 - 3.4) / U), 1, 3)); kind = tuple(FORT)[int(R.integers(5))]; top = G + U * n; f = -d / 2; bl = w / 3
    tone = ((1.0, 1.0, 1.0), (1.08, 0.96, 0.88), (0.92, 0.88, 0.90), (1.10, 1.04, 0.94))[h['wall'] % 4]; gabled = R.random() < 0.42
    for fl in range(n + 1):
        z = 0.0 if fl == 0 else G + U * (fl - 1); over = OVER[int(R.integers(len(OVER)))]
        for dg, L, off in ((0, w, d / 2), (90, d, w / 2), (180, w, d / 2), (-90, d, w / 2)):
            m = 3 if dg == 0 else max(2, round(L / BAY)); b = math.radians(dg); ux, uy, ox, oy = math.cos(b), math.sin(b), math.sin(b), -math.cos(b)
            for i in range(m):
                t = (i + 0.5) * L / m - L / 2
                if dg == 0:
                    nm = FORT[kind][i] if fl == 0 else 'iro_' + ('u_wall' if h['poster'] and i == 2 and fl == 1 else 'u_win' if over[i] == 'u_gallery' and fl != 1 else over[i])
                else:
                    nm = 'iro_' + (('g_wall', 'g_win', 'g_wall') if fl == 0 else ('u_wall', 'u_win', 'u_slit', 'u_win'))[int(R.integers(3 if fl == 0 else 4))]
                put(nm, ox * off + ux * t, oy * off + uy * t, z, dg, sx=L / m / BAY, tint=tone, glow=None if R.random() < (0.8 if dg == 0 else 0.45) or nm == 'iro_g_forge' else False)
        for su in (-1, 1):
            for sv in (-1, 1):
                put('iro_quoin' if fl == 0 else 'iro_post', su * (w / 2 - 0.1), sv * (d / 2 - 0.1), z, {(-1, -1): 0, (1, -1): 90, (1, 1): 180, (-1, 1): 270}[su, sv] if fl == 0 else 0, 'near' if sv < 0 else 'close', sz=1.0)
    if gabled:
        apex, along, q0, S, R_ = roofed(put, w, d, top, ((1.10, 0.62, 0.52), (0.62, 0.66, 0.84), (0.86, 0.72, 0.62))[h['roof'] % 3], 4.93, 3.75, 'ket_roof_b' if R.random() < 0.5 else 'ket_roof', 'ket_ridge', ('iro_gable', 'iro_gable'), R.random() < 0.7, 0.0, glow=None if R.random() < 0.7 else False)
        u, v = along(q0, R_ * 0.26, -S * 0.12); put('iro_chimney', u, v, apex - 2.7, 0, None); T.city.chimneys.append((*P(u, v)[:2], apex + 0.6))
    else:
        for dg, L, off in ((0, w, d / 2), (90, d, w / 2), (180, w, d / 2), (-90, d, w / 2)):
            m = max(2, round(L / BAY)); b = math.radians(dg)
            for i in range(m):
                t = (i + 0.5) * L / m - L / 2; put('iro_parapet', math.sin(b) * off + math.cos(b) * t, -math.cos(b) * off + math.sin(b) * t, top + 0.02, dg, None, sx=L / m / BAY)
        for i in range(2):
            for j in range(2):
                put('iro_deck', (i - 0.5) * w / 2, (j - 0.5) * d / 2, top, 0, None, sx=w / 2 / BAY, sy=d / 2 / BAY)
        put('iro_chimney', w * 0.28, d * 0.25, top - 0.4, 0, None); T.city.chimneys.append((*P(w * 0.28, d * 0.25)[:2], top + 3.0))
        if n > 1 and R.random() < 0.7:
            put('iro_turret', (-1 if R.random() < 0.5 else 1) * (w / 2 - 0.1), f + 0.1, top - 2.3, 0, None)
    if kind in ('smith', 'arms', 'craft'):
        put('iro_sign_a' if kind == 'smith' else 'iro_sign_b', bl * 0.52, f - 0.02, 2.2, 0, 'near')
    if not far_only:
        for s in (-1, 1):
            nm, k = (('prop_barrel', 0.95), ('iro_rack', 0.8), ('prop_crate', 0.95), (None, 1), ('prop_sacks', 0.9), ('prop_barrel', 0.9))[int(R.integers(6))]
            if nm:
                T.things.put(nm, *P(s * (w / 2 - 0.6), f - 0.62), h['face'] + R.uniform(-14, 14), k)
        s = -1 if R.random() < 0.5 else 1; r = R.random(); v = R.uniform(-0.2, 0.2) * d
        if r < 0.3:
            T.things.put('iro_stair', *P(s * w / 2, 0), h['face'] + 90 * s, 1.0)
        else:
            nm, off, turn, k = (('prop_logs', 0.7, 90, 1.1), ('iro_cart', 1.0, 90, 0.9), ('prop_crate', 0.6, 10, 1.0), ('iro_anvil', 1.4, 60, 0.7))[int(R.integers(4))]; T.things.put(nm, *P(s * (w / 2 + off), v), h['face'] + turn, k)
    return deep, (h['x'], h['y'], top)


class Iron(Town):
    pre = 'iro_'; paving = (1.0, 0.86, 0.76)
    tiles = dict({n: (1.02, 0.86, 0.76) for n in TILES}, ket_middle=(0.98, 0.80, 0.70), ket_square=(1.06, 0.92, 0.82), ket_slab=(1.05, 0.95, 0.86))
    grass, hay = (0.36, 0.36, 0.17), (0.58, 0.40, 0.22); blades = ((0.30, 0.32, 0.13), (0.44, 0.42, 0.18), (0.62, 0.50, 0.25), (0.74, 0.56, 0.32)); flowers = 0.05; ground = ('grass', ((1.0, 0.86, 0.62, 0.3), (1.2, 0.86, 0.68, 0.3), (1.35, 0.95, 0.8, 0.4)), (0.62, 0.42, 0.34))
    halo = (0.70, 0.36, 0.13); woods = ('hearth_pine', 'hearth_pine_b', 'hearth_pine', 'hearth_pine_c'); wood_size = 1.5; flag_cols = ((0.66, 0.16, 0.14), (0.18, 0.28, 0.50), (0.80, 0.62, 0.28)); bulb_cols = ((1.0, 0.72, 0.36),)
    lamp_at = (0.0, 4.75); gate_lamps = ((4.75, 1.75, 4.5, 1.7),); fences = ('iro_fence', 'iro_fence'); carts = ('iro_cart', 'iro_rack'); rings = (24.6, 27.0)

    def home(self, h, far=False): return fort(self, h, far)

    def tree(self, x, y, h):
        nm = self.woods[int(abs(x * 3 + y)) % 4]; self.things.put(nm, x, y, 0, (x * 57 + y * 31) % 360, h * 1.15 / size(nm)[1].z, big=True, leaf=(1.0, 1.0, 0.9))

    def by_gate(self, s, y0): self.things.put('iro_rack', s * 7.6, y0 + 2.6, 0, 180 + 12 * s); self.things.put('prop_barrel', s * 5.4, y0 + 2.9, 0, 30, 1.0)

    def bare(self, x, y): return math.hypot(x, y) < 16.5

    def sand(self, x, y, r, z, r2=None):
        """trodden sand, round (r) or square (r by r2 half sizes)"""
        from .halls_out import land
        n = 24; t = np.linspace(-1, 1, n + 1); X, Y = np.meshgrid(t, t, indexing='ij')
        if r2 is None:                          # a square pulled round
            k = np.maximum(np.abs(X), np.abs(Y)) / np.maximum(np.hypot(X, Y), 1e-6); X, Y = X * k, Y * k
        V = np.stack([x + X * r, y + Y * (r2 or r), z + 0.02 * np.sin(X * 17) * np.sin(Y * 13)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); a = (i * (n + 1) + j).ravel(); F = np.concatenate([np.stack([a, a + n + 1, a + n + 2], 1), np.stack([a, a + n + 2, a + 1], 1)])
        tone = np.array((0.62, 0.46, 0.29)) * (1 + 0.10 * np.sin(X * 9 + 2 * Y) * np.sin(Y * 7))[..., None]; land(self.site, V, F, tone.reshape(-1, 3), 'soil', ((1.5, 1.22, 0.92, 0.35),) * 3, (), 0.0, (0.62, 0.46, 0.30))

    def centre(self, X, Y):
        """the Champions' Ring"""
        L = []; put = lambda name, u, v, z=0.0, dg=0.0, s=1.0, **kw: L.append((name, u, v, z, dg, s, kw))
        for i in range(32):
            a = i / 32 * math.tau; dg = math.degrees(a) - 90; q = 'iro_ring_gate' if i % 8 == 0 else 'iro_ring'; put(q, math.cos(a) * 20, math.sin(a) * 20, 0.02, dg)
            if i % 8 in (2, 4, 6):
                put('iro_ring_arch', math.cos(a) * 20, math.sin(a) * 20, 0.02, dg)
        put('iro_stone', 0, 0, 0.0); put('arena_sword', 0, 0, 1.75, 72, 2.6)          # seen from its edge as you come up the avenue
        for a in (0.8, 2.4, 3.9, 5.5):
            put('iron_brazier', math.cos(a) * 12, math.sin(a) * 12, 0.05, 40 * a, 1.35); self.lamps.append((X + math.cos(a) * 12, Y + math.sin(a) * 12, 2.3, 1.9)); self.site_pool(X + math.cos(a) * 12, Y + math.sin(a) * 12, 4.5, 0.16)
        landmark(self, L, X, Y, 70.0); self.sand(X, Y, 19.2, 0.11)
        for i in range(8):
            a = (i + 0.5) / 8 * math.tau; self.things.put('iron_banner_a' if i % 2 else 'iron_banner_b', X + math.cos(a) * 24.4, Y + math.sin(a) * 24.4, 0.05, math.degrees(a) + 90, 1.2, big=True)

    def beds(self):
        T = self.things
        for x, y, i, n in self.city.notes.beds:
            T.put('iron_banner_a' if i % 2 else 'iron_banner_b', x, y, 0, 60 * i + 90, 0.72)
        for x, y in self.city.life.dummy_spots:
            T.put('iro_stake', x, y, 0.03, 0)

    def arena(self, pave, cx, cy, x0, y0, x1, y1):
        """the Archery Range: a line to stand on, five lanes, a wall of straw behind the targets"""
        T = self.things; f = self.floor; ly = self.city.play.line_y; n = int((x1 - x0 - 4) / 4); self.sand(cx, (ly + y0 + 1) / 2, (x1 - x0) / 2 - 1.5, 0.15, (ly - y0) / 2)
        for i in range(n):
            f.put('ket_slab', cx + (i + 0.5 - n / 2) * (x1 - x0 - 4) / n, ly, 0.12, 0, sx=(x1 - x0 - 4) / n, sy=0.5, tint=(1.4, 1.3, 1.15))
        m = max(1, round((x1 - x0 - 2) / 3.1))
        for i in range(m):
            T.put('iro_straw', x0 + 1 + (i + 0.5) * (x1 - x0 - 2) / m, y1 - 1.6, 0.02, 180 * (i % 2), 1.0, big=True, sx=(x1 - x0 - 2) / m / 3.1)
        T.put('iro_bows', cx - 5, ly - 1.6, 0.05, 0)
        for s in (-1, 1):
            T.put('iron_banner_a' if s < 0 else 'iron_banner_b', cx + s * (x1 - x0) / 2.4, ly - 1.0, 0.02, 0, 0.9, big=True)

    def place(self, n, cx, cy):
        T = self.things
        if n == 0:                              # Smithy Square: the anvil every hammer in town was tried on
            self.sand(cx, cy, 9.6, 0.15, 7.4); T.put('iro_anvil', cx, cy, 0.03, 24, 1.6, big=True)
            for s in (-1, 1):
                T.put('iro_forge', cx + s * 11.3, cy + 5.5, 0.03, -70 * s, 1.0); self.lamps.append((cx + s * 11.3, cy + 5.5, 1.7, 1.6))
        elif n == 2:                            # The Keep: the oldest tower, older than the wall
            T.put('iro_tower', cx, cy, 0.0, 20, 0.86, big=True)
            for i in range(4):
                a = i / 4 * math.tau + 0.2; T.put('iro_rack', cx + math.cos(a) * 4.6, cy + math.sin(a) * 4.6, 0.03, math.degrees(a) + 90)
        else:                                   # Archers' Yard and Shield Gate: a champion of old on a stone
            T.put('iro_stone', cx, cy, 0.0, 15, 0.76, big=True); T.put('arena_statue_a' if n == 1 else 'arena_statue_b', cx, cy, 0.92, 0, 0.72, big=True)
            for i in range(4):
                a = i / 4 * math.tau + math.pi / 4; T.put('iro_straw' if n == 1 else 'iro_rack', cx + math.cos(a) * 10.4, cy + math.sin(a) * 10.4, 0.02, math.degrees(a) - 90, 0.8 if n == 1 else 1.1)
        for i in range(4):
            a = i / 4 * math.tau + 0.5; T.put('iro_bench', cx + math.cos(a) * 6.4, cy + math.sin(a) * 6.4, 0.06, math.degrees(a) - 90)

    def around(self, what, at, P):
        if 'Anvil' in what:
            at('iro_anvil', -4.9, 0.4, 30, 1.0); at('iro_forge', 5.2, 1.4, -34, 0.95); at('prop_barrel', 4.4, -2.0, 20)
        elif 'Banner' in what:
            [at('iron_banner_a' if q % 2 else 'iron_banner_b', (-1) ** q * (4.2 + 0.7 * (q // 2)), -3.4 + 2.6 * (q // 2), 0, 0.95) for q in range(6)]
        elif 'Lion' in what:
            at('iro_lion', 5.0, 1.0, -30, 1.1); at('iro_bench', -4.8, -0.6, 60); at('hearth_pine_c', -5.2, 2.8, 0, 0.9)
        else:
            at('iro_rack', -4.7, 0.6, 26); at('iro_rack', -4.9, -2.0, 60); at('iro_dummy', 4.8, -1.4, -20, 1.0); at('iro_stake', 4.8, -1.4, 0); at('iro_cart', 5.2, 1.8, 40)

    def stall(self, i, x, y, dg, aw): self.things.put('iro_stall', x, y, 0, dg, 1.0, big=True, tint=((1.0, 1.0, 1.0), (0.92, 0.94, 1.04))[i % 2])

    def lights(self):
        """pennants over the avenue and cloth from house to house"""
        y0 = self.city.y0
        for i, y in enumerate((12.0, 21.0, 26.0, 43.0, 51.0, 60.0)):
            a, b = self.hold(0, y0 + y, -1, 6.2), self.hold(0, y0 + y, 1, 6.2); self.wire((a, y0 + y, 6.2), (b, y0 + y, 6.2), 1.1, int((b - a) * 2.0), flags=True)
        for x in (-72.0, -36.0, 36.0, 72.0):
            for j in range(5):
                y = y0 + 36 * j + (12.0 if j % 2 else 24.0)
                if not (abs(x) == 36 and 72 < y - y0 < 144):
                    a, b = self.hold(x, y, -1, 5.0), self.hold(x, y, 1, 5.0); self.wire((a, y, 5.0), (b, y, 5.0), 0.6, int((b - a) * 1.8), flags=True)


TOWNS['pvp'] = Iron


# ================================================================ Prism City
PW = own('pri_', 'g_wall g_glass g_lobby g_shop u_grid u_fins u_bands u_solid u_line u_prism')
NEEDED['puzzle'] = COMMON + PW + flats(PW) + own('pri_', 'g_edge edge parapet parapet_b deck plant mast garden bridge collar sign_a sign_b lamp fence bench board wall tower gate shrine hedge hedge_post heart spire pyramid plinth cube_a cube_b cube_c float_a float_b float_c '
    'glyph pad chime crystal gearframe stall cart dash') + ('clock_gear_a', 'clock_gear_b', 'clock_gear_c', 'hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d') + own('ket_', 'quay middle square steps cheek arm')
NEEDED['puzzle'] += own('pri_', 'vault dome observe core boiler library shell armil span tram rail sdeck sstep spost srail glowtree glowcap fern lily swan cabinet noodles table screen globes pipes valve press bots barrow scope dish s_bulb s_shelf s_robot s_stick s_bowl '
                        's_riddle s_compass s_gear s_star s_note s_lens s_bed')          # the city that grew round it (prismtown.py)
FACADE = ((('u_grid',) * 3, 'u_solid'), (('u_fins',) * 3, 'u_grid'), (('u_solid', 'u_line', 'u_solid'), 'u_solid'), (('u_prism',) * 3, 'u_fins'), (('u_bands',) * 3, 'u_solid'), (('u_grid', 'u_line', 'u_grid'), 'u_fins'), (('u_fins', 'u_prism', 'u_fins'), 'u_solid'), (('u_solid', 'u_prism', 'u_solid'), 'u_grid'))
HALLS = (('g_glass', 'g_lobby', 'g_glass'), ('g_shop', 'g_lobby', 'g_shop'), ('g_wall', 'g_lobby', 'g_glass'), ('g_shop', 'g_lobby', 'g_glass'), ('g_glass', 'g_lobby', 'g_shop'))


class PrismLook:
    """how the towers of one district look. faces: (front, sides) from the second floor up; halls: the street floor; tones; how many carry a blade of neon; what stands on the roofs"""
    lean = 0; faces, halls = FACADE, HALLS; tones = ((1.0, 1.0, 1.0),); blades = 0.62; roofs = ('pri_mast', 'pri_garden'); tile = ((1.0, 1.0, 1.0),)
    looks = dict(shop=('g_shop', 'g_lobby', 'g_shop'), glass=('g_glass', 'g_lobby', 'g_glass'), wall=('g_wall', 'g_lobby', 'g_wall'))          # the fronts of the places you can go into


def tower(T, h, far_only=False):
    """a tower of Prism City: a street floor of 4 m, then pieces of two floors; high ones step back once on their way up. Above the third floor flat pictures of the
    glass do: nobody gets nearer than ten metres to them"""
    w, d, H0 = h['w'], h['d'], h['h']; R = np.random.default_rng(int(abs(h['x']) * 131 + abs(h['y']) * 17)); deep, put, P = pieces(h); n = max(1, round((H0 - 4.0) / 6.0)); q = (H0 - 4.0) / 6.0 / n; f = -d / 2
    front, side = FACADE[int(R.integers(len(FACADE)))]; hall = HALLS[int(R.integers(len(HALLS)))]; tone = ((1.0, 1.0, 1.0), (0.90, 0.92, 1.0), (1.02, 0.94, 1.06), (0.88, 1.04, 1.08))[h['wall'] % 4]; step = n - max(1, n // 3) if n >= 3 and R.random() < 0.7 else 99; W, D = w, d; night = T.night is not None and not far_only

    S = h.get('style'); Z = h.get('z', 0.0)
    if S is not None:
        front, side = S.faces[int(R.integers(len(S.faces)))]; hall = S.looks.get(h.get('kind')) or S.halls[int(R.integers(len(S.halls)))]; tone = S.tones[h['wall'] % len(S.tones)]

    def rim(w, d, z, name):
        for dg, L, off in ((0, w, d / 2), (90, d, w / 2), (180, w, d / 2), (-90, d, w / 2)):
            m = max(2, round(L / BAY)); b = math.radians(dg)
            for i in range(m):
                t = (i + 0.5) * L / m - L / 2; put(name, math.sin(b) * off + math.cos(b) * t, -math.cos(b) * off + math.sin(b) * t, z, dg, None, sx=L / m / BAY, tint=tone)
        for i in range(2):
            for j in range(2):
                put('pri_deck', (i - 0.5) * w / 2, (j - 0.5) * d / 2, z, 0, None, sx=w / 2 / BAY, sy=d / 2 / BAY)
    for fl in range(n + 1):
        z = 0.0 if fl == 0 else 4.0 + 6.0 * q * (fl - 1); sz = q if fl else 1.0
        if fl - 1 == step:
            rim(W, D, z, 'pri_parapet'); W, D = w * 0.74, d * 0.74
        for dg, L, off in ((0, W, D / 2), (90, D, W / 2), (180, W, D / 2), (-90, D, W / 2)):
            m = 3 if dg == 0 else max(2, round(L / BAY)); b = math.radians(dg); ux, uy, ox, oy = math.cos(b), math.sin(b), math.sin(b), -math.cos(b)
            for i in range(m):
                t = (i + 0.5) * L / m - L / 2
                if fl == 0:
                    nm = hall[i] if dg == 0 else ('g_wall', 'g_glass', 'g_wall')[int(R.integers(3))]
                    if h['poster'] and dg == 0 and i == 2:
                        nm = 'g_wall'
                else:
                    nm = front[i] if dg == 0 else side
                lit = None if fl == 0 and dg == 0 or 'line' in nm or R.random() < (0.7 if dg == 0 else 0.5) else False
                if night and fl:                      # its windows are rooms (nightlight.py)
                    lit = lit if nm in ('u_line', 'u_prism') else False
                    T.night.bay(nm, lambda a, o, e, u=ox * off + ux * t, v=oy * off + uy * t, z=z: P(u + ux * a + ox * o, v + uy * a + oy * o, z + e), h['face'] + dg, L / m / BAY, sz, fl > 1)
                elif night and dg == 0 and nm != 'g_wall':
                    T.night.shop(lambda a, o, e, t=t: P(t + a, f + o, e), h['face'], L / m * 0.86, 2.5)
                put(('fpri_' if fl > 1 else 'pri_') + nm, ox * off + ux * t, oy * off + uy * t, z, dg, None if fl > 1 else None if dg == 0 else 'side', sx=L / m / BAY, sz=sz, tint=tone, glow=lit)
        for su in (-1, 1):
            for sv in (-1, 1):
                put('pri_edge' if fl else 'pri_g_edge', su * (W / 2 - 0.02), sv * (D / 2 - 0.02), z, 0, 'near', sz=sz)
    if night:
        x, y, _ = P(0, 0); turned = round(h['face'] / 90) % 2; g = 4.0 + 6.0 * q * (step - 1) if step < 99 else H0; own_r = np.random.default_rng(int(abs(h['x']) * 17 + abs(h['y']) * 131))
        T.night.block(x, y, *((d, w) if turned else (w, d)), Z, Z + g)
        if step < 99:
            T.night.block(x, y, *((D, W) if turned else (W, D)), Z + g, Z + H0)
        if own_r.random() < (0.62 if S is None else S.blades) and H0 > 9:
            s = -1 if own_r.random() < 0.5 else 1; hh = float(min(H0 - 5.4, own_r.uniform(3.4, 6.6))); T.night.blade(*P(s * (w / 2 - 0.35), f, 4.6), h['face'], hh, NEON[int(own_r.integers(len(NEON)))], int(own_r.integers(9999)))
    rim(W, D, H0, 'pri_parapet_b' if R.random() < 0.45 else 'pri_parapet'); r = R.random()
    put('pri_plant', W * 0.12, D * 0.18, H0 + 0.05, 0, None)
    if S is not None:
        put(S.roofs[int(r * 97) % len(S.roofs)], -W * 0.2, -D * 0.1, H0 + 0.05, 0, None) if r < 0.75 else None
    elif r < 0.4:
        put('pri_mast', -W * 0.25, D * 0.2, H0, 0, None)
    elif r < 0.75:
        put('pri_garden', -W * 0.05, -D * 0.22, H0 + 0.05, 0, None)
    if 'g_shop' in hall:
        put('pri_sign_a' if hall[0] == 'g_shop' else 'pri_sign_b', (-w if hall[0] == 'g_shop' else w) / 6, f - 0.06, 3.0, 0, 'near')
    if not far_only:
        for s in (-1, 1) if h.get('place') is None else ():
            if R.random() < 0.6:
                nm, k = (('pri_crystal', 0.6), ('pri_bench', 0.8), ('prop_crate', 0.9), ('pri_cart', 0.8))[int(R.integers(4))]; T.things.put(nm, *P(s * (w / 2 - 0.9), f - 0.72), h['face'], k)
    return deep, (h['x'], h['y'], H0 + Z)


class Prism(Town):
    style = None; pre = 'pri_'
    tiles = dict({n: (0.40, 0.46, 0.60) for n in TILES}, ket_middle=(0.34, 0.40, 0.54), ket_pave=(0.52, 0.58, 0.72), ket_square=(0.46, 0.52, 0.66), ket_slab=(0.62, 0.68, 0.82))
    grass, hay = (0.12, 0.20, 0.17), (0.17, 0.22, 0.24); ground = ('grass', ((0.55, 0.78, 0.80, 0.35), (0.6, 0.7, 0.85, 0.3), (0.7, 0.8, 1.0, 0.4)), (0.26, 0.30, 0.38)); blades = ((0.10, 0.18, 0.16), (0.15, 0.25, 0.22), (0.22, 0.30, 0.32), (0.32, 0.36, 0.46)); flowers = 0.0
    sheen = (0.06, 0.11, 0.20); rill = (0.05, 0.10, 0.16); halo = (0.16, 0.34, 0.46); pool_col = (0.45, 0.80, 1.0); wood_size = 1.0; flag_cols = ((0.30, 0.26, 0.50), (0.20, 0.36, 0.46), (0.52, 0.42, 0.28)); bulb_cols = ((0.62, 0.90, 1.0), (1.0, 0.78, 0.48))
    lamp_at = (0.45, 4.5); gate_lamps = (); fences = ('pri_fence', 'pri_fence'); carts = ('pri_cart',); rings = (11.2, 20.0, 26.0)

    def __init__(self, city, low):
        city.theme = dict(city.theme, amb=((0.46, 0.53, 0.70), (0.22, 0.21, 0.27), city.theme['amb'][2])); super().__init__(city, low)          # night, but you can see where you walk
        self.leaf = ((0.62, 0.86, 0.95), (0.72, 0.74, 1.05), (0.60, 0.92, 0.82), (0.86, 0.72, 1.0), (0.66, 0.84, 0.90))

    def home(self, h, far=False): return tower(self, h, far)

    def far_home(self, S, h, z): super().far_home(S, dict(h, h=h['h'] * 4.0 + 6 * (h['wall'] % 4), w=10.0, d=10.0), z)          # its skyline goes on behind the wall

    def bare(self, x, y): return math.hypot(x, y) < 6

    def by_gate(self, s, y0): self.things.put('pri_crystal', s * 8.4, y0 + 2.2, 0, 20 * s, 1.0)

    def pole(self, x, y, h): self.things.put('pri_edge', x, y, 0, 0, 0.4, sz=h / 6.0 / 0.4)

    def tree(self, x, y, h): super().tree(x, y, h); self.things.put('pri_pad', x, y, 0.02, 0, 0.62)

    def puddles(self):
        """what the evening's rain left in the streets"""
        if not look.ACTIVE or self.night is not None:          # the wet stones have puddles of their own
            return
        rng = np.random.default_rng(5); V, F = [], []; c = self.city
        for i in range(26 if self.low else 60):
            if i % 3 == 0:
                x, y = rng.uniform(-4.6, 4.6), c.y0 + rng.uniform(4, 68)
            elif i % 3 == 1:
                x, y = rng.choice((-72.0, -36.0, 36.0, 72.0)) + rng.uniform(-2.6, 2.6), c.y0 + rng.uniform(6, 194)
            else:
                a, r = rng.uniform(0, math.tau), rng.uniform(12.5, 27); x, y = c.plaza[0] + math.cos(a) * r, c.plaza[1] + math.sin(a) * r
            r = rng.uniform(0.7, 1.7); ph = rng.uniform(0, 6, 3); o = len(V); V.append((x, y, 0.032)); m = 18
            for j in range(m):
                a = j / m * math.tau; q = r * (1 + 0.24 * math.sin(2 * a + ph[0]) + 0.16 * math.sin(3 * a + ph[1]) + 0.08 * math.sin(5 * a + ph[2])); V.append((x + math.cos(a) * q * 1.35, y + math.sin(a) * q, 0.032)); F.append((o, o + 1 + j, o + 1 + (j + 1) % m))
        self.wet(V, F, (0.05, 0.08, 0.13))

    def centre(self, X, Y):
        """the Great Cube: its cage, its blocks and its heart turn above the plinth (cities.py turns them)"""
        landmark(self, [('pri_plinth', 0, 0, 0.0, 0, 1.0, {})], X, Y, 70.0); self.site_pool(X, Y, 15.0, 0.10); self.lamps.append((X, Y, 7.5, 5.0)); T = self.things
        for x, y in self.city.life.glyph_spots:
            T.put('pri_glyph', x, y, 0.0, 0, 1.0, big=True)
        for i in range(8):
            a = i / 8 * math.tau; T.put('pri_bench', X + math.cos(a) * 12.6, Y + math.sin(a) * 12.6, 0.05, math.degrees(a) - 90)
        for i in range(12):
            a = (i + 0.5) / 12 * math.tau; T.put('pri_crystal' if i % 3 == 1 else 'pri_lamp', X + math.cos(a) * 23.2, Y + math.sin(a) * 23.2, 0.05, math.degrees(a) + 90, 1.0, big=True)
        self.puddles()

    def beds(self):
        T = self.things; seen = set(); c = self.city
        for x, y, i, n in c.notes.beds:
            T.put('pri_crystal', x, y, 0, 25 * i, 1.0, big=True)
        for x0, y0, x1, y1 in c.notes.hedges:              # clipped hedges in stone troughs, a thin line of light at their foot
            L = max(x1 - x0, y1 - y0); m = max(1, round(L / 2.0)); dg = 0 if x1 - x0 > y1 - y0 else 90
            for i in range(m):
                x, y = (x0 + (i + 0.5) * L / m, y0) if dg == 0 else (x0, y0 + (i + 0.5) * L / m); key = (round(x, 1), round(y, 1))
                if key not in seen:
                    seen.add(key); T.put('pri_hedge', x, y, 0.02, dg, 1.0, tint=(1.7, 1.7, 1.6), sx=(L / m + 0.02) / 2.0)
            for p in ((x0, y0), (x1, y1)):
                key = ('p', round(p[0], 1), round(p[1], 1))
                if key not in seen and L > 20:
                    seen.add(key); T.put('pri_hedge_post', *p, 0.02, 0, 1.0, big=True)

    def arena(self, pave, cx, cy, x0, y0, x1, y1):
        """Memory Chimes: six pads round a post, set in a ring of pale stone"""
        T = self.things; f = self.floor; pave(x0 + 2, y0 + 2, x1 - 2, y1 - 2); X, Y = self.city.play.center; T.put('pri_chime', X, Y, 0.08, 0, 1.0, big=True)
        for x, y in self.city.play.pads:
            T.put('pri_pad', x, y, 0.05, 0, 1.0, big=True)
        for i in range(60):
            a = i / 60 * math.tau; f.put('ket_slab', X + math.cos(a) * 9.4, Y + math.sin(a) * 9.4, 0.08, math.degrees(a) + 90)
        for s in (-1, 1):
            T.put('pri_lamp', X + s * 9.9, Y, 0.05, -90 * s, 1.0, big=True)

    def gears(self, x, y, z, dg, s=1.0):
        """a stone frame in which three brass gears turn"""
        self.things.put('pri_gearframe', x, y, z, dg, s, big=True); c = self.city; a = math.radians(dg)
        for name, u, v, k, turn in (('clock_gear_b', -1.0, 2.0, 0.62, 14.0), ('clock_gear_c', 1.15, 2.65, 0.60, -21.0), ('clock_gear_c', 0.3, 3.95, 0.40, 30.0)):
            hold = c.node.attachNewNode('gear'); hold.setPos(x + (u * math.cos(a) - 0.2 * math.sin(a)) * s, y + (u * math.sin(a) + 0.2 * math.cos(a)) * s, z + v * s); hold.setH(dg); g = hold.attachNewNode('turn'); assets3d.place(g, name, (0, 0, 0), None, k * s); c.spin.append((g, 0, 0, turn))

    def place(self, n, cx, cy):
        T = self.things
        if n == 0:                              # The Hedge Maze: a knot of clipped hedges round a heart of glass
            for r in (5.2, 3.2):
                for dg in (0, 90, 180, 270):
                    fx, fy = unit(dg); m = round(r)
                    for i in range(m):
                        t = (i + 0.5) * 2 * r / m - r; T.put('pri_hedge', cx + fx * r - fy * t, cy + fy * r + fx * t, 0.02, dg, 1.0, sx=2 * r / m / 2.0, sz=1.0 if r > 4 else 1.35)
                for u in (-r, r):
                    for v in (-r, r):
                        T.put('pri_hedge_post', cx + u, cy + v, 0.02, 0, 1.0, big=True, sz=1.0 if r > 4 else 1.35)
            T.put('pri_heart', cx, cy, 0.0, 0, 1.9, big=True)
        elif n == 1:                            # Pyramid Park
            landmark(self, [('pri_pyramid', 0, 0, 0.0, 0, 1.0, {})], cx, cy, 50.0)
        elif n == 2:                            # Neon Square: three needles of glass, and hardly any neon
            for u, v, s, t in ((0, 0.4, 1.0, 0), (-3.4, -2.6, 0.62, 20), (3.5, -2.2, 0.72, 40), (2.6, 3.4, 0.45, 10), (-3.0, 3.2, 0.5, 30)):
                T.put('pri_spire', cx + u, cy + v, 0.0, t, s, big=True)
            for u, v in ((-4.9, 0.6), (4.9, 0.8), (0, -4.8), (0.2, 4.9)):
                T.put('pri_crystal', cx + u, cy + v, 0.02, 30 * u, 0.9)
        else:                                   # The Gearworks
            for i in range(4):
                fx, fy = unit(90 * i); self.gears(cx + fx * 4.4, cy + fy * 4.4, 0.0, 90 * i, 1.3)
            T.put('pri_tower', cx, cy, 0, 0, 0.72, big=True)
        self.lamps.append((cx, cy, 5.0, 2.6))
        for i in range(4):
            a = i / 4 * math.tau + math.pi / 4; T.put('pri_bench', cx + math.cos(a) * 9.6, cy + math.sin(a) * 9.6, 0.06, math.degrees(a) - 90)

    def around(self, what, at, P):
        if 'Maze' in what:
            return
        if 'Spire' in what:
            at('pri_spire', 5.0, 1.6, 10, 0.95); at('pri_spire', -4.8, 2.4, 40, 0.55); at('pri_crystal', -4.6, -1.4, 20)
        elif 'Pyramid' in what:
            at('pri_pyramid', 6.0, 2.0, 0, 0.42); at('pri_pyramid', -5.6, 2.8, 0, 0.28); at('pri_bench', -4.6, -1.0, 70)
        else:
            at('pri_crystal', -4.6, -1.6, 20); at('pri_cart', 4.8, -1.4, 60); x, y, z = P(0, 4.6); dg = self.face
            if abs(x) < self.city.W / 2 - 2 and y < self.city.y0 + self.city.D - 2:
                self.gears(x, y, 0.05, dg, 1.25)

    def stall(self, i, x, y, dg, aw): self.things.put('pri_stall', x, y, 0, dg, 1.0, big=True, tint=((1.0, 1.0, 1.0), (0.9, 1.05, 1.1), (1.1, 0.96, 1.0))[i % 3])

    def lights(self):
        """lines of light down the middle of the streets, and covered bridges from tower to tower"""
        c = self.city; y0 = c.y0; f = self.floor; T = self.things; xs, ys = c.xs, c.ys; inside = lambda x, y: abs(x) < 31.9 and ys[2] + 4 < y < ys[4] - 4
        for x in xs[1:-1]:
            for y in np.arange(y0 + 6, y0 + c.D - 3, 4.0):
                if abs(self.near36(y - y0)) > 6.5 and not inside(x, y):
                    f.put('pri_dash', x, y, 0.045)
        for y in ys[1:-1]:
            for x in np.arange(-c.W / 2 + 6, c.W / 2 - 3, 4.0):
                if min(abs(x - q) for q in xs[1:-1]) > 6.5 and not inside(x, y):
                    f.put('pri_dash', x, y, 0.045, 90)
        homes = [(h['x'], h['y'], *((h['w'], h['d']) if h['face'] in (0, 180) else (h['d'], h['w'])), h['h']) for h in c.notes.houses]; count = 0
        for x in xs[1:-1]:
            for a in homes:
                for b in homes:
                    if not (a[0] < x < b[0] and b[0] - a[0] < 26 and abs(a[1] - b[1]) < 5):
                        continue
                    y = (max(a[1] - a[3] / 2, b[1] - b[3] / 2) + min(a[1] + a[3] / 2, b[1] + b[3] / 2)) / 2; low = min(a[4], b[4]); u, v = a[0] + a[2] / 2, b[0] - b[2] / 2; L = v - u
                    for z in ((9.6, 17.4) if low > 24 else (9.6,) if low > 15 else ()):
                        n = max(2, round(L / 4)); count += 1; [T.put('pri_bridge', u + (i + 0.5) * L / n, y, z, 0, 1.0, big=True, sx=L / n / 4, glow=None if (i + count) % 3 == 0 else False) for i in range(n)]; [T.put('pri_collar', q, y, z, 0, 1.0, big=True) for q in (u + 0.1, v - 0.1)]
        self.bridges = count


TOWNS['puzzle'] = Prism


# ================================================================ Bounce Town
BW = own('bou_', 'g_wall g_win g_arch g_door g_shop u_wall u_round u_twin u_arch u_balcony')
NEEDED['platformer'] = COMMON + BW + flats(BW) + own('bou_', 'g_corner corner lip lip_c deck dome dome_b chimney slide ropes sign_a sign_b lamp fence bench board wall tower tower_b gate shrine pad cap_a cap_b cap_c cap_d stem trunk step deck_top flag block bubbler '
    'coil stall cart ball peg pole bunny coin') + ('hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d')
WASH = ((1.22, 0.76, 0.64), (0.78, 1.04, 1.24), (1.30, 1.06, 0.62), (0.86, 1.16, 0.82), (1.06, 0.88, 1.20), (1.32, 0.88, 0.58))          # limewash, in the order of the city's six wall colours


def plaster(T, h, far_only=False):
    """a house of Bounce Town: round corners, round windows and a flat roof exactly where the game lets you stand"""
    w, d, H0 = h['w'], h['d'], h['h']; R = np.random.default_rng(int(abs(h['x']) * 131 + abs(h['y']) * 17)); deep, put, P = pieces(h); n = 0 if H0 < 4.7 else max(1, round((H0 - 3.2) / 2.8)); q = H0 / (3.2 + 2.8 * n); f = -d / 2; plain = h.get('plain'); tone = WASH[h['wall'] % 6]
    low = (('g_win', 'g_door', 'g_win'), ('g_arch', 'g_door', 'g_arch'), ('g_shop', 'g_door', 'g_win'), ('g_arch', 'g_door', 'g_shop'), ('g_wall', 'g_door', 'g_win'))[int(R.integers(5))]; ups = (('u_round', 'u_balcony', 'u_round'), ('u_arch', 'u_arch', 'u_arch'), ('u_twin', 'u_arch', 'u_twin'), ('u_arch', 'u_balcony', 'u_arch'), ('u_round', 'u_twin', 'u_wall'), ('u_wall', 'u_round', 'u_wall'))
    for fl in range(n + 1):
        z = 0.0 if fl == 0 else (3.2 + 2.8 * (fl - 1)) * q; row = ups[int(R.integers(6))]; t2 = tone if fl % 2 == 0 else tuple(0.55 * c + 0.45 for c in tone)
        for dg, L, off in ((0, w, d / 2), (90, d, w / 2), (180, w, d / 2), (-90, d, w / 2)):
            m = 3 if dg == 0 else max(2, round(L / BAY)); b = math.radians(dg); ux, uy, ox, oy = math.cos(b), math.sin(b), math.sin(b), -math.cos(b)
            for i in range(m):
                t = (i + 0.5) * L / m - L / 2
                if dg == 0:
                    nm = 'u_wall' if fl and h['poster'] and fl == 1 and i == 2 else row[i] if fl else low[i]
                else:
                    nm = (('g_wall', 'g_win') if fl == 0 else ('u_wall', 'u_round', 'u_round'))[int(R.integers(2 if fl == 0 else 3))]
                put('bou_' + nm, ox * off + ux * t, oy * off + uy * t, z, dg, sx=L / m / BAY, sz=q, tint=t2, glow=None if R.random() < 0.3 else False)
        for su in (-1, 1):
            for sv in (-1, 1):
                put('bou_corner' if fl else 'bou_g_corner', su * (w / 2 - 0.3), sv * (d / 2 - 0.3), z, 0 if sv < 0 else 180, None if fl else 'near', sz=q, tint=t2)
    for dg, L, off in ((0, w, d / 2), (90, d, w / 2), (180, w, d / 2), (-90, d, w / 2)):
        m = max(2, round(L / BAY)); b = math.radians(dg)
        for i in range(m):
            t = (i + 0.5) * L / m - L / 2; put('bou_lip', math.sin(b) * off + math.cos(b) * t, -math.cos(b) * off + math.sin(b) * t, H0, dg, None, sx=L / m / BAY)
    for su in (-1, 1):
        for sv in (-1, 1):
            put('bou_lip_c', su * (w / 2 - 0.3), sv * (d / 2 - 0.3), H0, 0, None); put('bou_deck', su * w / 4, sv * d / 4, H0, 0, None, sx=w / 2 / BAY, sy=d / 2 / BAY)
    if h.get('coin'):
        put('bou_coin', 0, 0, H0, 0, None)
    if not plain:
        s = -1 if R.random() < 0.5 else 1
        if n and R.random() < 0.6:               # a domed look-out hung on a corner at the back, off the roof you run on
            put('bou_dome' if R.random() < 0.5 else 'bou_dome_b', s * (w / 2 + 0.35), d / 2 + 0.35, H0 - 0.5, 0, None)
        put('bou_chimney', -s * w * 0.22, d / 2 + 0.12, H0 - 0.25, 0, None); T.city.chimneys.append((*P(-s * w * 0.22, d / 2 + 0.12)[:2], H0 + 2.1))
    for i in (0, 2):
        if low[i] == 'g_shop':
            put('bou_sign_a' if i else 'bou_sign_b', (i - 1) * w / 3 * 0.52, f - 0.03, 2.5 * q, 0, 'near')
    if not far_only and not plain:
        for s in (-1, 1):
            nm, k = (('prop_barrel', 0.9), ('bou_ball', 1.0), (None, 1), ('prop_crate', 0.9), ('bou_bench', 0.8), ('bou_ball', 0.7))[int(R.integers(6))]
            if nm:
                T.things.put(nm, *P(s * (w / 2 - 0.7), f - 0.75), h['face'], k)
        s = -1 if R.random() < 0.5 else 1
        if H0 < 7.4 and R.random() < 0.6:        # a canvas slide along the side of the house
            T.things.put('bou_slide', *P(s * (w / 2 + 0.75), d / 2 - 1.2), h['face'], 1.0, big=True, sz=H0 / 4.0)
    return deep, (h['x'], h['y'], H0)


class Bounce(Town):
    style = None; pre = 'bou_'
    tiles = dict({n: (1.10, 0.96, 0.84) for n in TILES}, ket_middle=(1.16, 0.90, 0.76), ket_pave=(1.16, 1.06, 0.92), ket_square=(1.14, 1.0, 0.84), ket_slab=(1.10, 0.76, 0.62))
    grass, hay = (0.36, 0.52, 0.18), (0.56, 0.60, 0.24); ground = ('grass', ((0.95, 1.05, 0.72, 0.25), (1.05, 1.02, 0.76, 0.3), (1.25, 1.12, 0.9, 0.4)), (0.70, 0.56, 0.42)); blades = ((0.28, 0.44, 0.13), (0.40, 0.56, 0.18), (0.56, 0.66, 0.24), (0.74, 0.74, 0.34)); flowers = 0.3
    rill = (0.10, 0.32, 0.36); halo = (0.46, 0.34, 0.18); lamp_at = (0.92, 3.8); gate_lamps = (); fences = ('bou_fence', 'bou_fence'); carts = ('bou_cart', 'bou_ball'); wood_size = 1.1
    flag_cols = ((0.80, 0.28, 0.22), (0.22, 0.50, 0.56), (0.90, 0.66, 0.22), (0.46, 0.60, 0.28)); bulb_cols = ((1.0, 0.80, 0.44), (1.0, 0.52, 0.42), (0.55, 0.86, 0.90))

    def __init__(self, city, low):
        super().__init__(city, low); self.leaf = ((1.0, 1.15, 0.8), (1.15, 1.2, 0.75), (0.9, 1.1, 0.85), (1.5, 1.15, 0.6), (1.0, 1.05, 0.7)); N = city.notes
        for role, cx, cy, *_ in city.parks:
            if role[0] == 'shrine' and role[1] == 1:          # the tall tower you climb with the soft blocks
                self.stack = (cx, cy); N.houses.append(dict(x=cx, y=cy + 2, w=9.0, d=9.0, h=15.0, face=0, roof=0, wall=1, plain=True))

    def home(self, h, far=False): return plaster(self, h, far)

    def bare(self, x, y): return math.hypot(x, y) < 1

    def tower_turn(self, i): return i * 45

    def by_gate(self, s, y0): self.things.put('bou_ball', s * 8.2, y0 + 2.4, 0, 30, 1.5); self.shroom(s * 9.6, y0 + 2.6, 2.4, s + 1)

    def pole(self, x, y, h): self.things.put('bou_pole', x, y, 0, 0, 1.0, big=True, sz=h / 5.2)

    def shroom(self, x, y, h, i, r=1.4, z=0.0, squash=0.98):
        """a mushroom whose cap of radius r begins at height h"""
        k = r / 1.4; self.things.put('bou_stem', x, y, z, 50 * x, k, big=True, sz=(h + 0.05 * k) / k); self.things.put('bou_cap_' + 'abcd'[int(i) % 4], x, y, z + h, 47 * x + 31 * y, k, big=True, sz=squash / 0.98 / k)

    def centre(self, X, Y):
        """the Flag Tower: painted steps wind up its trunk to a round deck with a flag"""
        L = [('bou_trunk', 0, 0, 5.0 * i, 40 * i, 1.0, {}) for i in range(6)] + [('bou_deck_top', 0, 0, 30.5, 0, 1.0, {}), ('bou_flag', 0, 0, 30.5, 20, 1.0, dict(sx=1.5, sy=1.5))]
        for i in range(26):
            a = i * 0.62; L.append(('bou_step', math.cos(a) * 4.2, math.sin(a) * 4.2, 1.1 + i * 1.05, math.degrees(a) + 90, 1.0, dict(tint=WASH[i % 6])))
        landmark(self, L, X, Y, 70.0); T = self.things
        for i in range(10):
            a = i / 10 * math.tau; T.put('bou_bench', X + math.cos(a) * 13, Y + math.sin(a) * 13, 0.05, math.degrees(a) - 90)
        for i in range(12):
            a = (i + 0.5) / 12 * math.tau; x, y = X + math.cos(a) * 23, Y + math.sin(a) * 23; self.pole(x, y, 5.2); b = a + math.tau / 12; self.wire((x, y, 5.1), (X + math.cos(b) * 23, Y + math.sin(b) * 23, 5.1), 0.7, 18, flags=True)
            self.wire((x, y, 5.1), (X + math.cos(a) * 1.3, Y + math.sin(a) * 1.3, 24.0), 1.6, 34, flags=True)

    def beds(self):
        T = self.things; c = self.city
        for x, y, h, i in c.notes.shrooms:
            self.shroom(x, y, h - 0.2, i)
        for s in c.springs:
            T.put('bou_pad', s[0], s[1], 0.02, 40 * s[0], 1.0, big=True)

    def arena(self, pave, cx, cy, x0, y0, x1, y1):
        """Jelly Tag: a painted fence and three mushrooms to dodge round"""
        T = self.things; f = self.floor
        for i in range(int((x1 - x0) / 2)):
            for y in (y0 + 0.8, y1 - 0.8):
                x = x0 + 1 + i * 2
                if not (y == y0 + 0.8 and abs(x - cx) < 3):
                    T.put('bou_peg', x, y, 0.02, 40 * i, 0.9, tint=WASH[i % 6])
        for i in range(int((y1 - y0) / 2)):
            for x in (x0 + 0.8, x1 - 0.8):
                T.put('bou_peg', x, y0 + 1 + i * 2, 0.02, 40 * i, 0.9, tint=WASH[(i + 2) % 6])
        for i, (x, y) in enumerate(self.city.play.obst):
            self.shroom(x, y, 1.35, i, 2.0, squash=1.2)
        for i in range(44):
            a = i / 44 * math.tau; f.put('ket_slab', cx + math.cos(a) * 6.9, cy + math.sin(a) * 6.9, 0.07, math.degrees(a) + 90)

    def place(self, n, cx, cy):
        T = self.things
        for i, (dx, dy, hh) in enumerate(((0, 0, 7), (5, 3, 4.5), (-5, 2, 5.5), (2, -5, 3))):
            self.shroom(cx + dx, cy + dy, hh - 0.3, i + n, 2.6, squash=1.2)
        out = [(cx + math.cos(a) * 9.4, cy + math.sin(a) * 9.4, math.degrees(a) - 90) for a in (math.pi / 4 + i * math.pi / 2 for i in range(4))]
        for i, (x, y, dg) in enumerate(out):
            if n == 0:                          # Spring Square
                T.put('bou_coil', x, y, 0.03, 0, (1.0, 0.7)[i % 2], big=True)
            elif n == 1:                        # Mushroom Park
                self.shroom(x, y, 0.8 + 0.3 * i, i + 2, 0.9); self.shroom(x + 1.2, y - 0.8, 0.5, i, 0.55); T.put('bou_bench', x * 0.72 + cx * 0.28, y * 0.72 + cy * 0.28, 0.05, dg)
            elif n == 2:                        # Cloud Steps
                T.put('bou_block', x, y, 0.0, 20 * i, 0.42 + 0.1 * i, big=True, tint=WASH[(i * 2 + 1) % 6]); T.put('bou_ball', x + 1.4, y + 0.9, 0.03, 30 * i, 0.9)
            else:                               # Bubble Plaza
                T.put('bou_bubbler', x, y, 0.03, 90 * i, (1.05, 0.8)[i % 2], big=True)

    def around(self, what, at, P):
        if 'Candy' in what:
            X, Y = self.stack
            for sx, sy, m, c in ((X - 8, Y - 6, 1, 0), (X - 3, Y - 9, 2, 2), (X + 4, Y - 7, 3, 3), (X + 7, Y - 1, 4, 4)):
                for i in range(m):
                    self.things.put('bou_block', sx, sy, 3.0 * i, 90 * i, 1.0, big=True, tint=WASH[(c + i) % 6])
        elif 'Spring' in what:
            at('bou_coil', 4.8, 0.6, 0, 1.1); at('bou_coil', -4.6, 1.6, 0, 0.75); at('bou_ball', -4.2, -1.6, 0, 1.2); at('bou_ball', 4.4, -2.2, 60, 0.8)
        elif 'Mushroom' in what:
            for u, v, h, i, r in ((4.9, 1.0, 2.6, 0, 1.7), (-4.8, 1.8, 3.4, 1, 1.9), (-4.4, -1.6, 1.2, 2, 0.9), (5.4, -1.8, 0.9, 3, 0.7)):
                q = P(u, v)
                if abs(q[0]) < self.city.W / 2 - 2.5 and q[1] < self.city.y0 + self.city.D - 2.5:
                    self.shroom(q[0], q[1], h, i, r)
        else:
            at('bou_block', 5.2, 1.4, 14, 0.62, tint=WASH[1]); at('bou_block', 4.6, -1.6, 40, 0.34, tint=WASH[2]); at('bou_block', -5.0, 1.8, -20, 0.8, tint=WASH[4]); at('bou_ball', -4.4, -1.4, 0, 1.1)

    def stall(self, i, x, y, dg, aw): self.things.put('bou_stall', x, y, 0, dg, 1.0, big=True, tint=((1.0, 1.0, 1.0), (0.80, 1.0, 1.05), (1.05, 1.0, 0.80), (0.92, 1.05, 0.86))[i % 4])

    def lights(self):
        """flags and bulbs over every street, and a few rope bridges from window to window"""
        super().lights(); c = self.city; T = self.things; homes = [(h['x'], h['y'], *((h['w'], h['d']) if h['face'] in (0, 180) else (h['d'], h['w'])), h['h']) for h in c.notes.houses if not h.get('plain')]; k = 0
        for x in c.xs[1:-1]:
            for a in homes:
                for b in homes:
                    if a[0] < x < b[0] and b[0] - a[0] < 24 and abs(a[1] - b[1]) < 4 and min(a[4], b[4]) > 7.2 and k < 9:
                        u, v = a[0] + a[2] / 2, b[0] - b[2] / 2; n = 1; T.put('bou_ropes', (u + v) / 2, (a[1] + b[1]) / 2, 6.0, 0, 1.0, big=True, sx=(v - u) / 4.0); k += 1


TOWNS['platformer'] = Bounce


# ================================================================ The Wildlands
LW = own('wil_', 'g_wall s_wall g_win g_box s_win g_door g_shop gable gable_b roof roof_b')
PINES = (('hearth_pine', 9.0), ('hearth_pine_b', 6.4), ('hearth_pine_c', 4.5)); ROCKS = ('hearth_rock', 'hearth_rock_b', 'hearth_rock_c', 'hearth_rock_d')
NEEDED['open'] = COMMON + LW + flats(LW) + own('wil_', 'corner ridge barge chimney porch rail dormer leanto gate lamp fence bench board notice well walk pier canoe stone_a stone_b stone_c lintel shrine pump pumpwheel wagon lookout rack post scope explorer chest') + tuple(n for n, _ in PINES) + ROCKS + (
    'hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d', 'hearth_bush', 'hearth_bush_b', 'hearth_fern', 'hearth_reeds', 'hearth_pebbles', 'hearth_campfire', 'great_tree', 'great_tree_bits', 'old_tent', 'old_log')
# the nine houses round the well: the front from left to right, the roof, a porch over which bays, which side the chimney stands, loft windows, a wood shed on the other side
CABINS = (dict(front=('g_win', 'g_door', 'g_win'), roof='roof', porch=(1,), loft=()), dict(front=('g_shop', 'g_door', 'g_box'), roof='roof', porch=(1, 2), loft=(0,)), dict(front=('g_box', 'g_door', 'g_box'), roof='roof_b', porch=(), loft=()),
          dict(front=('g_wall', 'g_door', 'g_win'), roof='roof', porch=(0, 1, 2), loft=(-2.2, 2.2)), dict(front=('g_shop', 'g_door', 'g_shop'), roof='roof', porch=(1,), loft=(-2.0, 2.0)), dict(front=('g_win', 'g_door', 'g_wall'), roof='roof_b', porch=(1,), loft=()),
          dict(front=('g_box', 'g_door', 'g_win'), roof='roof', porch=(0, 1), loft=(1.9,)))
LOGS = ((1.0, 1.0, 1.0), (1.10, 0.98, 0.86), (0.86, 0.84, 0.82), (1.12, 0.90, 0.76), (0.94, 0.98, 0.92))


def cabin(T, i, x, y, z, deg):
    """a log house 8 m wide and 6.5 m deep; its door looks at the well"""
    q = CABINS[i % len(CABINS)]; R = np.random.default_rng(i + 40); deep, put, P = pieces(dict(x=x, y=y, face=deg)); tone = LOGS[i % 5]; H, RISE = 3.4, 2.6; pitch = math.atan(RISE / 3.25); side = 1 if i % 2 else -1
    for k, nm in enumerate(q['front']):
        put('wil_' + nm, (k - 1) * 2.667, -3.25, z, 0, None, tint=tone, glow=None if R.random() < 0.8 else False)
    for k in range(3):
        put('wil_g_win' if k == 1 and i % 3 == 0 else 'wil_g_wall', (k - 1) * 2.667, 3.25, z, 180, 'side', tint=tone, glow=False)
    for dg in (90, -90):
        s = 1 if dg == 90 else -1
        for k in (-1, 1):
            put('wil_s_win' if s != side and (k > 0) == (i % 2 == 0) else 'wil_s_wall', s * 4.0, k * 1.625, z, dg, 'side', tint=tone, glow=None if R.random() < 0.6 else False)
        put('wil_gable_b' if s != side else 'wil_gable', s * 4.0, 0, z + H, dg, None, tint=tone, glow=None if i % 2 else False)
    for su, sv, dg in ((-1, -1, 0), (1, -1, 90), (1, 1, 180), (-1, 1, 270)):
        put('wil_corner', su * 4.0, sv * 3.25, z, dg, None if sv < 0 else 'near', tint=tone)
    out = 0.55; ez = z + H - out * RISE / 3.25 + 0.2; tilt = math.degrees(pitch) - 90; rl = 9.2
    for s, dg in ((-1, 0), (1, 180)):
        for k in range(3):
            put('wil_' + q['roof'], (k - 1) * rl / 3, s * (3.25 + out), ez, dg, None, tilt=tilt, sx=rl / 3 / 3.1, tint=(1.0, 1.0, 1.0) if q['roof'] == 'roof_b' else (tone[0] * 1.06, tone[1], tone[2] * 0.96))
        for e in (-1, 1):
            put('wil_barge', e * rl / 2, s * (3.25 + out), ez - 0.02, dg, 'near', tilt=tilt)
    for k in range(3):
        put('wil_ridge', (k - 1) * rl / 3, 0, z + H + RISE + 0.22, 0, None, sx=rl / 3 / 3.1)
    for k in q['porch']:
        put('wil_porch', (k - 1) * 2.667, -3.25, z, 0, None)
        if k != 1:
            put('wil_rail', (k - 1) * 2.667, -3.25, z, 0, 'near')
    for u in q['loft']:
        put('wil_dormer', u, -2.6, z + H + 0.62, 0, None)
    put('wil_chimney', side * 4.42, 0.2, z, R.uniform(-9, 9), None); T.city.chimneys.append((*P(side * 4.42, 0.2)[:2], z + 7.2))
    if i % 2 == 0:
        put('wil_leanto', -side * 4.1, 0.2, z, -90 * side, None)
    things = T.things.put; pick = ('prop_barrel', 'prop_crate', 'prop_sacks', 'wil_chest', 'prop_barrel')
    for u in (-3.6, 3.6):
        things(pick[int(R.integers(5))], *P(u, -4.0, z), deg + R.uniform(-20, 20), 0.9)
    return deep


class Wild(Town):
    pre = 'wil_'; veil = (0.0, 1.50, 1.05); halo = (0.60, 0.40, 0.18); lamp_at = (0.74, 2.9)
    ground = ('grass', ((1.0, 1.0, 0.74, 0.25), (1.10, 0.98, 0.82, 0.3), (1.12, 1.06, 0.98, 0.35)), (0.50, 0.48, 0.43)); blades = ((0.27, 0.36, 0.13), (0.37, 0.46, 0.17), (0.50, 0.55, 0.23), (0.66, 0.62, 0.32)); flowers = 0.10
    leaf = ((1.0, 1.05, 0.8), (1.35, 1.05, 0.55), (0.95, 1.1, 0.8), (1.5, 0.95, 0.5), (1.0, 1.0, 0.8)); flag_cols = ((0.66, 0.30, 0.22), (0.80, 0.70, 0.48), (0.28, 0.42, 0.46), (0.72, 0.52, 0.22))

    def build(self):
        from .cities_art import _walls, breathe
        self.things.wide = 64.0 if self.low else 48.0; c = self.city; N = c.notes; c.theme = dict(c.theme, fog=(0.0026, (0.66, 0.76, 0.86))); self.rng = np.random.default_rng(77); k = 0; self.H = c.wild_h; self.far = lambda x, y: c.wild_h(x, y) - min(1.0, max(0.0, abs(x) - 150, y - c.y0 - 300) / 12) * ((e := max(0.0, abs(x) - 120) * 0.6) + (f := max(0.0, y - c.y0 - 270) * 0.6) - math.hypot(e, f)); self.site.shafts = []; self.paved = []; c.node.setShaderInput('airK', 0.15)          # a wide clear valley: its woods keep their colours
        for i, (x, y, z, dg) in enumerate(N.cabins):
            deep = cabin(self, i, x, y, z, dg); tops = ([] if self.low else [15.0]) + [30.0 if self.low else 46.0, 1500.0]; ln = ladder(c.node, x, y, tops); m = len(tops) - 2; k += _walls([[deep]], 'cards', genre=c.genre)(ln.getChild(m + 1)); self.close.add(x, y, ln, m, _walls([[deep]], 'front', self.low, c.genre))
            ln.setName('blocks')
            if not self.low:
                self.close.add(x, y, ln, 0, _walls([[deep]], 'all'))
            breathe()
        S = One()
        for name, x, y, z, dg, kw in N.boards:
            S.put(name, x, y, z, dg, lv=1, **kw)
        k += S.melt(c.node)
        self.village(); self.sights(); self.forest(); self.gateway(); k += self.things.melt(c.node, self.close); self.land(); self.last(); print('city', c.genre, 'new look, houses', len(N.cabins), 'meshes', k)

    def at(self, name, x, y, deg=0.0, s=1.0, dz=0.0, **kw): self.things.put(name, x, y, self.H(x, y) + dz, deg, s, **kw)

    def grove(self, name, x, y, z, deg, s, **kw):
        """something of the forest: always there in its light shape, and in more detail near you"""
        self.things.ring.setdefault((math.floor(x / self.things.wide), math.floor(y / self.things.wide)), []).append((name, (x, y, z, deg, s), kw))

    def village(self):
        c = self.city; T = self.things; vx, vy = 0.0, c.y0 + 40; at = self.at; T.put('wil_well', vx, vy, 0.0, 20, 1.0, big=True)
        note = [(r[0] + 3.9, r[1] + 0.2) for r in c.rects if abs(r[2] - r[0] - 7.8) < 0.01]; self.note = note
        for x, y in note:
            T.put('wil_notice', x, y, self.H(x, y), 0, big=True); self.lamps.append((x, y - 1.2, self.H(x, y) + 4.4, 1.0))
        busy = [(x, y, 5.0) for x, y in note] + [(b[2], b[3], 3.4) for b in c.boards]; n = 37
        for i in range(n):                          # boards to keep your boots dry, past every door
            a = i / n * math.tau; x, y = vx + math.cos(a) * 17.4, vy + math.sin(a) * 17.4
            if not (abs(x) < 6 and y < vy) and all(math.hypot(x - p, y - q) > r for p, q, r in busy):
                T.put('wil_walk', x, y, 0.07, math.degrees(a), 1.0)
        for i in range(12):
            a = (i + 0.5) / 12 * math.tau; x, y = vx + math.cos(a) * 14.6, vy + math.sin(a) * 14.6
            if all(math.hypot(x - p, y - q) > r for p, q, r in busy) and not (abs(x) < 3 and y < vy):
                T.put('wil_lamp' if i % 2 else 'wil_bench', x, y, 0.0, math.degrees(a) - 90, 1.0, big=bool(i % 2))
                if i % 2:
                    self.lamps.append((x - math.cos(a) * 0.74, y - math.sin(a) * 0.74, 2.9, 1.6))
        at('wil_wagon', vx - 8.5, vy + 7.5, 35, big=True); at('wil_rack', vx + 9.5, vy + 6.0, 60); at('wil_rack', vx - 11.0, vy - 1.5, -80); at('prop_logs', vx + 6.5, vy + 9.0, 20, 1.2); at('wil_post', vx + 3.4, vy + 12.0, 10); at('wil_post', vx - 3.2, vy - 13.6, 150); at('prop_crate', vx - 6.4, vy + 9.6, 15); at('prop_barrel', vx - 5.6, vy + 8.8, 0)
        ring = [(vx + math.cos(a) * 12.5, vy + math.sin(a) * 12.5) for a in (0.75, 2.4, 3.9, 5.6)]          # four poles and small flags over the square
        for i, (x, y) in enumerate(ring):
            T.put('wil_lamp', x, y, 0.0, 90 * i, 1.0, big=True, sz=1.45); q = ring[(i + 1) % 4]; self.wire((x, y, 4.7), (q[0], q[1], 4.7), 0.9, 22, flags=i % 2 == 0)
        for key, _, x, y in c.boards:
            at('wil_board', x, y, big=True); self.lamps.append((x, y - 0.5, self.H(x, y) + 3.0, 0.9))
        for i in range(48):                         # a rail fence along the foot of the land
            for s in (-1, 1):
                x = s * (6.2 + 3.1 * i)
                if abs(x) < 126:
                    at('wil_fence', x, c.y0 - 0.9, 180)
        for x, y, a in c.notes.benches:
            at('wil_bench', x, y, math.degrees(a)); self.at('wil_scope', x + 1.7, y - 0.3, 30)

    def sights(self):
        c = self.city; T = self.things; y0 = c.y0; at = self.at; rng = self.rng
        # the lake: a pier, canoes, reeds and stones round the shore
        lx, ly = -60.0, y0 + 150; T.put('wil_pier', lx + 40.8, ly - 30.6, -0.7, -125.5, 1.0, big=True, sy=1.13); self.lamps.append((lx + 40.8 - 0.814 * 19.6 + 0.74, ly - 30.6 + 0.581 * 19.6 + 1.0, 0.5, 1.4)); T.put('wil_canoe', lx + 33.4, ly - 21.2, -1.42, 40); at('wil_canoe', lx + 44.5, ly - 24.0, 100, 1.0, 0.02); at('wil_rack', lx + 47, ly - 27, 40)
        for i in range(150):
            a = rng.uniform(0, math.tau); r = rng.uniform(0.86, 1.03); x, y = lx + math.cos(a) * 34 * 1.4 * r, ly + math.sin(a) * 34 * r; h = self.H(x, y)
            if -1.75 < h < -0.55 and math.hypot(x - lx - 36, y - ly + 27) > 5:
                self.grove(('hearth_reeds', 'hearth_reeds', 'hearth_reeds', 'hearth_rock_d')[i % 4], x, y, h - 0.05, 40 * i, rng.uniform(1.0, 1.7) if i % 4 < 3 else rng.uniform(0.4, 0.9))
        # the stone circle: ten stones, a lintel over every second gap
        cx, cy = 80.0, y0 + 230; L = []; ring = [(cx + math.cos(a) * 11, cy + math.sin(a) * 11, a) for a in (i / 10 * math.tau for i in range(10))]; z0 = self.H(cx, cy)
        for i, (x, y, a) in enumerate(ring):
            L.append(('wil_stone_' + 'abc'[i % 3], x - cx, y - cy, self.H(x, y), math.degrees(a) + 90 + 180 * (i % 2), 1.0, dict(tint=(1.5, 1.42, 1.3))))
            if i % 2 == 0:
                u, v, _ = ring[(i + 1) % 10]; za, zb = self.H(x, y) + 5.0, self.H(u, v) + 5.0; d = math.degrees(math.atan2(v - y, u - x)); L.append(('wil_lintel', (x + u) / 2 - cx, (y + v) / 2 - cy, (za + zb) / 2 - 0.12, d, 1.0, dict(tint=(1.5, 1.42, 1.3), roll=-math.degrees(math.atan2(zb - za, 6.8)))))
        landmark(self, L, cx, cy, 60.0)
        # the great tree, with small lights in its crown
        tx, ty = -95.0, y0 + 250; z = self.H(tx, ty); landmark(self, [('great_tree', 0, 0, z - 0.6, 0, 1.4, {}), ('great_tree_bits', 0, 0, z - 0.6, 0, 1.4, {})], tx, ty, 70.0); bv, bf = geo.octa(0.10, 0.16, 0)
        for i in range(40):
            a = rng.uniform(0, math.tau); r = rng.uniform(3, 14); p = (tx + math.cos(a) * r, ty + math.sin(a) * r, z + rng.uniform(9, 17)); self.bulbs.add(bv, bf, (1.0, 0.86, 0.46), o=p, fix=False)
            if i % 4 == 0:
                self.lamps.append((*p, 0.8))
        for i in range(14):
            a = i * 2.4; r = 5 + (i % 4) * 1.6; at(('hearth_fern', 'hearth_bush_b', 'hearth_fern')[i % 3], tx + math.cos(a) * r, ty + math.sin(a) * r, 50 * i, 1.1)
        # the wind pump on its hill
        hx, hy = 64.0, y0 + 124; z = self.H(70.0, y0 + 120) - 0.6; landmark(self, [('wil_pump', 0, 0, z, 20, 1.0, {})], hx, hy, 60.0); q = c.node.attachNewNode('windmill'); q.setPos(hx, hy, z + 11.6); q.setH(20); a = q.attachNewNode('axle'); a.setY(-1.0); n = assets3d.place(a, 'wil_pumpwheel', (0, 0, 0), None, 1.0); c.spin.append((n, 0, 0, 25))
        at('wil_lookout', 83.0, y0 + 131, 200, big=True); self.lamps.append((83.0, y0 + 131, self.H(83, y0 + 131) + 5.5, 1.4)); at('prop_sacks', 60.5, y0 + 119, 20); at('prop_crate', 61.8, y0 + 118, 60)
        for i, s in enumerate(c.shrines):
            T.put('wil_shrine', s['x'], s['y'], s['z'], s['face'], big=True); a = math.radians(s['face']); P = lambda u, v: (s['x'] + u * math.cos(a) - v * math.sin(a), s['y'] + u * math.sin(a) + v * math.cos(a)); fx, fy = unit(s['face']); self.lamps += [(*P(q * 1.86, -0.45), s['z'] + 4.2, 0.9) for q in (-1, 1)]; self.beam(s['x'] - fx * 1.3, s['y'] - fy * 1.3, s['z'])
            for nm, u, v, t in ((('wil_canoe', 4.6, 1.8, 20), ('wil_rack', -4.8, 1.0, 40)), (('old_log', 4.2, -1.6, 60), ('wil_chest', -4.0, 1.8, 30)), (('wil_bench', 4.4, -1.0, 60), ('old_log', -4.4, -1.4, 110)), (('wil_scope', 4.0, -1.2, 40), ('wil_chest', -4.2, 1.2, 12)))[i % 4]:
                at(nm, *P(u, v), s['face'] + t, 1.0 if nm != 'old_log' else 1.4)
        for i, (x, y, z) in enumerate(c.notes.fires):
            at('hearth_campfire', x, y, 70 * i); self.lamps.append((x, y, z + 0.7, 3.4)); a = 1.1 + i; at('old_tent', x + math.cos(a) * 6.5, y + math.sin(a) * 6.5, math.degrees(a) - 90, 1.0); at('wil_chest', x + math.cos(a + 0.6) * 5, y + math.sin(a + 0.6) * 5, 40)
        for t, trail in enumerate(c.trails):        # lanterns and sign posts show the way
            for j in range(3, len(trail) - 3, 8):
                (x, y), (u, v) = trail[j], trail[j + 1]; d = math.hypot(u - x, v - y); s = 1 if (j // 8 + t) % 2 else -1; px, py = x - (v - y) / d * 2.5 * s, y + (u - x) / d * 2.5 * s; dg = math.degrees(math.atan2(v - y, u - x)) + (0 if s > 0 else 180)
                if self.H(px, py) < -0.8:                # the lake lies here
                    continue
                if j % 16 == 3:
                    at('wil_lamp', px, py, dg, big=True); fx, fy = unit(dg); self.lamps.append((px + fx * 0.74, py + fy * 0.74, self.H(px, py) + 2.9, 1.6))
                else:
                    at('wil_post', px, py, dg + 180 * (j % 3))

    def forest(self):
        N = self.city.notes; rng = self.rng
        for x, y, z, h, i in N.woods:
            if i % 6:
                nm, tall = PINES[0 if h > 8.5 else 1 if h > 6.6 or i % 3 == 0 else 2]; self.grove(nm, x, y, z - 0.15, 47 * i, h / tall)
            else:
                self.grove('hearth_tree' + ('', '_b', '_c', '_d')[i // 6 % 4], x, y, z - 0.15, 47 * i, h / 7.0, leaf=self.leaf[i // 6 % 5])
            if i % 3 == 0:
                self.at(('hearth_fern', 'hearth_bush_b', 'hearth_fern', 'hearth_bush')[i % 4], x + 1.2 * math.cos(i), y + 1.2 * math.sin(i), 33 * i, 0.8)
        for x, y, z, r, i in N.rocks:
            self.grove(ROCKS[i % 4], x, y, z - 0.12 * r, 61 * i, r / 1.25)
        for i in range(110 if self.low else 380):     # and on up the slopes, where nobody walks
            s = -1 if i % 2 else 1; x, y = (s * rng.uniform(150, 176), self.city.y0 + rng.uniform(0, 300)) if i % 3 else (rng.uniform(-150, 150), self.city.y0 + rng.uniform(299, 318)); nm, tall = PINES[i % 2]; self.grove(nm, x, y, self.far(x, y) - 0.3, 47 * i, rng.uniform(1.0, 1.5))

    def land(self):
        from .halls_out import land, tufts
        c = self.city; y0 = c.y0; H = np.vectorize(self.far); step = 5.0 if self.low else 3.0; low = self.low

        def sheet(xs, ys, z, col, keep=None):
            X, Y = np.meshgrid(xs, ys, indexing='ij'); n = len(ys); i, j = np.meshgrid(np.arange(len(xs) - 1), np.arange(n - 1), indexing='ij'); a = i * n + j
            if keep is not None:
                a = a[keep(X[:-1, :-1] + (xs[1] - xs[0]) / 2, Y[:-1, :-1] + (ys[1] - ys[0]) / 2)]
            a = a.ravel(); Z = z(X, Y); return np.stack([X, Y, Z], -1).reshape(-1, 3), np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)]), col(X, Y, Z).reshape(-1, 3)
        up = np.array([0.36, 0.44, 0.18]); dry = np.array([0.52, 0.48, 0.24]); bed = np.array([0.42, 0.38, 0.26])

        def tone(X, Y, Z):
            t = np.clip(0.3 + 0.26 * np.sin(X * 0.09 + 1) * np.sin(Y * 0.075) + Z * 0.035, 0, 1)[..., None]; b = np.clip((-0.6 - Z) * 2.2, 0, 1)[..., None]; return (up * (1 - t) + dry * t) * (1 - b) + bed * b
        x0, x1, a0, a1 = -171.0, 171.0, y0 - 9.0, y0 + 321.0; V, F, C = sheet(np.linspace(x0, x1, int(342 / step) + 1), np.linspace(a0, a1, int(330 / step) + 1), H, tone); land(self.site, V, F, C, self.ground[0], self.ground[1], (), 1.0, self.ground[2])
        # the mountains all round: the slopes go on up into bare rock and snow
        ridge = lambda X, Y: 1 - np.abs(np.sin(X * 0.021 + 0.8 * np.sin(Y * 0.017)) * np.sin(Y * 0.024 + 0.9 * np.sin(X * 0.013))) ** 0.55; fine_ = lambda X, Y: 1 - np.abs(np.sin(X * 0.067 + Y * 0.031 + np.sin(Y * 0.05)) * np.cos(Y * 0.059 - X * 0.027))

        def peaks(X, Y):
            u, v = np.clip(X, x0, x1), np.clip(Y, a0, a1); d = np.hypot(X - u, Y - v); t = np.clip(d / 130, 0, 1); t = t * t * (3 - 2 * t); gate = 1 - np.exp(-((X / 34) ** 2)) * (Y < y0) * 0.9; return H(u, v) - 0.02 * (d > 0) + t * gate * (12 + 78 * ridge(X, Y) + 15 * fine_(X, Y) * (d < 260)) - np.clip((d - 190) / 120, 0, 1) * 40

        def cold(X, Y, Z):
            s = np.clip((Z - 46 - 9 * np.sin(X * 0.09) * np.sin(Y * 0.08)) / 9, 0, 1)[..., None]; g = np.clip((40 - Z + 7 * np.sin(X * 0.05 + Y * 0.07)) / 16, 0, 1)[..., None]; c_ = np.array([0.40, 0.39, 0.38]) * (1 - g) + np.array([0.25, 0.36, 0.15]) * g; return c_ * (1 - s) + np.array([1.15, 1.20, 1.30]) * s
        g = 19.0 if low else 11.4; xs, ys = np.arange(x0 - 26 * 11.4, x1 + 26 * 11.4 + 1, g), a0 + np.arange(-26 * 11.0, 330 + 26 * 11.0 + 1, 22.0 if low else 11.0); V, F, C = sheet(xs, ys, peaks, cold, lambda X, Y: (X < x0) | (X > x1) | (Y < a0) | (Y > a1)); land(self.site, V, F, C, 'rock', ((1.0, 0.98, 0.96, 0.4), (1.0, 0.98, 0.96, 0.4), (1.0, 0.99, 1.0, 0.4)), (), 1.0, (0.46, 0.45, 0.45))
        # the trodden earth: the square by the well and the four trails
        rng = np.random.default_rng(9); V, F, C = [], [], []; o = 0; n = 44; a = np.arange(n) / n * math.tau
        for r, e in ((0.0, 0), (7.0, 0), (13.4, 1)):
            q = r * (1 + (0.05 * np.sin(a * 5) + 0.03 * np.sin(a * 11 + 1)) * e); x, y = np.cos(a) * q, y0 + 40 + np.sin(a) * q; V.append(np.stack([x, y, H(x, y) + 0.045 - 0.03 * e], 1))
        i = np.arange(n); j = (i + 1) % n; F += [np.stack(t, 1) for m in (0, n) for t in ((m + i, m + n + i, m + n + j), (m + i, m + n + j, m + j))]; o = 3 * n; ways = [[(0.0, y0 - 7), (0.3, y0 + 4), (-0.3, y0 + 14), (0.0, y0 + 28)]] + [[(0.0, y0 + 40 + 9)] + t[:] if False else t for t in c.trails]
        for trail in ways:
            P = np.array(trail, float); m = max(2, int(np.hypot(*np.diff(P, axis=0).T).sum() / 1.5)); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t = np.linspace(0, s[-1], m); P = np.stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], 1); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nr = np.stack([-d[:, 1], d[:, 0]], 1); w = 1.35 + 0.25 * np.sin(t * 0.9) + rng.uniform(-0.18, 0.18, m)
            for u, dz in ((-1.0, -0.02), (-0.6, 0.05), (0.0, 0.06), (0.6, 0.05), (1.0, -0.02)):
                q = P + nr * (w * u)[:, None]; V.append(np.column_stack([q, H(q[:, 0], q[:, 1]) + dz]))
            i = np.arange(m - 1); F += [np.stack(k, 1) for r in range(4) for k in ((o + r * m + i, o + r * m + i + 1, o + (r + 1) * m + i + 1), (o + r * m + i, o + (r + 1) * m + i + 1, o + (r + 1) * m + i))]; o += 5 * m
        V, F = np.concatenate(V), np.concatenate(F); e = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2] < 0; F[e] = F[e][:, ::-1]; land(self.site, V, F, np.tile((0.50, 0.42, 0.30), (len(V), 1)), 'soil', ((1.12, 1.0, 0.84, 0.25),) * 3, (), 1.0, self.ground[2])
        # the water of the lake
        if look.ACTIVE:
            n = 72; a = np.arange(n) / n * math.tau; L = [(-60.0, y0 + 150, -1.15)] + [(-60 + math.cos(q) * 48 * r, y0 + 150 + math.sin(q) * 34.5 * r, -1.15) for r in (0.33, 0.66, 1.0) for q in a]; F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for r in range(2) for i in range(n) for p, q in [(1 + r * n + i, 1 + r * n + (i + 1) % n)] for t in ((p, p + n, q + n), (p, q + n, q))]; self.wet(L, F, (0.10, 0.25, 0.30))
        # grass: where the old look had its tufts, along the trails, and everywhere a little
        N = c.notes; R = self.rng; n = 2600 if low else 20000; G = R.uniform((-146, y0 + 1), (146, y0 + 296), (n, 2)); near = [p for t in c.trails for p in t]; G = np.concatenate([G, np.repeat(np.array(N.grass), 1 if low else 4, 0) + R.normal(0, 0.9, (len(N.grass) * (1 if low else 4), 2)), np.repeat(np.array(near), 2 if low else 6, 0) + R.normal(0, 2.6, (len(near) * (2 if low else 6), 2))])
        z = H(G[:, 0], G[:, 1]); sx = (H(G[:, 0] + 0.2, G[:, 1]) - z) / 0.2; sy = (H(G[:, 0], G[:, 1] + 0.2) - z) / 0.2; T = np.array(near); ok = (z > -0.9) & (np.hypot(G[:, 0], G[:, 1] - y0 - 40) > 19.5) & (np.hypot(sx, sy) < 0.8) & ~((np.abs(G[:, 0]) < 2.2) & (G[:, 1] < y0 + 30))
        for k in range(0, len(T)):
            ok &= np.hypot(G[:, 0] - T[k, 0], G[:, 1] - T[k, 1]) > 1.9
        for x, y, *_ in N.cabins:
            ok &= np.hypot(G[:, 0] - x, G[:, 1] - y) > 5.6
        P = np.column_stack([G, z, sx, sy])[ok]; tufts(self.site, P, self.blades, flowers=0.05, tall=1.15, cell=30.0, far=30.0)
        B = np.repeat(np.array(N.blooms), 3 if low else 9, 0); B = B + R.normal(0, 0.7, B.shape); z = H(B[:, 0], B[:, 1]); tufts(self.site, np.column_stack([B, z, 0 * z, 0 * z]), self.blades, flowers=0.9, tall=1.1, cell=30.0, far=30.0, seed=11)

    def last(self):
        from .cities_art import _spot
        from .halls_art import _shafts
        c = self.city; c.node.attachNewNode(self.wires.node('wires')).setTwoSided(False); look.unlit(c.node.attachNewNode(self.bulbs.node('bulbs'))); _shafts(self.site)
        if look.ACTIVE:
            look.halos([((x, y, z), r, (*self.halo, 1)) for x, y, z, r in self.lamps], _spot()).reparentTo(c.node)

    def pole(self, x, y, h): self.things.put('wil_lamp', x, y, 0, 0, 1.0, big=True)


TOWNS['open'] = Wild
