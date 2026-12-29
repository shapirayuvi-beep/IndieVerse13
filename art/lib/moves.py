"""Skeletons and movements of people and animals, in plain numbers (no Blender needed).

A rig is a list of bones (name, parent, joint). A clip is a function of the phase t, 0 to 1 and round again, that gives each bone a turn
(degrees about x, y, z at its joint) and the first bone a shift too. bake() writes every clip as N rows of an image: for each bone a turn (a quaternion)
and a shift, so the graphics card can move a mesh by itself (game/cozy/folk.py). Figures look toward -Y; +x is their left hand, -x the right one.

Signs: arm or leg forward = x turn below 0; knee bent = above 0; elbow bent = below 0; nod down = above 0; left arm out = y turn below 0, right arm out = above 0.
"""
import json, math
import numpy as np

N = 24; TAU = math.tau
sin = lambda t, k=1, o=0.0: math.sin(TAU * (k * t + o))
cos = lambda t, k=1, o=0.0: math.cos(TAU * (k * t + o))
def pulse(t, a, b, soft=.06):
    """1 between a and b, with soft ends"""
    f = lambda x: 0.0 if x <= 0 else 1.0 if x >= 1 else x * x * (3 - 2 * x)
    return f((t - a) / soft) * f((b - t) / soft)


# ---------------------------------------------------------------- two legs: every dressed animal, knight, robot, hooded figure and Astra
def biped():
    B = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 0, .56)), ('spine', 'hips', (0, 0, .72)), ('chest', 'spine', (0, 0, .9)), ('head', 'chest', (0, .0, 1.09)), ('jaw', 'head', (0, -.09, 1.2))]
    for n, s in (('L', 1), ('R', -1)):
        B += [('uarm' + n, 'chest', (s * .19, 0, 1.0)), ('farm' + n, 'uarm' + n, (s * .27, .005, .79)), ('hand' + n, 'farm' + n, (s * .31, -.03, .6)),
              ('thigh' + n, 'hips', (s * .1, 0, .54)), ('shin' + n, 'thigh' + n, (s * .11, -.01, .3)), ('foot' + n, 'shin' + n, (s * .11, .01, .08)), ('ear' + n, 'head', (s * .1, .02, 1.42))]
    return B + [('skirtF', 'hips', (0, -.12, .62)), ('skirtB', 'hips', (0, .12, .62)), ('cape', 'chest', (0, .14, 1.0)), ('cape2', 'cape', (0, .2, .62)), ('tail', 'hips', (0, .14, .56)), ('tail2', 'tail', (0, .32, .5))]


def P(**kw): return {k: tuple(v) + (0,) * (3 - len(v)) if isinstance(v, (tuple, list)) else (v, 0, 0) for k, v in kw.items()}


def stand(t, breath=1.0, lean=0.0):
    """weight on the left leg, arms hanging loose; everything else starts from here"""
    b = sin(t); w = 1 + .12 * lean
    return P(root=(0, 0, 0), hips=(0, 4 * w, 7), spine=(1.2 * b * breath, -4 * w, -3), chest=(-1.6 * b * breath, -2.5, -4), head=(1.0 * sin(t, 1, .15), 2.5, 2), jaw=0,
             uarmL=(4 + 1.2 * b, -5 - 1.5 * b), farmL=(-16 - 2 * b, 0, 0), handL=(-6, 0, 0), uarmR=(-3 + 1.2 * b, 6 + 1.5 * b), farmR=(-20 - 2 * b, 0, 0), handR=(-8, 0, 0),
             thighL=(0, -5, 0), shinL=1, footL=(-1, 1, 0), thighR=(-13, 6, -10), shinR=16, footR=(-3, -9, -8), skirtF=(-3 + b, 0, 0), skirtB=(2 + b, 0, 0), cape=(2 + 1.5 * sin(t, 1, .1), 0, 0), cape2=(3 + 2.5 * b, 0, 0),
             tail=(-4 + 3 * b, 0, 9 * sin(t)), tail2=(-6, 0, 14 * sin(t, 1, -.12)), earL=(2 * sin(t, 2), 0, 0), earR=(2 * sin(t, 2, .3), 0, 0))


def over(p, **kw):
    q = dict(p); q.update(P(**kw)); return q


def add(p, **kw):
    q = dict(p)
    for k, v in P(**kw).items(): q[k] = tuple(a + b for a, b in zip(q.get(k, (0, 0, 0)), v))
    return q


def idle(t): return add(stand(t), head=(0, 0, 4 * sin(t)))


def idle2(t):
    """shifts to the other leg and looks round"""
    w = .5 - .5 * cos(t); look = 34 * (pulse(t, .12, .42, .1) - pulse(t, .55, .85, .1)); p = stand(t)
    return add(p, hips=(0, -8 * w, -14 * w), spine=(0, 8 * w, 6 * w), chest=(0, 5 * w, 8 * w + look * .25), head=(-3 * w, -5 * w, look * .8), thighL=(-13 * w, -6 * w, 10 * w), shinL=16 * w, footL=(-3 * w, 9 * w, 8 * w),
               thighR=(13 * w, -1 * w, 10 * w), shinR=-15 * w, footR=(3 * w, 8 * w, 8 * w), farmL=-14 * w, uarmL=(-6 * w, 0, 0), earL=(0, -14 * pulse(t, .12, .3), 0), earR=(0, 14 * pulse(t, .55, .7), 0))


