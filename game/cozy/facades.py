"""The outside of the big buildings that are not signature landmarks yet (those are in signature.py): small, detailed and in its genre's style.
Each function builds in a local frame (x right, y away from the visitor, z up; the front faces -y)
and returns the distance from the origin to its front door. A plinth goes down into the ground so
the building sits well on a curved little planet."""
import math
import numpy as np
from .geo import rot_x, rot_y, rot_z
from .kit import Kit
from .data import c as hexc


def plinth(k, sx, sy, col, depth=2.2, top=0.15, edge=None):
    k.box(0, 0, -depth, sx, sy, depth + top, col, jit=0.05)
    if edge:
        k.box(0, 0, top - 0.06, sx + 0.25, sy + 0.25, 0.12, edge)


def steps(k, y, w, n, h, col, depth=0.45):
    for i in range(n):
        k.box(0, y - (n - i) * depth + depth / 2, -1.2, w + (n - i) * 0.2, depth, 1.2 + h * (i + 1) / n, col)


def door(k, y, w, h, frame, glowcol, arch=True):
    """a glowing doorway on a front wall at y (front side is -y)"""
    k.box(0, y - 0.05, 0.15, w, 0.12, h, glowcol, glow=True)
    k.box(-w / 2 - 0.15, y - 0.12, 0.15, 0.3, 0.3, h + 0.1, frame)
    k.box(w / 2 + 0.15, y - 0.12, 0.15, 0.3, 0.3, h + 0.1, frame)
    k.box(0, y - 0.12, h + 0.15, w + 0.6, 0.3, 0.3, frame)
    if arch:
        for i in range(7):
            a = math.pi * i / 6
            k.box(math.cos(a) * (w / 2 + 0.1), y - 0.12, h + 0.3 + math.sin(a) * w * 0.35, 0.34, 0.3, 0.3, frame, R=rot_y(-a + math.pi / 2))
        k.mesh(*_half_disc(w / 2, w * 0.35, 10), glowcol, 0, y - 0.05, h + 0.25, glow=True, fix=False)


def _half_disc(rx, rz, n):
    v = [(0, 0, 0)] + [(math.cos(math.pi * i / n) * rx, 0, math.sin(math.pi * i / n) * rz) for i in range(n + 1)]
    f = [(0, i + 1, i + 2) for i in range(n)] + [(0, i + 2, i + 1) for i in range(n)]
    return v, f


