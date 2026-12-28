"""Petals and broad leaves (stage R4): one surface that is bent along its length, cupped across it and curled at the rim, with real thickness."""
from sculpt import *


def petal(L, W, e, mat, seed=0, curl=.3, torn=0.0, wave=.10, thick=1.0, rows=15, cols=10, M=None, base=.2, tip=1.0):
    """grows along +x from the origin; e: how steeply it rises at its foot, middle and tip (radians); torn: how deep the weather has split its edge"""
    r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 6); t = 1 - (1 - np.linspace(0, 1, rows + 1)) ** 1.15; u = np.linspace(-1, 1, cols + 1); u = np.sign(u) * (1 - (1 - np.abs(u)) ** 1.25); ang = np.interp(t, [0, .5, .85, 1], [e[0], e[1], e[2], e[2] - curl * 2.4])
    st = np.diff(t) * L; mid = (ang[1:] + ang[:-1]) / 2; x = np.concatenate([[0], np.cumsum(np.cos(mid) * st)]); z = np.concatenate([[0], np.cumsum(np.sin(mid) * st)]); half = W / 2 * np.sin(np.pi * np.clip(t * (.99 - base) + base, 0, 1) ** 1.3) ** .70; half = np.maximum(half * (1 - .25 * np.clip((t - .8) / .2, 0, 1) ** 2), W * .012)
    T, U = np.meshgrid(t, u, indexing='ij'); H = half[:, None] * np.ones_like(U); wide = U * H
    for k, (at_, side) in enumerate(((.62, 1), (.78, -1), (.9, 1))):           # splits run in from the edge
        if torn: wide = wide - np.sign(U) * H * torn * (.42 if k == 0 else .28) * np.clip(1 - np.abs(T - at_ - .10 * (1 - np.abs(U))) / .055, 0, 1) * (U * side > 0) * np.clip((np.abs(U) - .35) / .65, 0, 1)
    cup = .46 * (1 - .55 * T); lift = np.abs(U) ** 2.1 * H * cup - curl * W * .14 * np.clip((np.abs(U) - .72) / .28, 0, 1) ** 2 * np.clip(T * 3 - .6, 0, 1)
    lift = lift + wave * W * .5 * np.abs(U) ** 2 * (np.sin(T * 9 + ph[0]) * .6 + np.sin(T * 17 + ph[1] + U * 2) * .3) * np.clip(T * 3, 0, 1) + .012 * W * np.sin(U * 13) * (1 - np.abs(U)) * (1 - T * .6) - .035 * W * np.exp(-(U / .07) ** 2) * (1 - T)
    nx, nz = -np.sin(ang)[:, None], np.cos(ang)[:, None]; V = np.stack([x[:, None] + nx * lift, wide, z[:, None] + nz * lift], -1); th = thick * (.05 + .17 * (1 - U ** 2) * (1 - T) ** 1.2) * min(1, L / 6)
    down = np.stack([-nx * np.ones_like(U), U * .4, -nz * np.ones_like(U)], -1); B = V + down * th[..., None]; c = cols + 1; n = (rows + 1) * c; i, j = np.meshgrid(np.arange(rows), np.arange(cols), indexing='ij'); a = (i * c + j).ravel()
    F = [(p, p + c, p + c + 1, p + 1) for p in a.tolist()] + [(p + n, p + 1 + n, p + c + 1 + n, p + c + n) for p in a.tolist()]; ring = list(range(c)) + [k * c + cols for k in range(1, rows + 1)] + list(range(rows * c + cols - 1, rows * c - 1, -1)) + [k * c for k in range(rows - 1, 0, -1)]
    F += [(p, q, q + n, p + n) for p, q in zip(ring, ring[1:] + ring[:1])]
    me = bpy.data.meshes.new('petal'); P = np.concatenate([V.reshape(-1, 3), B.reshape(-1, 3)]); me.from_pydata(P.tolist(), [], F); me.update(); me.shade_smooth()          # the faces are wound outward already; guessing the outside again turns a thin petal inside out
    two = lambda A: np.concatenate([A.ravel(), A.ravel()]).astype(np.float32); inside = np.concatenate([np.ones(n), np.zeros(n)]).astype(np.float32)
    g = np.stack([two(U * 2.2 * (.35 + .65 * T ** .5)), np.full(2 * n, seed * 5.3, np.float32), two(T * L * .16)], 1); q = me.attributes.new('gco', 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', g.astype(np.float32).ravel())
    for k, v in dict(part=np.full(2 * n, r.random(), np.float32), moss=two(T), ink=two(np.abs(U)), deep=inside, edge=two(np.sin(ph[3]) * .5 + .5 + 0 * T)).items(): q = me.attributes.new(k, 'FLOAT', 'POINT'); q.data.foreach_set('value', v.astype(np.float32))
    me.materials.append(mat)
    if M is not None: me.transform(M)
    o = bpy.data.objects.new('petal', me); bpy.context.collection.objects.link(o); return o


def petalpaint(name, rim='#b8447c', mid='#e8b4c2', pale='#f2d9cd', foot='#e9c277', vein='#c86a94', bump=.035):
    """rose at the tip and the rim, pale in the middle, gold where it grows from the heart, with veins that follow the petal"""
    p = Paint(name); t, u, inside = p.val('moss'), p.val('ink'), p.val('deep'); v1 = p.noise(9, (1, 1, .10), 3, warp=.15); v2 = p.noise(24, (1, 1, .08), 2, off=4); big = p.noise(1.3, (1, 1, 1.6), 4, off=7); fleck = p.noise(26, detail=3, off=11)
    lines = p.ramp(p.math('ABSOLUTE', p.math('SUBTRACT', v1, .5)), .0, .07); c = p.mix(p.ramp(big, .35, .65), lin(mid), lin(pale)); k = p.math('ADD', p.math('ADD', p.math('MULTIPLY', p.ramp(t, .50, 1.0), .95), p.math('MULTIPLY', p.ramp(u, .55, 1.0), .75)), p.math('MULTIPLY', p.math('SUBTRACT', big, .5), .7))
    c = p.mix(p.ramp(k, .12, 1.0), c, lin(rim)); c = p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, lines), .42), c, lin(vein)); c = p.mix(p.math('MULTIPLY', p.ramp(v2, .45, .7), .16), c, lin('#ffffff')); f = p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(t, .04, .34)), p.math('MULTIPLY_ADD', inside, .75, .2)); c = p.mix(f, c, lin(foot))
    c = p.mix(p.math('MULTIPLY', p.math('MULTIPLY', p.ramp(fleck, .60, .68), p.ramp(p.noise(2.0, off=15), .5, .66)), .55), c, lin('#8a5a4a')); c = p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, inside), .22), c, lin('#a85a86')); p.col = c
    p.height, p.depth, p.rough = p.math('ADD', p.math('MULTIPLY', lines, .5), p.math('MULTIPLY', v2, .5)), bump, .42; return p


def leafpaint(name, base='#3d5c34', light='#6c8a44', vein='#98a865', dry='#8a7440'):
    p = Paint(name); t, u = p.val('moss'), p.val('ink'); v1 = p.noise(5, (1, 1, .5), 3, warp=.3); big = p.noise(1.1, detail=5, off=3); fine = p.noise(20, detail=3, off=6); lines = p.ramp(p.math('ABSOLUTE', p.math('SUBTRACT', v1, .5)), .0, .05); c = p.mix(p.ramp(big, .35, .68), lin(base), lin(light)); c = p.scale(c, p.math('MULTIPLY_ADD', fine, .6, .7))
    c = p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, lines), .5), c, lin(vein)); c = p.mix(p.math('MULTIPLY', p.math('SUBTRACT', 1.0, p.ramp(u, .0, .05)), .7), c, lin(vein)); c = p.mix(p.math('MULTIPLY', p.ramp(u, .86, 1.0), p.ramp(p.noise(2.5, off=9), .45, .6)), c, lin(dry)); p.col = c; p.height, p.depth, p.rough = p.math('ADD', p.math('MULTIPLY', lines, .6), p.math('MULTIPLY', fine, .3)), .03, .5; return p