def walk(t, wide=1.0):
    def leg(o):
        th = -25 * sin(t, 1, o) - 4; kn = 7 + 46 * max(0.0, cos(t, 1, o + .04)) ** 1.6; return th, kn, -(th + kn) * .55 + 14 * max(0, -sin(t, 1, o + .08)) ** 2
    (a, b, c), (d, e, f) = leg(0), leg(.5); s, k = sin(t), cos(t, 2, .02)
    return P(root=(0, 0, 0), _shift=(0, 0, -.022 + .018 * k), hips=(3, -3.5 * cos(t), 8 * s), spine=(3, 3.5 * cos(t), -4 * s), chest=(1 + 1.2 * k, 1.5 * cos(t), -10 * s), head=(-5 - 1.5 * cos(t, 2, .15), 0, 6 * s),
             uarmL=(24 * s, -6, 0), farmL=(-26 + 9 * s, 0, 0), handL=(-8 + 6 * sin(t, 1, -.1), 0, 0), uarmR=(-24 * s, 6, 0), farmR=(-26 - 9 * s, 0, 0), handR=(-8 - 6 * sin(t, 1, -.1), 0, 0),
             thighL=(a, -1, 0), shinL=b, footL=c, thighR=(d, 1, 0), shinR=e, footR=f, skirtF=(-12 - 5 * cos(t, 2), 0, 5 * s), skirtB=(13 + 5 * cos(t, 2, .1), 0, 5 * s), cape=(9 + 3 * k, 0, 3 * s), cape2=(9 + 5 * cos(t, 2, -.15), 0, 5 * s),
             tail=(6 + 4 * k, 0, 13 * sin(t, 1, -.1)), tail2=(-4 + 6 * cos(t, 2, -.2), 0, 18 * sin(t, 1, -.22)), earL=(6 * cos(t, 2, -.12), 0, 0), earR=(6 * cos(t, 2, -.16), 0, 0))


def talk(t):
    """explains something: one hand opens, then the other, with small nods"""
    a, b = pulse(t, .02, .48, .12), pulse(t, .46, .98, .12); p = stand(t)
    return add(p, spine=(3, 0, 4 * a - 4 * b), chest=(2, 0, 5 * a - 5 * b), head=(3 + 5 * sin(t, 4) * .6, 3 * sin(t, 2), -5 * a + 5 * b), jaw=9 * max(0, sin(t, 6)) * (.5 + .5 * abs(sin(t, 1.0))),
               uarmR=(-26 * a, 10 * a, -8 * a), farmR=(-58 * a + 7 * sin(t, 4) * a, 0, -14 * a), handR=(-16 * a, 26 * a, 0), uarmL=(-24 * b, -10 * b, 8 * b), farmL=(-56 * b + 7 * sin(t, 4) * b, 0, 14 * b), handL=(-16 * b, -26 * b, 0))


def wave(t):
    w = sin(t, 3)
    return add(over(stand(t), uarmR=(-30, 112, 0), farmR=(-24, 34 + 20 * w, 0), handR=(0, 16 * w, 0)), spine=(0, -4, 0), chest=(-2, -4, 0), head=(-4, 6 + 2 * w, -4), jaw=7, earL=(-8, 0, 0), earR=(-8, 0, 0), tail=(0, 0, 14 * w))


def sit(t):
    """on a seat .42 m high; the game lowers nothing, the hips come down by themselves"""
    b = sin(t); p = stand(t)
    return over(p, _shift=(0, .06, -.13), hips=(-3, 0, 0), spine=(7 + b, 0, 2), chest=(3 - b, 0, 2), head=(-4 + 2 * b, 0, 9 * sin(t)), thighL=(-80, -9, 0), shinL=(74, 0, 0), footL=(4, 0, 0), thighR=(-78, 10, 0), shinR=(70, 0, 0), footR=(6, 0, 0),
                uarmL=(-22, -4, 0), farmL=(-46, 0, 14), handL=(4, 0, 0), uarmR=(-22, 4, 0), farmR=(-48, 0, -14), handR=(4, 0, 0), skirtF=(-62, 0, 0), skirtB=(8, 0, 0), tail=(18, 0, 26 + 6 * b), cape=(-2, 0, 0), cape2=(-4, 0, 0))


def sittalk(t):
    """tells you something while they sit across from you"""
    a, b = pulse(t, .02, .48, .12), pulse(t, .46, .98, .12)
    return add(sit(t), spine=(4 * a, 0, 3 * a - 3 * b), chest=(2, 0, 4 * a - 4 * b), head=(2 + 3 * sin(t, 4), 3 * sin(t, 2), -4 * a + 4 * b), jaw=9 * max(0, sin(t, 6)) * (.5 + .5 * abs(sin(t, 1.0))),
               uarmR=(-16 * a, 12 * a, -6 * a), farmR=(-34 * a + 6 * sin(t, 4) * a, 0, -10 * a), handR=(-14 * a, 22 * a, 0), uarmL=(-16 * b, -12 * b, 6 * b), farmL=(-34 * b + 6 * sin(t, 4) * b, 0, 10 * b), handL=(-14 * b, -22 * b, 0))


# --- one movement for each trade. The tool is in the right hand
def job_hold(t):
    """holds a light up and looks into the dark"""
    b = sin(t); return add(over(stand(t), uarmR=(-42 + 2 * b, 16, 0), farmR=(-46 + 3 * b, 0, 0), handR=(86 - 5 * b, -14, 0)), chest=(-1, 0, 6), head=(-2, 0, 12 * b))