# ================================================================ COZY: the teapot tea house
def cozy(k):
    cream, cream2, roofc = hexc('#f4e6cc'), hexc('#ecd8b8'), hexc('#d8664a')
    teal, gold, wood = hexc('#4aa898'), hexc('#e8b04a'), hexc('#7a4a2a')
    glow, flower = hexc('#ffd88a'), [hexc('#ff8aa8'), hexc('#ffd24a'), hexc('#c88aff'), hexc('#ff7a5a')]
    plinth(k, 15, 14, hexc('#c8a87a'), edge=hexc('#a8885a'))
    # the round house is a big teapot body
    k.lathe(0, 0.4, 0.15, [(5.0, 0.0), (5.6, 1.2), (5.9, 3.0), (5.6, 4.8), (4.6, 6.2), (3.0, 7.0), (0.0, 7.1)], cream, n=28)
    for z, col in ((1.0, teal), (4.0, roofc)):
        k.ring(0, 0.4, z, 5.7 if z < 3 else 5.75, 0.18, col, n=40)
    # the lid is the roof: a tiled cap with a knob, and a little lantern room on top
    k.lathe(0, 0.4, 6.9, [(3.6, 0.0), (3.4, 0.6), (2.4, 1.3), (1.0, 1.7), (0.0, 1.75)], roofc, n=24)
    k.ring(0, 0.4, 6.95, 3.6, 0.14, gold, n=32)
    k.cyl(0, 0.4, 8.5, 0.6, 0.9, cream2, n=12)
    k.ball(0, 0.4, 9.7, 0.6, gold, seed=2)
    # the spout reaches out to the side and puffs steam; the handle is on the other side
    for i in range(8):
        t = i / 7
        k.cyl(5.6 + t * 2.8, 0.4, 2.2 + t * 3.6, 0.9 - t * 0.45, 0.9, cream, n=12, R=rot_y(math.radians(55 - t * 25)))
    k.ring(8.5, 0.4, 6.2, 0.45, 0.1, gold, R=rot_y(math.radians(30)))
    for j in range(4):
        k.ball(8.9 + j * 0.4, 0.4, 7.2 + j * 0.8, 0.45 + j * 0.15, hexc('#ffffff'), seed=j + 3)
    k.ring(-6.2, 0.4, 3.6, 2.0, 0.35, teal, n=24, m=8, R=rot_x(math.pi / 2))
    # painted flowers on the body
    for a in (-0.9, -0.3, 0.3, 0.9):
        x, y = math.sin(a) * 5.75, -math.cos(a) * 5.75 + 0.4
        for j in range(6):
            b = j / 6 * math.tau
            k.ball(x + math.cos(b) * 0.38 * math.cos(a), y + math.cos(b) * 0.38 * math.sin(a), 5.2 + math.sin(b) * 0.38, 0.22,
                   flower[(j + int(a * 10)) % 4], squash=0.6, seed=j)
        k.ball(x, y, 5.2, 0.16, gold)
    # round windows with warm light, flower boxes under them
    for a in (-1.1, 1.1):
        x, y = math.sin(a) * 5.9, -math.cos(a) * 5.9 + 0.4
        k.cyl(x, y, 2.8, 0.75, 0.2, teal, n=16, R=rot_z(a) @ rot_x(math.pi / 2))
        k.cyl(x - math.sin(a) * 0.1, y + math.cos(a) * 0.1 - 0.05, 2.8, 0.58, 0.3, glow, n=16, R=rot_z(a) @ rot_x(math.pi / 2), glow=True)
        k.box(x - math.sin(a) * 0.3, y - 0.3, 1.7, 1.6, 0.4, 0.35, wood, R=rot_z(a))
        for j in range(5):
            k.ball(x - math.sin(a) * 0.35 + (j - 2) * 0.3 * math.cos(a), y - 0.35 + (j - 2) * 0.3 * math.sin(a), 2.1, 0.18, flower[j % 4])
    # an awning over the door and a little wooden porch
    k.box(0, -5.6, 0.15, 4.2, 1.8, 0.3, wood)
    for i in range(7):
        x = -2.1 + i * 0.7
        k.mesh([(x, -5.5, 4.0), (x + 0.7, -5.5, 4.0), (x + 0.7, -6.9, 3.3), (x, -6.9, 3.3)], [(0, 1, 2, 3), (3, 2, 1, 0)],
               roofc if i % 2 else cream, fix=False)
        k.ball(x + 0.35, -6.95, 3.2, 0.14, roofc if i % 2 else cream, squash=0.6)
    door(k, -5.55, 1.6, 2.8, wood, hexc('#ffb86a'))
    steps(k, -6.5, 2.2, 2, 0.3, hexc('#c8a87a'))
    # a teacup planter, a bench and a chalk sign
    k.lathe(-4.6, -6.2, 0.15, [(0.4, 0.0), (0.9, 0.3), (1.1, 0.9), (1.1, 1.0)], cream2, n=16)
    k.ring(-5.75, -6.2, 0.6, 0.32, 0.07, cream2, R=rot_x(math.pi / 2) @ rot_y(math.pi / 2))
    for j in range(6):
        b = j / 6 * math.tau
        k.ball(-4.6 + math.cos(b) * 0.5, -6.2 + math.sin(b) * 0.5, 1.2, 0.3, flower[j % 4])
    k.box(4.4, -6.4, 0.15, 1.8, 0.6, 0.5, wood)
    k.box(4.4, -6.2, 0.65, 1.8, 0.1, 0.6, wood)
    k.box(2.8, -7.2, 0.15, 0.9, 0.08, 1.3, hexc('#3a3a3a'), R=rot_x(-0.25))
    k.box(2.8, -7.27, 0.5, 0.7, 0.05, 0.7, hexc('#4a5a4a'), R=rot_x(-0.25))
    # string lights from the lid down to poles
    for (px, py) in ((-6.5, -6.5), (6.5, -6.5)):
        k.cyl(px, py, 0, 0.08, 4.2, wood, n=5)
        k.string_lights((0, -1.4, 7.6), (px, py, 4.1), 10, 0.6, [glow, hexc('#ff9ab8'), hexc('#9ae8ff')])
    return 5.6


