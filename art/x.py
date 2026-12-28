p='../art/worlds/hollow_skull.py'; s=open(p,encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("(.75, -5.05, 8.75), (3.1, -5.0, 9.35), .52, .62), .55)","(.75, -5.05, 9.15), (3.0, -5.05, 9.8), .5, .6), .55)")
r("(3.1, -5.0, 9.35), (5.5, -3.2, 8.1), .62, .5), .6)","(3.0, -5.05, 9.8), (5.1, -3.6, 8.7), .6, .5), .6)")
r("(5.5, -3.2, 8.1), (5.75, -3.1, 6.2), .5), .5)","(5.1, -3.6, 8.7), (5.35, -3.35, 6.0), .5), .5)")
r("(2.6, -4.8, 5.15), (5.6, -3.2, 5.75), .62, .82), .7)","(2.5, -4.75, 4.95), (5.4, -3.3, 5.3), .55, .78), .6)")
r("(5.7, -3.0, 5.85), (7.3, -.2, 6.05), .66, .5), .35)","(5.5, -3.1, 5.4), (7.3, -.2, 5.8), .66, .5), .35)")
r("(7.3, -.2, 6.05), (6.7, 2.6, 6.6)","(7.3, -.2, 5.8), (6.7, 2.6, 6.4)")
r("a = math.radians(-10); ex, ez = X - 2.62, z - 7.3;","a = math.radians(-14); ex, ez = X - 2.55, z - 7.45;")
r("(np.abs(ex) / 1.72) ** 2.7 + (np.abs(ez) / 1.42) ** 2.7) ** (1 / 2.7)","(np.abs(ex) / 1.74) ** 2.4 + (np.abs(ez) / 1.80) ** 2.4) ** (1 / 2.4)")
r("np.clip((6.95 - z) / 1.55, 0, 1); hw = .12 + .72 * t ** .8","np.clip((7.15 - z) / 1.9, 0, 1); hw = .12 + .86 * t ** .8")
r("(0, -4.9, 8.5), (0, -5.75, 7.05), .5, .34)","(0, -4.9, 8.9), (0, -5.75, 7.3), .5, .36)")
r("np.maximum(z - 6.95, 5.3 - .12","np.maximum(z - 7.15, 5.2 - .14")
# mouth before the teeth
a=s.index("    hw = np.sqrt((np.abs(P[:, 0]) / 3.55)"); b=s.index("def earth(P, d)"); m=s[a:b]; s=s[:a]+"    return d\n\n\n"+s[b:]
r("    for i, (x, low, w) in enumerate(TEETH):","    hw = np.sqrt((np.abs(P[:, 0]) / 3.6) ** 2 + (np.maximum(P[:, 2] - 1.0, 0) / 3.35) ** 2); d = cut(d, np.maximum((hw - 1) * 3, P[:, 1] + 3.0), .14)       # the mouth: a level way in, under the teeth\n    for i, (x, low, w) in enumerate(TEETH):")
r("top = 4.95 - .12 * x * x","top = 5.0 - .10 * x * x")
# roots hug the stone
r("def limb(pts, r0, r1, seed, wob=.0):","def limb(pts, r0, r1, seed, wob=.0, hug=False):")
r("    n = len(P); tubes.append(tube(P,","    if hug: P = P[:3] + [on(*p, out=r0 * (.55 - .3 * j / len(P))) if p.z > ground(p.x, p.y, RAD) - .1 else p for j, p in enumerate(P[3:])]\n    n = len(P); tubes.append(tube(P,")
r("r0 * .34, 60 + i, .10)","r0 * .34, 60 + i, .16, True)")
r(".13, .045, 80 + i, .12)",".13, .045, 80 + i, .14, True)")
# trim what lies under the ground
r("# ---------------------------------------------------------------- the gravestone","bm = bmesh.new(); bm.from_mesh(skull.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < ground(v.co.x, v.co.y, RAD) - .3], context='VERTS'); bm.to_mesh(skull.data); bm.free()\n\n# ---------------------------------------------------------------- the gravestone")
r("rock('slate', '#737d78', '#464d52', '#a0a99c', moss='#465a3c', moss2='#71803f', bump=.035)","rock('slate', '#737d78', '#59625f', '#8d978c', moss='#465a3c', moss2='#6b7a40', bump=.035, bands=('#5a6469', .8))")
r("ink = g.soften(ink, 1);","print('ink', ink.sum(), front.sum()); ink = g.soften(ink, 1);")
open(p,'w',encoding='utf8',newline='\n').write(s)