def job_hammer(t):
    k = t / .62 if t < .62 else 0; up = (.5 - .5 * math.cos(math.pi * min(1, k))) if t < .62 else max(0.0, 1 - (t - .62) / .1) if t < .72 else -.12 * math.exp(-(t - .72) * 12)
    return add(over(stand(t), uarmR=(-28 - 66 * up, 8, 0), farmR=(-46 - 48 * up, 0, 0), handR=(-6 - 26 * up, 0, 0), uarmL=(-32, -2, 12), farmL=(-54, 0, 22)), spine=(12 - 9 * up, 0, 0), chest=(8 - 8 * up, 0, -8 * up), head=(12 - 5 * up, 0, 0))
def job_polish(t):
    c, s = cos(t, 2), sin(t, 2); return add(over(stand(t), uarmL=(-34, -6, 10), farmL=(-72, 0, 26), handL=(0, -30, 0), uarmR=(-36 + 7 * c, 6 + 5 * s, -8), farmR=(-66 + 9 * s, 0, -24 + 9 * c), handR=(0, 0, 14 * s)), spine=(5, 0, 0), head=(20, 6 * sin(t), 8))
def job_stir(t):
    c, s = cos(t, 2), sin(t, 2); return add(over(stand(t), uarmR=(-48 + 7 * c, 8 + 6 * s, -10), farmR=(-52 + 6 * s, 0, -12), handR=(50 + 9 * c, 10 * s, 0), uarmL=(-32, -6, 8), farmL=(-60, 0, 20)), spine=(8, 0, 3 * s), head=(16, 0, 5 * sin(t)))
def job_read(t):
    turn = pulse(t, .8, .95, .06); b = sin(t); return add(over(stand(t), uarmL=(-34 + b, -3, 6), farmL=(-74, 0, 22), handL=(-10, 0, 0), uarmR=(-34 + b, 3, -6), farmR=(-74 - 12 * turn, 0, -22 + 20 * turn), handR=(-10, 0, -20 * turn)), spine=(4, 0, 0), head=(22 - 7 * turn, 0, 11 * sin(t, 2) * .6))
def job_play(t):
    s = sin(t, 4); q = sin(t, 2); return add(over(stand(t), uarmL=(-30, -20, 14), farmL=(-88, 0, 12), handL=(0, -10 * sin(t, 4, .2), 0), uarmR=(-14, 10, -18), farmR=(-70 + 10 * s, 0, -34 + 6 * s), handR=(12 * s, 0, 0)), hips=(0, 4 * q, 0), spine=(-2, 4 * q, 0), head=(6 + 5 * abs(q), 8 * q, 0), thighR=(0, 0, 0), footR=(-10 * max(0, q), 0, 0))
def job_sweep(t):
    s = sin(t); return add(over(stand(t), uarmR=(-30 + 13 * s, 8, -16), farmR=(-44, 0, -20), handR=(26, 0, 14 * s), uarmL=(-44 + 13 * s, -4, 24), farmL=(-30, 0, 30), handL=(20, 0, 0)), hips=(0, 0, 9 * s), spine=(13, 0, 7 * s), chest=(4, 0, 8 * s), head=(12, 0, -10 * s))
def job_salute(t):
    k = pulse(t, .2, .7, .1); return add(over(stand(t), uarmR=(-10 - 40 * k, 8 + 22 * k, -18 * k), farmR=(-22 - 84 * k, 0, -34 * k), uarmL=(-10, -10, 0), farmL=(-34, 0, 0)), spine=(5 * k, 0, 0), head=(-4 + 14 * k, 0, 0))


# --- sword and shield: poses the game goes over to quickly, one after the other. The blade is in the right hand (at -x)
def fight(t, legs=1.0, **kw):
    b = sin(t); p = stand(t, .6); q = over(p, _shift=(0, 0, -.05), hips=(4, 0, 12), spine=(6 + b, 0, 0), chest=(2, 0, 4), head=(-6, 0, -14), thighL=(-26 * legs, -8, 0), shinL=(28 * legs, 0, 0), footL=(-4, 0, 0), thighR=(10 * legs, 9, 0), shinR=(20 * legs, 0, 0), footR=(-22 * legs, 0, 0),
        uarmL=(-46 + 2 * b, -8, 14), farmL=(-58, 0, 26), handL=(0, 0, 0), uarmR=(-24 + 2 * b, 16, -4), farmR=(-82, 0, -14), handR=(0, 0, 0)); return over(q, **kw)