# ================================================================ PUZZLE: the clockwork observatory
def puzzle(k):
    tile1, tile2, tile3 = hexc('#2a6a78'), hexc('#3fb7b0'), hexc('#f5e6a3')
    dark, brass, dome = hexc('#1c3a44'), hexc('#d8a84a'), hexc('#d8e4ea')
    glow = hexc('#9ffff0')
    plinth(k, 14, 14, dark, edge=hexc('#14303a'))
    # a round base made of checker tiles
    R = 5.5
    n = 20
    for row in range(6):
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            k.box(math.cos(a) * R, math.sin(a) * R, 0.15 + row * 1.0, 1.8, 0.5, 0.96, [tile1, tile2, tile3][(i + row) % 3] if (i + row) % 4 else tile1,
                  R=rot_z(a + math.pi / 2))
    k.cyl(0, 0, 0.15, R - 0.1, 6.0, dark, n=n)
    k.ring(0, 0, 6.15, R + 0.2, 0.25, brass, n=40)
    # the dome with an open slit and a big brass telescope
    k.lathe(0, 0, 6.3, [(R + 0.1, 0.0), (R - 0.3, 1.8), (R - 1.4, 3.6), (R - 3.0, 4.8), (0.0, 5.3)], dome, n=32)
    for j in range(9):
        t = j / 8
        z = 6.3 + math.sin(t * math.pi / 2) * 5.3
        r = (R + 0.12) * math.cos(t * math.pi / 2) + 0.05
        k.box(0, -r, z, 1.6, 0.25, 0.7, dark, R=rot_x(-t * math.pi / 2))
    tk = k.sub(0, -2.0, 9.6, rot_x(math.radians(-50)))
    tk.cyl(0, 0, 0, 0.75, 6.2, brass, n=14, r2=0.55)
    tk.ring(0, 0, 5.2, 0.6, 0.1, dark)
    tk.ring(0, 0, 1.5, 0.78, 0.1, dark)
    tk.cyl(0, 0, 6.2, 0.5, 0.1, glow, n=12, glow=True)
    # a clock face over the door
    ck = k.sub(0, -R - 0.15, 4.0)
    ck.cyl(0, 0, 0, 1.4, 0.2, tile3, n=24, R=rot_x(math.pi / 2))
    ck.ring(0, -0.2, 0, 1.4, 0.12, brass, R=rot_x(math.pi / 2))
    for h in range(12):
        a = h / 12 * math.tau
        ck.box(math.cos(a) * 1.1, -0.22, math.sin(a) * 1.1 - 0.08, 0.1, 0.05, 0.16, dark)
    ck.box(0.2, -0.26, -0.05, 0.6, 0.05, 0.1, dark, R=rot_y(-0.6))
    ck.box(-0.05, -0.28, 0.0, 0.08, 0.05, 0.9, dark, R=rot_y(0.3))
    # gears on the side walls
    for (x, y, z, r) in ((-R - 0.1, -1.0, 3.0, 1.4), (-R + 0.2, 1.5, 4.4, 0.9), (R + 0.1, -0.6, 3.4, 1.2)):
        s = -1 if x < 0 else 1
        gk = k.sub(x, y, z, rot_z(s * math.pi / 2) @ rot_x(math.pi / 2))
        gk.cyl(0, 0, 0, r, 0.25, brass, n=16)
        for t in range(12):
            a = t / 12 * math.tau
            gk.box(math.cos(a) * (r + 0.12), math.sin(a) * (r + 0.12), 0, 0.3, 0.3, 0.25, brass, R=rot_z(a))
        gk.cyl(0, 0, 0.25, r * 0.3, 0.1, dark, n=8)
    door(k, -R - 0.25, 1.8, 2.8, dark, glow)
    steps(k, -R - 1.0, 2.4, 3, 0.45, tile1)
    # floating puzzle cubes and star crystals around
    for (x, y, z, s, col) in ((-7.0, -3.0, 6.0, 1.2, tile2), (7.2, -2.0, 8.0, 1.0, tile3), (-6.0, 3.0, 10.5, 0.8, hexc('#e892c4')),
                              (6.5, 4.0, 4.0, 0.9, tile2), (0.0, 6.0, 13.5, 1.1, tile3)):
        k.box(x, y, z, s, s, s, col, R=rot_z(x) @ rot_x(y * 0.3))
    for (x, y) in ((-7.5, -6.5), (7.5, -6.5)):
        k.box(x, y, 0, 0.8, 0.8, 0.8, tile1)
        k.gem(x, y, 1.8, 0.35, 1.4, glow, glow=True)
    return R + 0.25


