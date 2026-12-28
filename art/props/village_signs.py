"""Physical signs with letters cut from thin wood: name boards on crooked posts (cabin, campfire, teleport), boards on two sticks for the roof of the library and the
wish stall, and the finger post by the pad: a pole and one arrow for each place, turned by the game to where that place really is."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from studio import *
reset(); R = random.Random(4); made = []
post = wood('post', '#6b5944', '#352a22', '#95836a', bump=.008, mossy=True).m; board = wood('board', '#6f5639', '#38291d', '#94794f', bump=.006).m; dark = wood('dark', '#5a4634', '#2b211a', '#80694e').m
let_ = flat('let', '#eadcb4', .7); let_.col = let_.scale(let_.mix(let_.ramp(let_.noise(7, detail=5), .6, .7), lin('#fff2cc'), lin('#cdb482')), let_.math('MULTIPLY_ADD', let_.noise(30), .4, .82)); let = let_.m; fe = iron('iron').m; rope = wood('rope', '#a88c5e', '#6e5636', '#cbb184', bump=.004).m; st = stone('stone', '#7c8088', '#464a55', '#b0b1ae', settled=True).m
def plate(text, w, h, seed, M, size=.3, mat=board, lm=let):
    """two boards side by side on battens, uneven ends, with letters"""
    P = []; hs = (.27, .73) if seed % 2 else (.73, .27); z = -h / 2; mid = h * (.135 if seed % 2 else -.135)          # the word sits on the broad board, clear of the joint
    for i, k in enumerate(hs): hh = h * k; P.append(slab((hh - .008, .045, w * R.uniform(.96, 1.03)), mat, M @ at(R.uniform(-.02, .02), 0, z + hh / 2, ry=90, rz=0), seed=seed * 5 + i, cuts=(1, 0, 6), edge=.012, rough=.007, bend=.012, chips=.05)); z += hh
    for x in (-w * .36, w * .36):
        P.append(slab((.07, .03, h * .9), dark, M @ at(x, .036, 0), seed=seed + 9, cuts=(0, 0, 1), edge=.006))
        for zz in (-h * .27, h * .27): P.append(lathe([(.014, 0), (.01, .008)], fe, M @ at(x, -.023, zz, rx=90), sides=6))
    P.append(words(text, size, lm, M @ at(0, -.042, mid - .005), seed=seed)); return P
def standing(text, w, seed):
    P = [tube([(0, .06, -.45), (.03, .06, .6), (-.02, .06, 1.5), (.02, .06, 2.05)], [.095, .08, .072, .06], post, seed=seed, sides=9, rough=.016)]
    for k in range(5): a = k * 1.26 + seed; P.append(setmoss(slab((.24, .2, .18), st, at(math.cos(a) * .17, .06 + math.sin(a) * .17, .02, rx=R.uniform(-15, 15), rz=a * 57), seed=seed * 3 + k, cuts=(1, 1, 1), edge=.04, rough=.015, chips=.05), .8))
    P += plate(text, w, .5, seed, at(0, -.04, 1.58, ry=R.uniform(-3, 3))); 
    for zz in (1.45, 1.7): P.append(tube([(math.cos(a) * .088, .055 + math.sin(a) * .1, zz + .012 * math.sin(a * 2)) for a in [j / 10 * math.tau for j in range(11)]], .012, rope, sides=5))
    return P
def mounted(text, w, seed):
    P = plate(text, w, .44, seed, at(0, 0, .3), size=.29)
    for x in (-w * .32, w * .32): P.append(tube([(x, .07, -.42), (x + .01, .065, .1), (x, .06, .5)], [.034, .03, .024], post, seed=seed, sides=7, rough=.006)); P.append(tube([(x + math.cos(a) * .042, .062 + math.sin(a) * .042, .16 + .01 * a / 6) for a in [j / 10 * math.tau for j in range(11)]], .011, rope, sides=5))
    return P
def arrow(text, L, seed, lm=let):
    """a pointed board that starts at the pole and points along +X; the letters read from both sides"""
    h = .27; prof = [(-.26, -h / 2 + .02), (L - .02, -h / 2), (L + .2, 0), (L - .02, h / 2), (-.24, h / 2 - .01), (-.17, .02)]; bm = bmesh.new(); f = [bm.verts.new((x, -.022, z)) for x, z in prof]; b = [bm.verts.new((x, .022, z)) for x, z in prof]; n = len(prof)
    bm.faces.new(f); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((f[i], b[i], b[(i + 1) % n], f[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.008, segments=1, affect='EDGES')
    for v in bm.verts: v.co += noise.noise_vector(v.co * 5 + Vector((seed, 0, 0))) * .012
    P = [finish(bm, board, at(0, -.1, 0), seed, grain='x')]; c = (L - .02) / 2 + .02
    P.append(words(text, .185, lm, at(c, -.131, -.005), depth=.007, seed=seed)); P.append(words(text, .185, lm, at(c, -.069, -.005, rz=180), depth=.007, seed=seed))
    for x in (-.05, .05): P.append(lathe([(.016, 0), (.011, .009)], fe, at(x, -.122, .05 * (1 if x > 0 else -1), rx=90), sides=6))
    return P
S2 = dict(size=2.0, near=7)
made += [('sign_cabin', join(standing('My cabin', 1.72, 3)), {}, S2), ('sign_campfire', join(standing('Campfire', 1.62, 4)), {}, S2), ('sign_teleport', join(standing('Teleport', 1.62, 5)), {}, S2),
         ('sign_library', join(mounted('Library', 1.45, 6)), {}, S2), ('sign_wishlist', join(mounted('Wishlist', 1.5, 7)), {}, S2)]
pl = [tube([(0, 0, -.5), (.02, 0, .8), (-.015, .01, 1.9), (.015, 0, 2.95)], [.12, .092, .08, .062], post, seed=2, sides=10, rough=.018), lathe([(.1, 2.93), (.12, 2.96), (.02, 3.08)], dark, sides=9, rough=.01)]
for k in range(7): a = k * .9; pl.append(setmoss(slab((.28, .22, .22), st, at(math.cos(a) * .22, math.sin(a) * .22, .03, rx=R.uniform(-15, 15), rz=a * 57), seed=80 + k, cuts=(1, 1, 1), edge=.04, rough=.018, chips=.06), .8))
made.append(('finger_pole', join(pl), {}, S2))
for i, (k, t, L) in enumerate((('cabin', 'My cabin', 1.02), ('library', 'Library', .84), ('campfire', 'Campfire', 1.0), ('wishlist', 'Wishlist', .9), ('gate', 'Teleport', .98), ('tree', 'Old tree', .92))): made.append(('arrow_' + k, join(arrow(t, L, 20 + i)), {}, S2))
family(made, 'village_signs', 2048, aodist=.25, lods=(.4, .12), reviews=False)