def f_guard(t): return fight(t)
def f_block(t): return fight(t, uarmL=(-66, 4, 34), farmL=(-66, 0, 40), spine=(10, 0, 4), head=(6, 0, -10))
def f_wind_r(t): return fight(t, uarmR=(-46, 86, 0), farmR=(-84 + 3 * sin(t, 3), 0, 0), chest=(0, 0, -34), spine=(-4, 0, -12), uarmL=(-30, -10, 10))
def f_wind_l(t): return fight(t, uarmR=(-86, -30, 46), farmR=(-92 + 3 * sin(t, 3), 0, -36), chest=(4, 0, 34), spine=(4, 0, 12), uarmL=(-14, -34, 0))
def f_wind_o(t): return fight(t, uarmR=(-152, 10, 0), farmR=(-54 + 3 * sin(t, 3), 0, 0), chest=(-10, 0, -8), spine=(-8, 0, 0), uarmL=(-60, -14, 0), farmL=(-30, 0, 0))
def f_hit_r(t): return fight(t, uarmR=(-72, -22, 40), farmR=(-18, 0, -10), handR=(24, 0, 0), chest=(8, 0, 38), spine=(12, 0, 12), uarmL=(10, -26, 0), thighL=(-44, -8, 0), shinL=(40, 0, 0))
def f_hit_l(t): return fight(t, uarmR=(-66, 62, -20), farmR=(-14, 0, 0), handR=(24, 0, 0), chest=(8, 0, -30), spine=(12, 0, -10), uarmL=(-20, -20, 0), thighL=(-44, -8, 0), shinL=(40, 0, 0))
def f_hit_o(t): return fight(t, uarmR=(-58, 4, 4), farmR=(-12, 0, 0), handR=(30, 0, 0), chest=(16, 0, 10), spine=(18, 0, 0), uarmL=(6, -20, 0), thighL=(-48, -8, 0), shinL=(44, 0, 0))
def f_reel(t): w = sin(t, 2); return fight(t, spine=(-16, 6 * w, 0), chest=(-10, 6 * w, 0), head=(-8, 10 * w, 0), uarmL=(-20, -62, 0), farmL=(-30, 0, 0), uarmR=(-14, 66, 0), farmR=(-30 + 10 * w, 0, 0), thighL=(6, -10, 0), thighR=(-16, 12, 0))
def f_ride(t):
    """in the saddle, a lance under the right arm"""
    b = sin(t, 2); return over(sit(t), _shift=(0, 0, .02 * b), hips=(4, 0, 0), spine=(8 + 2 * b, 0, 0), chest=(2, 0, 0), head=(-8, 0, 8), thighL=(-46, -38, 0), shinL=(52, 0, 0), footL=(-10, 0, 0), thighR=(-46, 38, 0), shinR=(52, 0, 0), footR=(-10, 0, 0), uarmR=(-8, 16, 0), farmR=(-74, 0, 0), handR=(0, 0, 0), uarmL=(-40, 0, 26), farmL=(-70, 0, 36), skirtF=(-40, 0, 0))


BIPED = dict(idle=(idle, .22), idle2=(idle2, .1), walk=(walk, 1.15), talk=(talk, .3), wave=(wave, .55), sit=(sit, .2), sittalk=(sittalk, .26), hold=(job_hold, .16), hammer=(job_hammer, .75), polish=(job_polish, .45), stir=(job_stir, .4), read=(job_read, .12),
             play=(job_play, .4), sweep=(job_sweep, .5), salute=(job_salute, .22),
             guard=(f_guard, .5), block=(f_block, .5), wind_r=(f_wind_r, .5), wind_l=(f_wind_l, .5), wind_o=(f_wind_o, .5), hit_r=(f_hit_r, .5), hit_l=(f_hit_l, .5), hit_o=(f_hit_o, .5), reel=(f_reel, .8), ride=(f_ride, .9))


# ---------------------------------------------------------------- a ghost: cloth with nobody in it
HEM = 8
def ghost():
    return [('root', None, (0, 0, .8)), ('body', 'root', (0, 0, .95)), ('head', 'body', (0, 0, 1.2)), ('armL', 'body', (.2, -.02, 1.08)), ('armR', 'body', (-.2, -.02, 1.08)), ('armL2', 'armL', (.38, -.08, .94)), ('armR2', 'armR', (-.38, -.08, .94))] + \
        [(f'hem{i}', 'body', (.17 * math.sin(i / HEM * TAU), -.17 * math.cos(i / HEM * TAU), .8)) for i in range(HEM)]
def hems(t, k=1.0, back=0.0, spin=1):
    """a wave that runs round the hem"""
    out = {}
    for i in range(HEM):
        a = i / HEM * TAU; w = k * (9 * sin(t, spin, -i / HEM) + 5 * sin(t, 2, i * .37)); out[f'hem{i}'] = (back - w * math.cos(a), -w * math.sin(a), 0)
    return out
def g_idle(t): return {**P(_shift=(.03 * sin(t), 0, .05 * sin(t, 2) * .6), body=(2 * sin(t), 3 * sin(t, 1, .2), 5 * sin(t)), head=(3 * sin(t, 2), 5 * sin(t, 1, .1), 7 * sin(t)), armL=(-8 + 6 * sin(t), -8 * sin(t, 1, .1), 0), armR=(-8 + 6 * sin(t, 1, .3), 8 * sin(t, 1, .4), 0), armL2=(12 * sin(t, 1, -.15), 0, 0), armR2=(12 * sin(t, 1, .15), 0, 0)), **hems(t)}
def g_idle2(t): r = 30 * (pulse(t, .1, .4, .12) - pulse(t, .55, .9, .12)); return {**g_idle(t), **P(body=(2, 6 * sin(t), r * .4), head=(-4, 8 * sin(t), r))}
def g_walk(t): return {**P(_shift=(0, 0, .05 * sin(t)), body=(14 + 3 * sin(t), 4 * sin(t), 0), head=(-9, 3 * sin(t, 1, .2), 5 * sin(t)), armL=(22 + 5 * sin(t), -14, 0), armR=(22 + 5 * sin(t, 1, .4), 14, 0), armL2=(16 + 10 * sin(t, 1, -.2), 0, 0), armR2=(16 + 10 * sin(t, 1, .2), 0, 0)), **hems(t, 1.3, 24)}
def g_talk(t): a = sin(t, 2); return {**g_idle(t), **P(armL=(-40 - 14 * a, -12, 12), armR=(-40 + 14 * a, 12, -12), armL2=(-20 + 16 * sin(t, 2, -.2), 0, 0), armR2=(-20 + 16 * sin(t, 2, .3), 0, 0), head=(6 * sin(t, 4) * .6, 9 * a, 4 * sin(t)))}
def g_wave(t): w = sin(t, 3); return {**g_idle(t), **P(armR=(-20, 78 + 6 * w, 0), armR2=(0, 24 * sin(t, 3, -.15), 0), head=(-4, 9, 0))}
def g_job(t): return {**g_idle(t), **P(root=(0, 0, 360 * (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - .3) / .45)))), armL=(-10, -52 * pulse(t, .25, .8, .15), 0), armR=(-10, 52 * pulse(t, .25, .8, .15), 0)), **hems(t, 1.2, 0)}
GHOST = dict(idle=(g_idle, .3), idle2=(g_idle2, .11), walk=(g_walk, .55), talk=(g_talk, .3), wave=(g_wave, .5), job=(g_job, .16))


