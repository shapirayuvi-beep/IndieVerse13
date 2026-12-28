"""Fewer, bigger draws: copies of Blender models that share their images are joined into one mesh.

Every separate mesh costs the processor and the graphics card the same small sum, however few triangles it has, and on a laptop that sum is most of the
frame. The models' directions are painted in each model's own space (assets3d.py), so a joined mesh carries in every corner how its piece was turned (the
column 'turn', a quaternion) and look.textured_shader turns the painted direction by it.
"""
import numpy as np
from .ahead import breathe
from panda3d.core import (BitMask32, Geom, GeomNode, GeomTriangles, GeomVertexArrayFormat, GeomVertexData, GeomVertexFormat, InternalName, LODNode, LQuaternionf, PandaNode,
                          LMatrix3f, NodePath, Vec3, Vec4)

STRIDE = 13            # floats in one corner: place 3, direction 3, colour 1 (four bytes), image 2, turn 4
_FORMAT = None; _raw = {}


def vertex_format():
    """the models' own columns and the turn"""
    global _FORMAT
    if _FORMAT is None:
        a = GeomVertexArrayFormat()
        a.addColumn('vertex', 3, Geom.NT_float32, Geom.C_point); a.addColumn('normal', 3, Geom.NT_float32, Geom.C_normal)
        a.addColumn('color', 1, Geom.NT_packed_dabc, Geom.C_color); a.addColumn('texcoord', 2, Geom.NT_float32, Geom.C_texcoord)
        a.addColumn(InternalName.make('turn'), 4, Geom.NT_float32, Geom.C_other)
        f = GeomVertexFormat(); f.addArray(a); _FORMAT = GeomVertexFormat.registerFormat(f)
    return _FORMAT


def key(node):
    """what tells one mesh from another, however many copies of its node there are: copies share their corners. (id(node) does not do it: Python makes a new
    wrapper for every copy, so towns kept a new set of meshes on every visit, about 90 MB each time. Stage R11)"""
    g = node.getGeom(0); return g.getVertexData().getArray(0).this, g.getPrimitive(0).this


def corners(node):
    """(corners as floats, triangle numbers) of a mesh; the originals are shared, so each is read once"""
    g = node.getGeom(0); k = key(node)
    if k not in _raw:
        vd = g.getVertexData().convertTo(vertex_format()); v = np.frombuffer(bytes(vd.getArray(0).getHandle().getData()), '<f4').reshape(-1, STRIDE).copy()
        pr = g.getPrimitive(0).decompose(); t = pr.getVertices(); w = '<u2' if pr.getIndexType() == Geom.NT_uint16 else '<u4' if pr.getIndexType() == Geom.NT_uint32 else 'u1'
        idx = np.frombuffer(bytes(t.getHandle().getData()), w).astype(np.uint32) if pr.isIndexed() else np.arange(pr.getFirstVertex(), pr.getFirstVertex() + pr.getNumVertices(), dtype=np.uint32)
        _raw[k] = (v, idx, g)          # g keeps the pointers in the key alive
    return _raw[k][:2]


TOGETHER = 40000          # corners worked out in one go: more would be a long slice of a frame