# ================================================================ PLATFORMER: the sky gym tower
def platformer(k):
    grass, dirt, dirt2 = hexc('#6ac85a'), hexc('#b87a4a'), hexc('#9a6238')
    gold, red, blue = hexc('#ffd24a'), hexc('#ff5a6a'), hexc('#5a8aff')
    cloud, white = hexc('#ffffff'), hexc('#f4f4f8')
    plinth(k, 14, 14, dirt2, edge=dirt)
    # a chunky tower of stacked grass blocks, each a bit turned
    blocks = [(0.15, 9.0, 3.0, 0.0), (3.15, 7.6, 2.8, 0.18), (5.95, 6.4, 2.6, -0.1), (8.55, 5.0, 2.2, 0.22)]
    for (z, w, h, a) in blocks:
        k.box(0, 0, z, w, w, h - 0.5, dirt, R=rot_z(a), jit=0.06)
        k.box(0, 0, z + h - 0.5, w + 0.3, w + 0.3, 0.55, grass, R=rot_z(a))
        for i in range(10):
            t = i / 10 * math.tau
            k.cone(math.cos(t) * (w / 2 + 0.05), math.sin(t) * (w / 2 + 0.05), z + h - 0.75, 0.3, 0.4, grass, n=4, R=rot_x(math.pi))
    # a red-and-white flag on top
    top = 10.75
    k.cyl(0, 0, top, 0.1, 4.5, white, n=6)
    k.ball(0, 0, top + 4.6, 0.25, gold)
    k.mesh([(0, 0, top + 4.3), (2.4, 0, top + 3.7), (0, 0, top + 3.0)], [(0, 1, 2), (2, 1, 0)], red, fix=False)
    # the front door is a big rounded doorway in the first block
    door(k, -4.55, 2.2, 2.6, white, hexc('#9ad8ff'))
    # floating platforms, coins and a question block around it
    for i, (x, y, z) in enumerate(((-6.5, -3.0, 3.0), (-6.0, 2.5, 6.5), (6.2, 3.0, 5.0), (6.8, -2.5, 8.5), (-3.5, 5.5, 10.0))):
        k.box(x, y, z, 2.2, 2.2, 0.6, dirt)
        k.box(x, y, z + 0.6, 2.4, 2.4, 0.3, grass)
        k.cyl(x, y, z + 1.6, 0.4, 0.12, gold, n=12, R=rot_x(math.pi / 2), glow=True)
    qk = k.sub(4.8, -4.2, 4.2)
    qk.box(0, 0, 0, 1.4, 1.4, 1.4, gold)
    qk.box(0, -0.72, 0.55, 0.25, 0.05, 0.25, white); qk.box(0, -0.72, 0.95, 0.5, 0.05, 0.2, white)
    qk.box(0.2, -0.72, 0.8, 0.2, 0.05, 0.3, white)
    # a spring pad by the door and clouds drifting around the tower
    k.cyl(-3.4, -6.2, 0, 0.7, 0.2, hexc('#5a5a6a'), n=12)
    for j in range(4):
        k.ring(-3.4, -6.2, 0.3 + j * 0.18, 0.5, 0.06, hexc('#c8c8d0'), n=14)
        k.cyl(-3.4, -6.2, 0.95, 0.75, 0.2, red, n=12)
    for (x, y, z, s) in ((-7.0, -1.0, 9.0, 1.4), (7.5, 1.0, 11.5, 1.2), (0.0, 6.5, 6.5, 1.6), (-4.0, -6.5, 12.0, 1.0)):
        for j in range(4):
            k.ball(x + (j - 1.5) * 0.9 * s, y, z + (0.3 if j in (1, 2) else 0), (0.8 if j in (1, 2) else 0.6) * s, cloud, seed=j)
    # little arrow signs and flowers
    for x in (-2.0, 2.0):
        k.cyl(x, -6.8, 0, 0.08, 1.4, dirt2, n=5)
        k.box(x, -6.85, 1.1, 1.0, 0.1, 0.4, blue)
    for i in range(10):
        a = i / 10 * math.tau
        k.ball(math.cos(a) * 6.3, math.sin(a) * 6.3 - 0.5, 0.25, 0.22, [red, gold, blue, white][i % 4])
    return 4.55


FACADES = {'cozy': cozy, 'puzzle': puzzle, 'platformer': platformer}