# ---------------------------------------------------------------- a jelly: a soft bell. Squash and stretch come from bones that move apart
def jelly():
    return [('root', None, (0, 0, .1)), ('top', 'root', (0, 0, .8))] + [(f'side{i}', 'root', (.36 * math.sin(i / 6 * TAU), -.36 * math.cos(i / 6 * TAU), .42)) for i in range(6)] + [('face', 'root', (0, -.4, .5)), ('float', 'root', (0, 0, .5))] + \
        [(f'frill{i}', 'root', (.34 * math.sin((i + .5) / 6 * TAU), -.34 * math.cos((i + .5) / 6 * TAU), .16)) for i in range(6)] + [('stalkL', 'top', (.16, -.05, .9)), ('stalkR', 'top', (-.16, -.05, .9))]
def squash(t, q, up=0.0, lean=0.0, wob=0.0):
    """q above 0: flat and wide; below 0: tall and thin"""
    o = {'_shift': (0, 0, up), 'top': (lean, 0, 0), '_top': (0, -lean * .004, -.24 * q), 'face': (0, 0, 0), '_face': (0, -.06 * q, -.12 * q), 'float': (0, 0, 25 * sin(t)), '_float': (.03 * sin(t), .03 * cos(t), .05 * sin(t, 1, .2) - .08 * q),
         'stalkL': (12 * sin(t, 1, .1) + 40 * q, 6 * sin(t, 1, .2), 0), 'stalkR': (12 * sin(t, 1, .2) + 40 * q, 6 * sin(t, 1, .35), 0)}
    for i in range(6):
        a = i / 6 * TAU; r = .1 * q + wob * sin(t, 2, i / 3); o[f'_side{i}'] = (r * math.sin(a), -r * math.cos(a), -.1 * q); a = (i + .5) / 6 * TAU; k = 10 * sin(t, 2, i / 6) - 26 * q; o[f'frill{i}'] = (-k * math.cos(a) * -1, k * math.sin(a), 0); o[f'_frill{i}'] = (.08 * q * math.sin(a), -.08 * q * math.cos(a), 0)
    return o
def j_idle(t): return squash(t, .22 * sin(t), wob=.012)
def j_idle2(t): o = squash(t, .2 * sin(t, 2), wob=.02); o['root'] = (0, 7 * sin(t), 26 * sin(t)); return o
def j_walk(t):
    air = min(1.0, max(0.0, (t - .28) / .52)); up = .55 * 4 * air * (1 - air); q = .75 * pulse(t, .06, .3, .12) - .5 * pulse(t, .3, .55, .12) + .55 * (pulse(t, .8, .98, .06)); return squash(t, q, up, 6 * (1 - 2 * air) if 0 < air < 1 else 0, .01)
def j_talk(t): o = squash(t, .16 * sin(t, 4) + .1 * sin(t, 1), wob=.015); o['root'] = (4 * sin(t, 2), 8 * sin(t), 0); return o
def j_wave(t): o = squash(t, .4 * sin(t, 2), .1 * max(0, -sin(t, 2)), wob=.02); o['stalkL'] = (0, -40 * sin(t, 4), 0); o['stalkR'] = (0, -40 * sin(t, 4), 0); return o
def j_job(t): o = j_walk(t); air = min(1.0, max(0.0, (t - .28) / .52)); o['root'] = (-360 * air * air * (3 - 2 * air) if air < 1 else 0, 0, 0); o['_shift'] = (0, 0, 1.0 * 4 * air * (1 - air)); return o
JELLY = dict(idle=(j_idle, .45), idle2=(j_idle2, .16), walk=(j_walk, 1.0), talk=(j_talk, .4), wave=(j_wave, .5), job=(j_job, .4))


# ---------------------------------------------------------------- four legs
SHAPES = dict(cat=dict(h=.27, l=.34, w=.065, neck=(0, -.21, .31), head=(0, -.25, .37), tail=(0, .2, .3), tail2=(0, .38, .42), ear=(.05, -.25, .48)),
              deer=dict(h=.8, l=.72, w=.12, neck=(0, -.42, .95), head=(0, -.6, 1.3), tail=(0, .45, .95), tail2=(0, .52, .88), ear=(.08, -.56, 1.42)),
              rabbit=dict(h=.17, l=.2, w=.06, neck=(0, -.12, .21), head=(0, -.15, .28), tail=(0, .17, .17), tail2=(0, .2, .18), ear=(.035, -.12, .38)),
              sheep=dict(h=.5, l=.5, w=.12, neck=(0, -.32, .62), head=(0, -.42, .72), tail=(0, .38, .6), tail2=(0, .42, .5), ear=(.1, -.42, .8)),
              horse=dict(h=1.15, l=1.08, w=.17, neck=(0, -.56, 1.32), head=(0, -1.0, 1.95), tail=(0, .72, 1.4), tail2=(0, .86, 1.05), ear=(.07, -.96, 2.1)),
              beast=dict(h=.58, l=.72, w=.13, neck=(0, -.4, .7), head=(0, -.58, .86), tail=(0, .46, .68), tail2=(0, .64, .55), ear=(.07, -.56, .98)))