def join(pieces, name):
    """pieces: (GeomNode, 4x4 transform, (r, g, b) tint); returns a GeomNode and the tint that must stay on the node because a corner's colour ends at 1.
    Copies of one mesh are worked out together (the same meshes stay side by side in the result): a town has fifty thousand of them, most of a few corners"""
    top = max(1.0, max(max(t) for _, _, t in pieces)); same = {}
    for q in pieces:
        c = corners(q[0]); same.setdefault(id(c[0]), (c, []))[1].append(q)
    total = sum(len(c[0]) * len(g) for c, g in same.values()); big = total > 65000
    V, I, n, m_ = np.empty((total, STRIDE), np.float32), np.empty(sum(len(c[1]) * len(g) for c, g in same.values()), '<u4' if big else '<u2'), 0, 0          # filled lot by lot, so that the work can be cut into slices
    for (v, idx), group in same.values():
        lot = max(1, TOGETHER // max(1, len(v)))
        for at in range(0, len(group), lot):
            n, m_ = _copies(V, I, n, m_, v, idx, group[at:at + lot], top); breathe()
    vd = GeomVertexData(name, vertex_format(), Geom.UH_static); vd.uncleanSetNumRows(n); memoryview(vd.modifyArray(0)).cast('B')[:] = memoryview(V).cast('B'); breathe()
    t = GeomTriangles(Geom.UH_static); t.setIndexType(Geom.NT_uint32 if big else Geom.NT_uint16); ia = t.modifyVertices(); ia.uncleanSetNumRows(len(I))
    memoryview(ia).cast('B')[:] = memoryview(I).cast('B')
    g = Geom(vd); g.addPrimitive(t); gn = GeomNode(name); gn.addGeom(g); return gn, top


def _copies(V, I, n, m_, v, idx, group, top):
    """write the copies of one mesh into V and I from row n and number m_ on; returns where the next ones go"""
    k, c = len(group), len(v); M = np.array([tuple(q[1].getRow(r)) for q in group for r in range(4)], np.float32).reshape(k, 4, 4); A = M[:, :3, :3]
    ln = np.sqrt((A * A).sum(2)); R = A / ln[:, :, None]; out = V[n:n + k * c].reshape(k, c, STRIDE); out[:] = v
    out[:, :, :3] = v[:, :3] @ A + M[:, 3:4, :3]
    nr = v[:, 3:6] @ (A / (ln * ln)[:, :, None]); nr /= np.maximum(np.sqrt((nr * nr).sum(2)), 1e-9)[:, :, None]; out[:, :, 3:6] = nr
    mirror = (np.cross(A[:, 0], A[:, 1]) * A[:, 2]).sum(1) < 0; R[mirror, 0] *= -1.0
    still = np.abs(R - np.eye(3, dtype=np.float32)).max((1, 2)) < 1e-5 if v[:, 9:].any() else np.zeros(k, bool)          # a mesh joined before keeps the turns it has
    t = np.array([q[2] for q in group]) / top; dyed = np.abs(t - 1).max(1) > 0.004
    for i in range(k):
        if not still[i]:
            q = LQuaternionf(); q.setFromMatrix(LMatrix3f(*R[i].ravel().tolist())); out[i, :, 9:] = (q.getI(), q.getJ(), q.getK(), q.getR())
    if dyed.any():
        col = v.view('<u4')[:, 6]; new = np.tile(col & 0xFF000000, (int(dyed.sum()), 1))
        for sh, f in ((16, 0), (8, 1), (0, 2)):
            new |= np.minimum(((col >> sh) & 255) * t[dyed, f, None] + 0.5, 255).astype(np.uint32) << sh
        out.view('<u4')[dyed, :, 6] = new
    J = np.tile(idx, (k, 1))
    if mirror.any():                               # seen in a mirror: the corners run the other way round
        J[mirror] = idx.reshape(-1, 3)[:, ::-1].ravel()
    J = J + (n + c * np.arange(k, dtype=np.int64))[:, None]; I[m_:m_ + J.size] = J.ravel(); return n + k * c, m_ + J.size


def thinned(node, step):
    """the same mesh with corners closer together than `step` metres taken as one, for things seen from afar (each corner keeps its place on the painted image)"""
    v, idx = corners(node); q = np.floor(v[:, :3] / step + 0.5).astype(np.int64) + 8192; _, first, inv = np.unique(q[:, 0] << 28 | q[:, 1] << 14 | q[:, 2], return_index=True, return_inverse=True)
    f = inv.ravel()[idx].reshape(-1, 3); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); _, one = np.unique(np.sort(f, 1)[ok], axis=0, return_index=True)
    t = idx.reshape(-1, 3)[ok][one]              # the corners themselves stay (their image and direction belong together), only their places move
    if not len(t) or len(t) > 0.93 * len(idx) / 3:
        return node
    use, new = np.unique(t, return_inverse=True); w = v[use].copy(); w[:, :3] = v[first][inv.ravel()[use], :3]
    vd = GeomVertexData('thin', vertex_format(), Geom.UH_static); vd.uncleanSetNumRows(len(w)); memoryview(vd.modifyArray(0)).cast('B')[:] = w.tobytes(); p = GeomTriangles(Geom.UH_static); p.setIndexType(Geom.NT_uint32)
    ia = p.modifyVertices(); ia.uncleanSetNumRows(t.size); memoryview(ia).cast('B')[:] = new.astype('<u4').tobytes(); g = Geom(vd); g.addPrimitive(p); gn = GeomNode(node.getName()); gn.addGeom(g); return gn


