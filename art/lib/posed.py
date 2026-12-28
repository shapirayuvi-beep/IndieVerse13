"""Figures that never move: the dense pieces of body.py and dressed.py bent into a pose once, for statues and crowds (stage R8)."""
from dressed import *


def bend(F, names, pose):
    """copies of these pieces in a pose, as a list of objects"""
    sol = moves.solve(F.bones, pose); out = []
    for nm in names:
        p = F.pieces[nm]; o = p['high'].copy(); o.data = p['high'].data.copy(); bpy.context.collection.objects.link(o); n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        J, W = F.weights(co, p['bones']); new = np.zeros_like(co)
        for b, (q, s) in enumerate(sol):
            w = np.where(J == b, W, 0).sum(1)
            if w.any(): k = w > 0; v = co[k]; t = 2 * np.cross(np.broadcast_to(q[:3], v.shape), v); new[k] += w[k, None] * (v + q[3] * t + np.cross(np.broadcast_to(q[:3], v.shape), t) + s)
        o.data.vertices.foreach_set('co', new.ravel()); o.data.update(); out.append(o)
    return out


def hand(F, pose, side='R'):
    """the place and turn of a hand in a pose, to put a tool in it: the tool stands along z"""
    q, s = moves.solve(F.bones, pose)[[b[0] for b in F.bones].index('hand' + side)]; c = moves.qrot(q, ((-.322 if side == 'R' else .322), -.05, .53)) + s
    R = Matrix([[*r] for r in np.column_stack([moves.qrot(q, e) for e in np.eye(3)])]).to_4x4(); return Matrix.Translation(V3(c)) @ R