def four(k):
    s = SHAPES[k]; h, l, w = s['h'], s['l'], s['w']; e = s['ear']
    B = [('root', None, (0, 0, 0)), ('body', 'root', (0, l * .25, h)), ('chest', 'body', (0, -l * .1, h)), ('neck', 'chest', s['neck']), ('head', 'neck', s['head'])]
    for a, y, p in (('F', -l / 2, 'chest'), ('B', l / 2, 'body')):
        for n, q in (('L', 1), ('R', -1)):
            kn = .02 if a == 'F' else -.03
            B += [(f'up{a}{n}', p, (q * w, y, h * .95)), (f'lo{a}{n}', f'up{a}{n}', (q * w, y + kn * h, h * .5)), (f'paw{a}{n}', f'lo{a}{n}', (q * w, y, h * .12))]
    return B + [('tail', 'body', s['tail']), ('tail2', 'tail', s['tail2']), ('earL', 'head', e), ('earR', 'head', (-e[0], e[1], e[2]))]
def legs4(t, off, sw=24, kn=38):
    o = {}
    for k, f in off.items():
        back = k[0] == 'B'; th = -sw * sin(t, 1, f); b = 5 + kn * max(0, cos(t, 1, f + .05)) ** 1.5; o['up' + k] = (th - (b * .35 if back else 0), 0, 0); o['lo' + k] = (b if back else b, 0, 0) if back else (b, 0, 0); o['paw' + k] = (-(th + b * .65) * .5, 0, 0)
    return o
def quad(kind):
    big = kind in ('deer', 'sheep', 'horse', 'beast'); cat = kind == 'cat'; hop = kind == 'rabbit'; tl = 16 if cat else 6
    def base(t): b = sin(t); return P(body=(0, 0, 0), chest=(.8 * b, 0, 0), neck=(1.5 * b, 0, 0), head=(0, 0, 5 * sin(t)), tail=(0, 0, tl * sin(t)), tail2=(8 * cos(t) if cat else 0, 0, 1.4 * tl * sin(t, 1, -.15)), earL=(0, 10 * pulse(t, .3, .4, .04), 0), earR=(0, -10 * pulse(t, .62, .72, .04), 0))
    def i2(t):
        d = pulse(t, .1, .88, .13); n = sin(t, 6) * d
        if cat: return add(base(t), root=(0, 0, 0), chest=(4 * d, 0, 10 * d), neck=(30 * d, 0, 14 * d), head=(38 * d + 8 * n, 0, 14 * d), upFL=(-52 * d, 0, 0), loFL=(-44 * d - 8 * n, 0, 0), pawFL=(-30 * d, 0, 0))      # washes a paw
        if hop: return add(base(t), chest=(-26 * d, 0, 0), neck=(-8 * d, 0, 0), head=(14 * d + 3 * n, 0, 20 * sin(t) * d), upFL=(-20 * d, 0, 0), upFR=(-20 * d, 0, 0), loFL=(-30 * d, 0, 0), loFR=(-30 * d, 0, 0), _shift=(0, 0, .01 * d))          # sits up and sniffs
        dn = dict(deer=78, horse=66).get(kind, 46); return add(base(t), chest=(5 * d, 0, 0), neck=(dn * d, 0, 0), head=((-8 if kind == 'deer' else 6) * d + 5 * n, 0, 0), upFL=(-9 * d, 0, 0), upFR=(6 * d, 0, 0))                                      # grazes
    def wk(t): return {**add(base(t), chest=(0, 0, 3 * sin(t)), body=(0, 0, -3 * sin(t)), neck=(4 * cos(t, 2), 0, 0), head=(-3 * cos(t, 2, .1), 0, -3 * sin(t)), tail=(-10 if cat else 0, 0, 0)), **legs4(t, dict(BL=0, FL=.25, BR=.5, FR=.75), 22 if big else 26), '_shift': (0, 0, .012 * cos(t, 2) * (2 if big else 1))}
    def rn(t):
        s, c = sin(t), cos(t); air = max(0.0, s); H = dict(cat=.05, deer=.16, rabbit=.14, sheep=.07, horse=.2, beast=.1)[kind]
        o = add(base(t), body=(14 * c, 0, 0), chest=(-18 * c, 0, 0), neck=(6 * c, 0, 0), head=(3 * c, 0, 0), tail=(-14, 0, 0)); a = 40 * c
        for q, d in (('L', 0), ('R', .04)):
            f = cos(t, 1, d); o['upF' + q] = (-34 * f - 6, 0, 0); o['loF' + q] = (22 + 26 * max(0, sin(t, 1, d + .1)), 0, 0); o['pawF' + q] = (10, 0, 0); o['upB' + q] = (36 * f - 8, 0, 0); o['loB' + q] = (24 - 20 * f, 0, 0); o['pawB' + q] = (-14 + 14 * f, 0, 0)
        o['_shift'] = (0, 0, H * air); return add(o, earL=(26 if hop else 14, 0, 0), earR=(26 if hop else 14, 0, 0))
    def st(t):
        b = sin(t); a = 34 if cat else 20                                                # sits on the ground and enjoys being stroked
        return add(base(t), _shift=(0, 0, -.05 * (1 if cat else 2)), body=(-a, 0, 0), chest=(-6, 0, 0), neck=(a * .5 - 8 * abs(b), 0, 8 * b), head=(a * .6 - 6, 14 * b, 0), upBL=(-38, -8, 0), upBR=(-38, 8, 0), loBL=(80, 0, 0), loBR=(80, 0, 0), pawBL=(-10, 0, 0), pawBR=(-10, 0, 0),
                   upFL=(a + 4, 0, 0), upFR=(a + 4, 0, 0), tail=(a + 10, 0, 40 + 10 * b), tail2=(0, 0, 40 + 20 * sin(t, 1, -.1)))
    def dw(t):                                                                        # it has lain down on its side, asleep for good
        w = SHAPES[kind]['w']; return P(root=(0, 88, 0), _root=(0, 0, w * 1.1), neck=(10, 0, 0), head=(-8, 0, 0), upFL=(-24, 0, 0), upFR=(-10, 0, 0), loFL=(30, 0, 0), loFR=(22, 0, 0), upBL=(18, 0, 0), upBR=(6, 0, 0), loBL=(20, 0, 0), loBR=(26, 0, 0), tail=(-8, 0, 0), tail2=0, chest=0, body=0)
    def bt(t):                                                                        # draws back, and snaps
        a = pulse(t, .05, .42, .12); b = pulse(t, .4, .7, .07); return add(base(t), _shift=(0, .1 * a - .32 * b, .02 * b), chest=(8 * a - 12 * b, 0, 0), neck=(-16 * a + 20 * b, 0, 0), head=(-20 * a + 12 * b, 0, 0), upFL=(14 * a - 30 * b, 0, 0), upFR=(10 * a - 34 * b, 0, 0), upBL=(-10 * a + 22 * b, 0, 0), upBR=(-10 * a + 18 * b, 0, 0))
    return dict(idle=(base, .3), idle2=(i2, .12), walk=(wk, dict(cat=1.3, deer=.8, rabbit=1.8, sheep=1.1, horse=.8, beast=1.1)[kind]), run=(rn, 1.7 if kind == 'horse' else 2.1), sit=(st, .35), down=(dw, .1), **(dict(bite=(bt, .9)) if kind == 'beast' else {}))