def dressed(src, node, parent, top):
    """hang a joined mesh under parent, looking like the original src"""
    n = parent.attachNewNode(node); n.setState(src.getState()); n.clearColorScale()          # the tints are in the corners now
    if top != 1.0:
        n.setColorScale(top, top, top, 1)
    s = src.node(); ctl = s.getDrawControlMask(); n.node().adjustDrawMask(ctl & s.getDrawShowMask(), ctl & ~s.getDrawShowMask(), BitMask32(0)); return n


def _kind(n):
    """the image set a placed model wears, or None when it has parts that move or are repainted and must stay by itself"""
    lod = n.find('lod')
    if lod.isEmpty() or not isinstance(lod.node(), LODNode) or any(c.getName() not in ('lod', 'glow', 'glass') for c in n.getChildren()) or n.isHidden():
        return None
    body = lod.find('**/lod0/lod0'); body = body if not body.isEmpty() else lod.find('**/+GeomNode'); t = body.getTexture()
    return t.getName() if t else None


def _tint(c, top):
    """the colour scale of c with those of all it hangs from, up to and with top"""
    t = Vec4(1); q = c
    while True:
        if q.hasColorScale():
            s = q.getColorScale(); t = Vec4(t[0] * s[0], t[1] * s[1], t[2] * s[2], 1)
        if q == top or q.getParent().isEmpty():
            return t[0], t[1], t[2]
        q = q.getParent()


def from_afar(parent):
    """the lightest step of every model on a world in one mesh for each set of images, for when the world is a ball in another world's sky.
    Returns (the new node, stashed; the models it stands for)"""
    lots, own = {}, []
    for n in parent.getChildren():
        lod = n.find('lod')
        if lod.isEmpty() or not isinstance(lod.node(), LODNode) or n.isHidden() or (not n.getName().startswith('melt-') and _kind(n) is None):
            continue
        i = lod.node().getNumSwitches() - 1; cs = lod.getChild(i).findAllMatches('**/+GeomNode'); own.append(n)
        if lod.node().getIn(i) < 1000:                          # too small to be seen from there
            continue
        for c in cs:
            t = c.getTexture(); lots.setdefault((t.getName() if t else '', c.getName()[:3]), (c, []))[1].append((c.node(), c.getMat(parent), _tint(c, n)))
    root = parent.attachNewNode('from-afar')
    for (k, _), (src, pieces) in lots.items():
        gn, top = join(pieces, 'afar-' + k); dressed(src, gn, root, top)
    root.stash(); return root, own


def village(parent, cell=13.0):
    """join the models standing under parent: same images and close together. Each group keeps the models' own steps from fine to light meshes,
    changing when its nearest piece would. Returns (models joined, groups)"""
    lots = {}
    for n in parent.getChildren():
        k = _kind(n)
        if k is not None and np.linalg.det(np.array([[n.getMat().getCell(r, c) for c in range(3)] for r in range(3)])) > 0:
            lots.setdefault(k, []).append(n)
    done = groups = 0; stay = parent.attachNewNode('joined'); stay.stash()          # empty marks where the models stood (the test cameras look for them)
    for k, ns in lots.items():
        while ns:
            a = ns[0].getPos(); near = [n for n in ns if (n.getPos() - a).length() < (cell * 0.4 if 'signs' in k else cell)]; ns = [n for n in ns if n not in near]
            if len(near) > 1:
                _group(parent, k, near, stay); done += len(near); groups += 1
    _halos(parent, stay); return done, groups, stay


def _halos(parent, marks):
    """the round glows of all the lamps in one mesh for each picture"""
    from . import look
    lots = {}
    for n in parent.getChildren():
        if n.getName() == 'lampglow' and not n.isHidden():
            c = n.getColorScale(); lots.setdefault(n.getTexture().getName() + str(n.getTexture().this), (n.getTexture(), []))[1].append((n.getPos(), n.getScale()[0], tuple(c), n))
    for tex, items in lots.values():
        look.halos([i[:3] for i in items], tex).reparentTo(parent)
        for i in items:
            i[3].removeNode()


def _group(parent, name, ns, marks):
    mid = sum((n.getPos() for n in ns), Vec3(0)) / len(ns); root = parent.attachNewNode('melt-' + name); lod = LODNode('lod'); ln = root.attachNewNode(lod); lod.setCenter(mid)
    steps = max(n.find('lod').node().getNumSwitches() for n in ns); near = 0.0
    for s in range(steps):
        lots, far = {}, 0.0
        for n in ns:
            ld = n.find('lod'); i = min(s, ld.node().getNumSwitches() - 1); sc = n.getScale()[0]
            far = max(far, ld.node().getIn(i) * sc + (n.getPos() - mid).length() * (0.5 if s == 0 and steps > 1 else 1.0))
            for c in ld.getChild(i).findAllMatches('**/+GeomNode'):
                lots.setdefault(c.getName()[:3], (c, []))[1].append((c.node(), c.getMat(parent), _tint(c, n)))
        g = ln.attachNewNode(f'lod{s}')
        for kind, (src, pieces) in lots.items():
            gn, top = join(pieces, f'{name}-{kind}{s}'); dressed(src, gn, g, top)
        far = max(far, near + 0.1); lod.addSwitch(far, near); near = far
    for kind in ('glow', 'glass'):
        cs = [n.find(kind) for n in ns if not n.find(kind).isEmpty()]
        if cs:
            gn, top = join([(c.node(), c.getMat(parent), (1.0, 1.0, 1.0)) for c in cs], f'{name}-{kind}'); dressed(cs[0], gn, root, top)
    for n in ns:
        k = marks.attachNewNode(n.getName()); k.setMat(n.getMat()); n.removeNode()


# ---------------------------------------------------------------- worlds seen from another world
class FarWorlds:
    """The other worlds hang in the sky hundreds of metres away with every leaf drawn. Their big meshes get a lighter list of triangles (corners closer
    together than about two pixels are taken as one; the corners themselves are shared, so it costs almost no memory), pieces that would be specks are left
    out, and all of it is back long before you arrive."""
    SKIN = 175.0           # metres from the ground at which the full mesh is back
    STEP = 0.35            # metres; at SKIN one pixel is about 0.18

    def __init__(self, base, worlds):
        from concurrent.futures import ThreadPoolExecutor
        self.base = base; self.rows = {}; self.specks = {}; self.light = {}; self.gone = set(); self.afar = {}; ex = ThreadPoolExecutor(1); self.wait = []
        for w in worlds:
            self.afar[w] = from_afar(w.node); rows = self.rows[w] = []; self.specks[w] = [c for kind in ('GeomNode', 'TextNode') for c in w.node.findAllMatches('**/+' + kind) if self._speck(c)]
            for c in w.node.findAllMatches('**/+GeomNode'):
                if any(isinstance(a.node(), LODNode) for a in c.getAncestors()) or c.node().getNumGeoms() != 1 or c.node().getGeom(0).getPrimitive(0).getNumFaces() < 2500:
                    continue
                self.wait.append((rows, c, ex.submit(lighter, c.node().getGeom(0), self.STEP * (4 if c.getName() == w.node.getName() or c.getName() in ('water', 'atmo') else 1))))
        ex.shutdown(wait=False); base.taskMgr.doMethodLater(0.25, self.tick, 'far-worlds')

    SPECK = 5.5            # metres from corner to corner

    def _speck(self, c):
        b = c.getTightBounds(); return bool(b) and (b[1] - b[0]).length() < self.SPECK

    def _show(self, c, on):
        """by the cameras' bits, so that the game's own hide() and show() go on working"""
        n = c.node(); every = PandaNode.getAllCameraMask(); none = BitMask32(0)
        if not on:
            c.setPythonTag('melt-mask', (n.getDrawControlMask() & every, n.getDrawShowMask())); n.adjustDrawMask(none, every, none)
        elif c.hasPythonTag('melt-mask'):
            ctl, shown = c.getPythonTag('melt-mask'); c.clearPythonTag('melt-mask'); n.adjustDrawMask(ctl & shown, ctl & ~shown, every & ~ctl)

    def tick(self, task):
        while self.wait and self.wait[0][2].done():
            rows, c, f = self.wait.pop(0); g = f.result()
            if g is not None:
                rows.append((c, c.node().getGeom(0).makeCopy(), g)); self.light.pop(next(w for w, r in self.rows.items() if r is rows), None)
        eye = self.base.cam.getPos(self.base.render)
        for w, rows in self.rows.items():
            far = (eye - w.node.getPos(self.base.render)).length() - w.R > self.SKIN + (0 if self.light.get(w) else 8)
            if (w in self.gone) != far:
                (self.gone.add if far else self.gone.discard)(w); whole, own = self.afar[w]; whole.unstash() if far else whole.stash()
                for c in own:
                    if not c.isEmpty():
                        c.stash() if far else c.unstash()
                for c in self.specks[w]:
                    if not c.isEmpty():
                        self._show(c, not far)
            if self.light.get(w) != far:
                self.light[w] = far
                for c, full, few in rows:
                    if not c.isEmpty():
                        c.node().setGeom(0, few if far else full)
        return task.again