# ---------------------------------------------------------------- birds
def bird(): return [('root', None, (0, 0, 0)), ('body', 'root', (0, .0, .12)), ('head', 'body', (0, -.07, .19)), ('wingL', 'body', (.045, -.01, .17)), ('wingR', 'body', (-.045, -.01, .17)), ('wingL2', 'wingL', (.14, 0, .17)), ('wingR2', 'wingR', (-.14, 0, .17)), ('legL', 'body', (.03, 0, .08)), ('legR', 'body', (-.03, 0, .08)), ('tail', 'body', (0, .1, .13))]
FOLD = dict(wingL=(10, 82, -62), wingR=(10, -82, 62), wingL2=(0, 0, -20), wingR2=(0, 0, 20))
def b_idle(t): return {**FOLD, **P(body=(2 * sin(t), 0, 0), head=(0, 0, 30 * (pulse(t, .1, .35, .03) - pulse(t, .5, .8, .03))))}
def b_peck(t): d = pulse(t, .1, .8, .08); return {**FOLD, **P(body=(38 * d, 0, 0), head=(30 * d + 22 * d * max(0, sin(t, 5)), 0, 0), legL=(-38 * d, 0, 0), legR=(-38 * d, 0, 0), tail=(-8 * d, 0, 0))}
def b_walk(t): return {**FOLD, **P(_head=(0, -.022 * cos(t, 2), 0), legL=(-32 * sin(t), 0, 0), legR=(32 * sin(t), 0, 0), body=(0, 3 * cos(t), 0)), '_shift': (0, 0, .004 * cos(t, 2))}
def b_fly(t): s = sin(t); return P(_shift=(0, 0, -.03 * s), body=(-4, 0, 0), wingL=(0, -38 * s - 6, 0), wingR=(0, 38 * s + 6, 0), wingL2=(0, -30 * sin(t, 1, -.18), 0), wingR2=(0, 30 * sin(t, 1, -.18), 0), legL=(70, 0, 0), legR=(70, 0, 0))
BIRD = dict(idle=(b_idle, .25), idle2=(b_peck, .3), walk=(b_walk, 1.6), run=(b_fly, 4.0), sit=(b_idle, .2))
FLOCK = [(math.cos(j / 7 * TAU) * (6 + (j % 3) * 1.5), math.sin(j / 7 * TAU) * (6 + (j % 3) * 1.5), j * .4, j / 7 * TAU) for j in range(7)]      # as the old flock flew
def flock():
    B = [('root', None, (0, 0, 0))]
    for j, (x, y, z, a) in enumerate(FLOCK):
        B.append((f'b{j}', 'root', (x, y, z)))
        for n, s in (('L', 1), ('R', -1)): B += [(f'w{n}{j}', f'b{j}', (x + s * .06 * math.cos(a), y + s * .06 * math.sin(a), z))]
    return B