def lighter(geom, step):
    """the same corners with fewer triangles, or None when that saves little"""
    vd = geom.getVertexData(); f = vd.getFormat(); k = f.getArrayWith(InternalName.getVertex()); col = f.getArray(k).getColumn(InternalName.getVertex())
    if col.getNumericType() != Geom.NT_float32:
        return None
    a = np.frombuffer(bytes(vd.getArray(k).getHandle().getData()), '<f4').reshape(-1, f.getArray(k).getStride() // 4)[:, col.getStart() // 4:][:, :3]
    pr = geom.getPrimitive(0).decompose()
    if pr.isIndexed():
        ty = pr.getIndexType(); idx = np.frombuffer(bytes(pr.getVertices().getHandle().getData()), '<u2' if ty == Geom.NT_uint16 else '<u4' if ty == Geom.NT_uint32 else 'u1')
    else:
        idx = np.arange(pr.getFirstVertex(), pr.getFirstVertex() + pr.getNumVertices())
    q = np.floor(a / step).astype(np.int64) + 8192; _, first, inv = np.unique(q[:, 0] << 28 | q[:, 1] << 14 | q[:, 2], return_index=True, return_inverse=True)
    t = first[inv.ravel()][idx].reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    if len(t) > 0.7 * len(idx) / 3 or not len(t):
        return None
    big = len(a) > 65000; p = GeomTriangles(Geom.UH_static); p.setIndexType(Geom.NT_uint32 if big else Geom.NT_uint16); ia = p.modifyVertices(); ia.uncleanSetNumRows(t.size)
    memoryview(ia).cast('B')[:] = t.astype('<u4' if big else '<u2').tobytes(); g = Geom(vd); g.addPrimitive(p); g.setBoundsType(geom.getBoundsType()); return g


def split(n, cell):
    """cut a mesh that lies all over a town into squares of `cell` metres, each a node of its own under a holder 'parts' with the look of the old one"""
    if not n.node().isGeomNode() or n.node().getNumGeoms() != 1:
        return n
    old = n.node(); g = old.getGeom(0); vd = g.getVertexData(); a = vd.getArray(0); st = a.getArrayFormat().getStride()
    if vd.getNumArrays() != 1 or st % 4 or vd.getFormat().getColumn(InternalName.getVertex()).getStart() != 0:
        return n
    V = np.frombuffer(bytes(a.getHandle().getData()), np.uint8).reshape(-1, st); P = V[:, :8].copy().view('<f4'); pr = g.getPrimitive(0).decompose()
    w = '<u2' if pr.getIndexType() == Geom.NT_uint16 else '<u4' if pr.getIndexType() == Geom.NT_uint32 else 'u1'
    T = (np.frombuffer(bytes(pr.getVertices().getHandle().getData()), w).astype(np.int64) if pr.isIndexed() else np.arange(pr.getFirstVertex(), pr.getFirstVertex() + pr.getNumVertices())).reshape(-1, 3)
    mid = np.floor(P[T].mean(1) / cell).astype(int); lot = mid[:, 0] * 4096 + mid[:, 1]; order = np.argsort(lot, kind='stable'); cuts = np.nonzero(np.diff(lot[order]))[0] + 1
    holder = n.getParent().attachNewNode(PandaNode('parts')); holder.setState(n.getState())
    for t in np.split(T[order], cuts):
        use, new = np.unique(t, return_inverse=True); d = GeomVertexData('part', vd.getFormat(), Geom.UH_static); d.uncleanSetNumRows(len(use)); memoryview(d.modifyArray(0)).cast('B')[:] = V[use].tobytes()
        p = GeomTriangles(Geom.UH_static); p.setIndexType(Geom.NT_uint32); ia = p.modifyVertices(); ia.uncleanSetNumRows(t.size); memoryview(ia).cast('B')[:] = new.ravel().astype('<u4').tobytes()
        q = Geom(d); q.addPrimitive(p); gn = GeomNode(n.getName()); gn.addGeom(q, old.getGeomState(0)); holder.attachNewNode(gn)
    n.removeNode(); return holder