def f_fly(t):
    o = {}
    for j, (x, y, z, a) in enumerate(FLOCK):
        g = pulse((t + j * .13) % 1, .55, .98, .1); w = (1 - g) * 40 * sin(t, 6, j * .29) - 9 * g; ax = (-math.sin(a), math.cos(a))        # flaps for a while, then glides
        o[f'b{j}'] = (0, 0, 0); o[f'_b{j}'] = (0, 0, .12 * sin(t, 1, j * .2)); o[f'wL{j}'] = (-w * ax[0], -w * ax[1], 0); o[f'wR{j}'] = (w * ax[0], w * ax[1], 0)
    return o


# ---------------------------------------------------------------- the puzzle cube creature: eight little cubes that hold hands
CUBE = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
def cube(): return [('root', None, (0, 0, .55)), ('core', 'root', (0, 0, .55))] + [(f'c{i}', 'root', (x * .15, y * .15, .55 + z * .15)) for i, (x, y, z) in enumerate(CUBE)] + [('legL', 'root', (.1, 0, .25)), ('legR', 'root', (-.1, 0, .25))]
def c_pose(t, gap, axis=None, turn=0.0, **kw):
    o = P(**kw); T = quat_m(turn if axis == 0 else 0, turn if axis == 1 else 0, turn if axis == 2 else 0)
    for i, c in enumerate(CUBE):
        c = np.array(c, float); g = gap * (1 + .4 * sin(t, 1, i / 8)); m = T if axis is not None and c[axis] > 0 else np.eye(3); o[f'_c{i}'] = tuple(m @ (c * (.15 + g)) - c * .15); o[f'c{i}'] = (turn if axis == 0 else 0, turn if axis == 1 else 0, turn if axis == 2 else 0) if axis is not None and c[axis] > 0 else (0, 0, 0)
    return o
ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
def c_idle(t): return c_pose(t, .02 + .015 * sin(t), _shift=(0, 0, .02 * sin(t)), core=(0, 0, 0), legL=0, legR=0)
def c_idle2(t): return c_pose(t, .03 + .06 * pulse(t, .1, .9, .15), 2 if t < .5 else 0, 90 * ease(t / .4) if t < .5 else 90 * ease((t - .5) / .4))
def c_walk(t): s = sin(t); return c_pose(t, .02 + .012 * cos(t, 2), _shift=(0, 0, .03 * abs(s)), root=(4, 7 * s, 0), legL=(-34 * s, 0, 0), legR=(34 * s, 0, 0))
def c_job(t): return c_pose(t, .12 * pulse(t, .1, .9, .2), 1, 90 * ease((t - .2) / .5), root=(0, 0, 360 * ease(t)))
CUBES = dict(idle=(c_idle, .35), idle2=(c_idle2, .16), walk=(c_walk, 1.5), run=(c_walk, 2.4), sit=(c_job, .3))


RIGS = dict(biped=(biped(), BIPED), ghost=(ghost(), GHOST), jelly=(jelly(), JELLY), **{k: (four(k), quad(k)) for k in SHAPES}, bird=(bird(), BIRD), flock=(flock(), dict(idle=(f_fly, .35))), cube=(cube(), CUBES))


# ---------------------------------------------------------------- from turns to an image
def quat(x, y, z):
    """turn about x first, then y, then z (degrees) as (x, y, z, w)"""
    x, y, z = (math.radians(v) / 2 for v in (x, y, z)); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([sx * cy * cz - cx * sy * sz, cx * sy * cz + sx * cy * sz, cx * cy * sz - sx * sy * cz, cx * cy * cz + sx * sy * sz])
def qmul(a, b): return np.array([a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]])
def qrot(q, v): v = np.asarray(v, float); return v + 2 * np.cross(q[:3], np.cross(q[:3], v) + q[3] * v)
def quat_m(x, y, z): q = quat(x, y, z); return np.column_stack([qrot(q, e) for e in np.eye(3)])


def solve(bones, pose):
    """for each bone its turn and the shift that goes with it, so that a point v at rest lands at turn(v) + shift"""
    done, out = {}, []; J = {n: np.array(j, float) for n, _, j in bones}
    for n, par, j in bones:
        q = quat(*pose.get(n, (0, 0, 0))); mv = np.array(pose.get('_' + n, (0, 0, 0)), float)
        if par is None: mv = mv + np.array(pose.get('_shift', (0, 0, 0)), float); w, p = q, J[n] + mv
        else: pq, pp = done[par]; w, p = qmul(pq, q), pp + qrot(pq, J[n] - J[par] + mv)
        done[n] = (w, p); out.append((w, p - qrot(w, J[n])))
    return out


def bake():
    """(image rows x columns x 4, index for the game)"""
    wide = 2 * max(len(b) for b, _ in RIGS.values()); rows, index = [], {}
    for rig, (bones, clips) in RIGS.items():
        index[rig] = {}; prev = None
        for name, (f, rate) in clips.items():
            index[rig][name] = [len(rows), rate]; prev = None
            for i in range(N):
                r = np.zeros((wide, 4), '<f4'); sol = solve(bones, f(i / N))
                for b, (q, s) in enumerate(sol):
                    if prev is not None and np.dot(q, prev[b]) < 0: q = -q              # the short way round between two pictures
                    r[2 * b] = q; r[2 * b + 1, :3] = s
                prev = [r[2 * b].copy() for b in range(len(sol))]; rows.append(r)
    return np.array(rows), index


if __name__ == '__main__':
    a, i = bake(); print(a.shape, json.dumps(i)[:300])
