"""A city at night that lives by its lights: rooms behind the windows, neon signs, beams under the lamps, and wet streets that mirror all of it.

The mirror is planar but cheap. A second camera under the street looks at a small stand-in of the town (dark blocks and everything that glows, two
meshes) instead of the town itself, so it costs a few draw calls and works on Low as well. The paving reads that picture where it is wet."""
import math

import numpy as np
from panda3d.core import (BoundingBox, Camera, FrameBufferProperties, Geom, GeomNode, GeomTriangles, GeomVertexArrayFormat, GeomVertexData, GeomVertexFormat, GeomVertexReader, InternalName, NodePath,
                          PerspectiveLens, Plane, Point3, SamplerState, Shader, TextNode, Texture, TransparencyAttrib, Vec2, Vec3, Vec4)

from . import look, melt
from .ahead import breathe

# ---------------------------------------------------------------- tuning
LIT = 0.42                                    # how many of the windows have somebody at home
ROOMS = (((1.00, 0.66, 0.30), 0.50), ((1.00, 0.80, 0.52), 0.22), ((0.50, 0.86, 1.00), 0.16), ((0.92, 0.50, 0.86), 0.12))          # the colour of a room and how often
NEON = ((1.00, 0.34, 0.52), (0.28, 0.92, 1.00), (1.00, 0.70, 0.26), (0.70, 0.48, 1.00), (0.40, 1.00, 0.70))
WARM = (1.0, 0.68, 0.32)
# where the glass is in one bay of a wall 3.1 m wide and two floors (6 m) high: x0, x1, z0, z1
GLASS = {
    'u_grid': [(x, x + 0.95, z, z + 1.72) for x in (-1.50, -0.475, 0.55) for z in (1.22, 4.22)],
    'u_fins': [(x, x + 0.42, z, z + 2.36) for x in (-1.14, -0.52, 0.10, 0.72) for z in (0.56, 3.56)],
    'u_bands': [(x, x + 0.70, z, z + 1.68) for x in (-1.50, -0.74, 0.03, 0.79) for z in (1.26, 4.26)],
    'u_solid': [(x, x + 0.40, z0, z1) for x in (-0.82, 0.42) for z0, z1 in ((0.70, 2.70), (3.10, 5.10))],
    'u_line': [(x, x + 0.60, z, z + 2.45) for x in (-1.49, 0.89) for z in (0.42, 3.42)],
}
# what the lights of each town are like. air: what the mirror shows where nothing stands; wet: how strong the mirror is, how much ground is puddles (lower: more), how dark they
# are; dusk: the glow on the horizon (colour, strength from the ground up) or None; beam: radius, colour and strength of the cones under the lamps; spill: light before the doors
MOODS = {
    'puzzle': dict(air=(0.085, 0.075, 0.170), dark=(0.018, 0.022, 0.042), wet=(1.0, 0.50, 0.42), beam=(2.3, (0.46, 0.76, 0.98), 0.62), lamp=(0.62, 0.90, 1.0), spill=0.26, disc=None,
                   dusk=((-20, (0.20, 0.13, 0.30), 1.0), (26, (0.17, 0.12, 0.30), 0.9), (80, (0.07, 0.10, 0.24), 0.62), (170, (0.03, 0.05, 0.14), 0.0))),
    'horror': dict(air=(0.036, 0.062, 0.070), dark=(0.016, 0.026, 0.030), wet=(1.0, 0.47, 0.40), beam=(1.9, (0.40, 0.95, 0.60), 0.20), lamp=(0.46, 1.0, 0.62), spill=0.20, disc=(24.0, (1.0, 1.05, 0.92)),
                   dusk=((-20, (0.09, 0.17, 0.17), 1.0), (20, (0.08, 0.15, 0.16), 0.9), (62, (0.04, 0.08, 0.10), 0.5), (130, (0.02, 0.04, 0.06), 0.0))),
    'cozy': dict(air=(0.52, 0.37, 0.30), dark=(0.115, 0.075, 0.062), wet=(0.62, 0.53, 0.55), beam=(1.8, (1.0, 0.70, 0.36), 0.20), lamp=(1.0, 0.74, 0.40), spill=0.13, disc=(30.0, (1.45, 0.92, 0.50)), dusk=None),
}

# ---------------------------------------------------------------- shaders
PANE_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix, p3d_ModelViewMatrixInverse;
in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec4 p3d_Color; in vec2 p3d_MultiTexCoord0; in vec4 room;
out vec2 uv; flat out vec4 rm; flat out vec3 col; out vec3 ray; out float far;
void main(){
  gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; gl_Position.z -= 0.00002 * gl_Position.w;
  uv = p3d_MultiTexCoord0; rm = room; col = p3d_Color.rgb;
  vec3 v = p3d_Vertex.xyz - (p3d_ModelViewMatrixInverse * vec4(0.0, 0.0, 0.0, 1.0)).xyz; far = length(v);
  ray = vec3(dot(v, vec3(-p3d_Normal.y, p3d_Normal.x, 0.0)), v.z, -dot(v, p3d_Normal));        // along the wall, up, into the room
}"""
PANE_FS = """#version 150
in vec2 uv; flat in vec4 rm; flat in vec3 col; in vec3 ray; in float far; out vec4 o;        // rm: width, height, a number of its own, brightness
float h1(float n){ return fract(sin(n * 91.7) * 4375.85); }
void main(){
  vec2 s = rm.xy; float deep = 1.7; vec3 p = vec3(uv * s, 0.0); vec3 d = ray; d.z = max(d.z, 0.02);
  // the walls, floor and ceiling of a small room behind the glass: which does the look meet first
  vec3 t = vec3((d.x > 0.0 ? s.x - p.x : -p.x) / (abs(d.x) < 1e-4 ? 1e-4 : d.x), (d.y > 0.0 ? s.y - p.y : -p.y) / (abs(d.y) < 1e-4 ? 1e-4 : d.y), deep / d.z);
  float k = min(t.x, min(t.y, t.z)); vec3 q = p + d * k; float back = q.z / deep; vec3 c;
  vec3 lampAt = vec3(s.x * 0.5, s.y * 0.86, deep * 0.55); float glow = 1.0 / (0.45 + dot(q - lampAt, q - lampAt) * 1.1);
  if (k == t.z) {
    vec2 b = q.xy / s; float kind = h1(rm.z); c = vec3(0.62);
    if (kind < 0.4) c *= 0.45 + 0.55 * step(0.12, fract(b.y * 4.0)) * (0.55 + 0.45 * h1(floor(b.x * 9.0) + floor(b.y * 4.0) * 13.0 + rm.z));       // shelves of books
    else if (kind < 0.7) c *= 1.0 - 0.6 * step(abs(b.x - 0.5), 0.24) * step(abs(b.y - 0.6), 0.16);                                              // a picture
    else c *= 1.0 - 0.75 * step(length((b - vec2(0.3 + 0.4 * h1(rm.z + 3.0), 0.42)) * vec2(s.x, s.y * 0.8)), 0.16) - 0.75 * step(abs(b.x - 0.3 - 0.4 * h1(rm.z + 3.0)), 0.13 / s.x) * step(b.y, 0.36);       // somebody
  } else if (k == t.y) c = d.y > 0.0 ? vec3(0.95) : vec3(0.34); else c = vec3(0.5);
  c *= glow;
  float curtain = h1(rm.z + 7.0); if (curtain < 0.45) { float e = curtain * 0.7; float in_ = min(uv.x, 1.0 - uv.x); if (in_ < e) c = vec3(0.46 + 0.10 * sin(uv.x * 46.0)); }
  c = mix(c, vec3(0.62), smoothstep(26.0, 60.0, far));                                    // from afar a window is only its light
  vec2 r = min(uv, 1.0 - uv) * s; float bar = min(abs(uv.x - 0.5) * s.x, min(r.x, r.y));
  c *= mix(0.25 + 0.75 * smoothstep(0.012, 0.022 + 0.0012 * far, bar), 1.0, smoothstep(18.0, 40.0, far));
  o = vec4(col * c * rm.w, 1.0);
}"""
BEAM_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix, p3d_ModelViewMatrixInverse;
in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec4 p3d_Color; out vec3 n; out vec3 v; out vec4 col;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; n = p3d_Normal; col = p3d_Color; v = (p3d_ModelViewMatrixInverse * vec4(0.0, 0.0, 0.0, 1.0)).xyz - p3d_Vertex.xyz; }"""
BEAM_FS = """#version 150
in vec3 n; in vec3 v; in vec4 col; out vec4 o;
void main(){ float l = length(v); float k = abs(dot(normalize(n), v / l)); o = vec4(col.rgb * col.a * k * k * k * smoothstep(0.8, 4.0, l), 1.0); }        // soft at its sides, and never a veil before your eyes"""
GLOW_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; in vec4 p3d_Vertex; in vec4 p3d_Color; out vec4 col;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; col = p3d_Color; }"""
GLOW_FS = """#version 150
in vec4 col; out vec4 o; void main(){ o = vec4(col.rgb * col.a, 1.0); }"""
FLAT_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; in vec4 p3d_Vertex; in vec4 p3d_Color; out vec4 col; out float far;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; far = gl_Position.w; col = p3d_Color; }"""
FLAT_FS = """#version 150
uniform vec3 air; in vec4 col; in float far; out vec4 o; void main(){ o = vec4(mix(air, col.rgb, col.a < 0.5 ? 1.0 : exp(-far * 0.012)), 1.0); }"""


def _wet_fs(taps):
    """the paving's shader with the mirror laid over it: still puddles here and there, damp stones that draw every light out into a long streak between them"""
    fs = look._textured_fs(); a = '  if (soft > 0.0) {'; assert fs.count(a) == 1 and fs.count('uniform vec4 repaint;') == 1
    fs = fs.replace('uniform vec4 repaint;', 'uniform vec4 repaint; uniform sampler2D mirTex; uniform vec3 mirRes; uniform vec3 mirAt; uniform vec3 wetK;')
    return fs.replace(a, '''  if (mirRes.z > 0.0) {
    vec3 hp = wpos - mirAt; float lay = vnoise(hp * 0.21) * 0.68 + vnoise(hp * 0.83 + 7.0) * 0.32; float water = smoothstep(wetK.y, wetK.y + 0.10, lay) * smoothstep(0.6, 0.95, n.z);
    vec2 su = gl_FragCoord.xy / mirRes.xy; float cosv = max(V.z, 0.0); float fr = 0.16 + 0.84 * pow(1.0 - cosv, 2.6);
    vec2 rip = vec2(vnoise(hp * 2.6 + osg_FrameTime * 0.35), vnoise(hp * 2.6 + 19.0 - osg_FrameTime * 0.3)) - 0.5; float near = 1.0 / (1.0 + dist * 0.10);
    vec2 at = su + mix(n.xy * vec2(0.075, 0.05), rip * 0.022, water) * near;
    vec3 calm = texture(mirTex, at).rgb; vec3 streak = vec3(0.0); float sum = 0.0;
    for (int i = 0; i < TAPS; i++) { float f = (float(i) + 0.5) / float(TAPS); float w = 1.0 - 0.7 * f; streak += texture(mirTex, at + vec2(0.0, (f - 0.35) * 0.17)).rgb * w; sum += w; }
    streak /= sum; col *= mix(0.80, wetK.z, water);
    col += mix(streak * (1.0 - 0.6 * orm.g) * 1.7, calm * 1.35, water) * fr * wetK.x;
  }
'''.replace('TAPS', str(taps)) + a)


def wet_shader(low):
    n = 3 if low else 6
    return look._make(f'wet{n}', lambda: _wet_fs(n), look._turned_vs)


# ---------------------------------------------------------------- meshes
_FORMATS = {}


def _format(extra):
    if extra not in _FORMATS:
        a = GeomVertexArrayFormat(); f32 = Geom.NT_float32
        a.addColumn('vertex', 3, f32, Geom.C_point); a.addColumn('normal', 3, f32, Geom.C_normal); a.addColumn('color', 4, f32, Geom.C_color); a.addColumn('texcoord', 2, f32, Geom.C_texcoord)
        if extra:
            a.addColumn(InternalName.make(extra), 4, f32, Geom.C_other)
        f = GeomVertexFormat(); f.addArray(a); _FORMATS[extra] = GeomVertexFormat.registerFormat(f)
    return _FORMATS[extra]


def mesh(name, rows, faces, extra=None):
    """rows: place 3, direction 3, colour 4, picture 2 and, with extra, four numbers more"""
    V = np.asarray(rows, '<f4'); F = np.asarray(faces, '<u4').reshape(-1, 3); vd = GeomVertexData(name, _format(extra), Geom.UH_static); vd.uncleanSetNumRows(len(V)); memoryview(vd.modifyArray(0)).cast('B')[:] = V.tobytes()
    t = GeomTriangles(Geom.UH_static); t.setIndexType(Geom.NT_uint32); ia = t.modifyVertices(); ia.uncleanSetNumRows(F.size); memoryview(ia).cast('B')[:] = F.tobytes(); g = Geom(vd); g.addPrimitive(t); n = GeomNode(name); n.addGeom(g); return NodePath(n)


class Sheets:
    """rectangles and boxes of plain colour"""
    def __init__(self): self.V, self.F = [], []

    def quad(self, p, u, w, col, n=None, more=()):
        """corner p, sides u and w; seen from the side n points to"""
        px, py, pz = p; ux, uy, uz = u; wx, wy, wz = w; o = len(self.V)          # plain numbers: some thirty thousand of these in a town
        nx, ny, nz = n if n is not None else (uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx); k = 1.0 / max(math.sqrt(nx * nx + ny * ny + nz * nz), 1e-9)
        t = (nx * k, ny * k, nz * k, col[0], col[1], col[2], col[3] if len(col) > 3 else 1.0); more = tuple(more)
        self.V += ((px, py, pz, *t, 0, 0, *more), (px + ux, py + uy, pz + uz, *t, 1, 0, *more), (px + ux + wx, py + uy + wy, pz + uz + wz, *t, 1, 1, *more), (px + wx, py + wy, pz + wz, *t, 0, 1, *more)); self.F += ((o, o + 1, o + 2), (o, o + 2, o + 3))

    def pool(self, x, y, z, rx, ry, col, k, turn=0.0):
        """a soft patch of light on the ground: full in the middle, gone at its rim"""
        m, o = 20, len(self.V); c, s = math.cos(turn), math.sin(turn); row = lambda q, a: (x + (math.cos(a) * c * rx - math.sin(a) * s * ry) * q, y + (math.cos(a) * s * rx + math.sin(a) * c * ry) * q, z, 0, 0, 1, *col)
        self.V.append((*row(0, 0), k, 0, 0))
        for q, f in ((0.35, 0.62), (0.7, 0.2), (1.0, 0.0)):
            self.V += [(*row(q, i / m * math.tau), k * f, 0, 0) for i in range(m)]
        self.F += [(o, o + 1 + i, o + 1 + (i + 1) % m) for i in range(m)] + [t for j in range(2) for i in range(m) for a, b in ((o + 1 + j * m + i, o + 1 + j * m + (i + 1) % m),) for t in ((a, a + m, b + m), (a, b + m, b))]

    def box(self, x0, y0, z0, x1, y1, z1, col):
        for p, u, w in (((x0, y0, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0)), ((x1, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0)), ((x1, y1, z0), (x0 - x1, 0, 0), (0, 0, z1 - z0)), ((x0, y1, z0), (0, y0 - y1, 0), (0, 0, z1 - z0)), ((x0, y0, z1), (x1 - x0, 0, 0), (0, y1 - y0, 0)), ((x0, y1, z0), (x1 - x0, 0, 0), (0, y0 - y1, 0))):
            self.quad(p, u, w, col)

    def node(self, name, extra=None): return mesh(name, self.V, self.F, extra)


# ---------------------------------------------------------------- lit windows from afar
_GLOWS = {'hol_g_shop': None}          # boarded up: its light only shows through the cracks, and those are not in the flat picture
DAY = {'platformer': 0.22, 'open': 0.22}          # lamps behind a window hardly show in full daylight


def glow_of(name):
    """the lit part of a wall model: places, colours, triangles; None when it has none"""
    if name not in _GLOWS:
        from . import assets3d
        n = assets3d.load(name); n = None if n is None else n.find('**/glow'); got = None
        if n is not None and not n.isEmpty():
            P, C, F = [], [], []
            for g in n.node().getGeoms():
                vd = g.getVertexData(); v, c = GeomVertexReader(vd, 'vertex'), GeomVertexReader(vd, 'color') if vd.hasColumn('color') else None; o = len(P)
                for _ in range(vd.getNumRows()):
                    P.append(tuple(v.getData3())); C.append(tuple(c.getData4())[:3] if c else (1.0, 0.7, 0.35))
                t = g.getPrimitive(0).decompose(); F += [tuple(o + t.getVertex(t.getPrimitiveStart(i) + j) for j in range(3)) for i in range(t.getNumPrimitives())]
            got = np.array(P, np.float32), np.array(C, np.float32), np.array(F, np.uint32)
        _GLOWS[name] = got
    return _GLOWS[name]


_PANES = {}


def panes_of(name):
    """the same as glow_of with one flat pane for each window, for walls far away"""
    if name not in _PANES:
        g = glow_of(name)
        if g is not None:
            P, C, T = g; at = np.arange(len(P)); near = {}
            for i, p in enumerate(np.round(P * 200).astype(int)):          # corners that lie on each other belong together
                at[i] = at[near.setdefault(tuple(p), i)]
            for _ in range(24):
                m = at[T].min(1); new = at.copy(); [np.minimum.at(new, T[:, k], m) for k in range(3)]; new = np.minimum(new, new[at])
                if (new == at).all():
                    break
                at = new
            V, K, F = [], [], []
            for r in np.unique(at):
                q = P[at == r]; x0, _, z0 = q.min(0); x1, _, z1 = q.max(0); y = float(q[:, 1].min()); o = len(V)
                if (x1 - x0) * (z1 - z0) > 0.02:
                    V += [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; K += [C[at == r].mean(0) * 0.8] * 4; F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
            g = (np.array(V, np.float32), np.array(K, np.float32), np.array(F, np.uint32)) if V else None
        _PANES[name] = g
    return _PANES[name]


def lamplit(houses, sides_only, names=None, plain=False):
    """the lit windows of these houses as one mesh (rows, triangles), a hand before their walls; names: only these pieces, sides_only: not those of the front"""
    V, F, k = [], [], 0
    for deep in houses:
        for name, X, Y, z, dg, only, kw in deep:
            col = kw.get('glow')
            if col is False or only in ('near', 'close') or sides_only and only != 'side' or names is not None and name not in names:
                continue
            g = (panes_of if plain else glow_of)(name)
            if g is None:
                continue
            P, C, T = g; s = kw.get('s', 1.0); a = math.radians(dg); ca, sa = math.cos(a), math.sin(a); u, v, h = P[:, 0] * s * kw.get('sx', 1.0), np.minimum(P[:, 1], -0.03), P[:, 2] * s * kw.get('sz', 1.0)
            row = np.zeros((len(P), 12), np.float32); q = kw.get('skew') or (0, 0, 0, 0, 0); row[:, 2] = z + h; row[:, 0] = X + u * ca - v * sa + q[0] + q[2] * (row[:, 2] - q[4]); row[:, 1] = Y + u * sa + v * ca + q[1] + q[3] * (row[:, 2] - q[4])
            row[:, 6:9] = C * np.asarray(col if col is not None else (1, 1, 1), np.float32); row[:, 9] = 1.0; V.append(row); F.append(T + k); k += len(P)
    return (np.concatenate(V), np.concatenate(F)) if V else None


def far_lights(node, houses, names, genre, sides_only=False, plain=False):
    """a flat picture of a wall hides the lit windows behind it: hang them before it, as light that is added to the painted glass"""
    got = lamplit(houses, sides_only, names, plain) if look.ACTIVE else None
    if got is not None:
        got[0][:, 9] = DAY.get(genre, 0.55); n = mesh('far-lights', *got); n.reparentTo(node); look.additive(n); n.setTwoSided(True); n.setShader(Shader.make(Shader.SL_GLSL, GLOW_VS, GLOW_FS), 200)


# ---------------------------------------------------------------- the lights of a town
SHAPES = {'tri': [(0, 1), (-0.92, -0.62), (0.92, -0.62)], 'box': [(-0.8, -0.8), (0.8, -0.8), (0.8, 0.8), (-0.8, 0.8)], 'gem': [(0, 1), (-0.72, 0), (0, -1), (0.72, 0)],
          'ring': [(math.cos(i / 12 * math.tau) * 0.9, math.sin(i / 12 * math.tau) * 0.9) for i in range(12)], 'hex': [(math.cos(i / 6 * math.tau) * 0.95, math.sin(i / 6 * math.tau) * 0.95) for i in range(6)]}


class NightLights:
    """collects what glows while a town is built (from a helper thread, in slices), then hangs it up"""

    def __init__(self, city, low):
        self.city, self.low, self.rng = city, low, np.random.default_rng(4242); self.panes, self.neon, self.dark, self.bright, self.beams = Sheets(), Sheets(), Sheets(), Sheets(), Sheets(); self.back = Sheets(); self.glow = Sheets(); self.halos = []; self.floor = []; self.mood = MOODS[city.genre]; self.extra = []

    # ---- walls
    def bay(self, name, place, turn, sx, sz, flat):
        """the windows of one bay: place(u, v, z) gives a point from the bay's own place, turn its angle"""
        slots = GLASS.get(name)
        if slots is None:
            return
        rng = self.rng; a = math.radians(turn); out = (math.sin(a), -math.cos(a), 0.0); along = np.array((math.cos(a), math.sin(a), 0.0)); own = None; v = FLAT_AT if flat else -DEEP[name]
        if rng.random() > 0.75:
            return                                    # nobody home behind this whole bay
        for x0, x1, z0, z1 in slots:
            if rng.random() > LIT / 0.75:
                continue
            if own is None or rng.random() < 0.35:
                own = self.room()
            k = rng.uniform(0.75, 1.25); p = np.array(place(x0 * sx, -v, z0 * sz)); w, h = (x1 - x0) * sx, (z1 - z0) * sz
            self.panes.quad(p, along * w, (0, 0, h), own, out, (w, h, rng.uniform(1, 900), k * 1.5))
            self.bright.quad(p, along * w, (0, 0, h), [c * 0.62 * k for c in own], out)

    def room(self):
        r = self.rng.random()
        for col, share in ROOMS:
            if r < share:
                return col
            r -= share
        return ROOMS[0][0]

    def block(self, x, y, w, d, z0, z1): self.dark.box(x - w / 2, y - d / 2, z0, x + w / 2, y + d / 2, z1, self.mood['dark'])

    def house(self, h, deep, eaves, apex):
        """a timber house for the mirror: a dark block with a roof, and its real windows"""
        w, d = (h['w'], h['d']) if h['face'] in (0, 180) else (h['d'], h['w']); x, y = h['x'], h['y']; self.block(x, y, w, d, 0, eaves); a, b = w / 2 + 0.4, d / 2 + 0.4; o = len(self.dark.V)
        self.dark.V += [(x + u * a, y + v * b, eaves, 0, 0, 1, *self.mood['dark'], 1.0, 0, 0) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.dark.V += [(x + u, y + v, apex, 0, 0, 1, *self.mood['dark'], 1.0, 0, 0) for u, v in (((-a * 0.8, 0), (a * 0.8, 0)) if a > b else ((0, -b * 0.8), (0, b * 0.8)))]; p, q = o + 4, o + 5
        self.dark.F += [(o, o + 1, q), (o, q, p), (o + 2, o + 3, p), (o + 2, p, q), (o + 1, o + 2, q), (o + 3, o, p)] if a > b else [(o, o + 1, p), (o + 1, o + 2, q), (o + 1, q, p), (o + 2, o + 3, q), (o + 3, o, p), (o + 3, p, q)]
        got = lamplit([deep], False)
        if got is not None:
            got[0][:, 6:9] *= 0.8; self.extra.append(got)
        fx, fy = math.sin(math.radians(h['face'])), -math.cos(math.radians(h['face']))
        for name, X, Y, z, dg, only, kw in deep:                      # light falls out of what is lit on the street floor
            if z < 0.5 and dg == h['face'] and kw.get('glow') is not False and glow_of(name) is not None:
                self.glow.pool(X + fx * 1.5, Y + fy * 1.5, 0.17, 2.0, 2.3, WARM, self.mood['spill'] * (0.5 if name.endswith('door') else 1.0), math.radians(dg))

    def lump(self, x, y, r, z0, z1, top=None):
        """something great and round, or with top (a height) a spire, as a dark shape in the mirror"""
        m = 10; o = len(self.dark.V); ring = [(math.cos(i / m * math.tau) * r, math.sin(i / m * math.tau) * r) for i in range(m)]; c = (0, 0, 1, *self.mood['dark'], 1.0, 0, 0)
        self.dark.V += [(x + u, y + v, z, *c) for z in (z0, z1) for u, v in ring] + [(x, y, z1 if top is None else top, *c)]
        self.dark.F += [t for i in range(m) for j in [(i + 1) % m] for t in ((o + i, o + j, o + m + j), (o + i, o + m + j, o + m + i), (o + m + i, o + m + j, o + 2 * m))]

    def shop(self, place, turn, w, h):
        """a lit shop front, for the mirror only: the street has the real one"""
        a = math.radians(turn); p = np.array(place(-w / 2, -0.05, 0.35)); self.bright.quad(p, np.array((math.cos(a), math.sin(a), 0)) * w, (0, 0, h), (0.95, 0.60, 0.26), (math.sin(a), -math.cos(a), 0)); self.glow.pool(*place(0.0, -1.3, 0.17), w * 0.75, 2.6, WARM, self.mood['spill'], a)

    # ---- neon
    def tube(self, pts, o, u, col, r=0.035, close=True):
        """a bent glass tube through pts (across, up) in the upright plane that u runs along"""
        ox, oy, oz = o; ux, uy = u[0], u[1]; nx, ny = uy, -ux; m = len(pts); hot = [min(1.0, c * 0.7 + 0.42) for c in col]; at = lambda a, b, n=0.0: (ox + ux * a + nx * n, oy + uy * a + ny * n, oz + b); N = (nx, ny, 0.0)
        for i in range(m if close else m - 1):
            (a, b), (c, e) = pts[i], pts[(i + 1) % m]; L = max(math.hypot(c - a, e - b), 1e-6); da, db = (c - a) / L, (e - b) / L; sa, sb = -db * r, da * r; a0, b0, w = a - da * r, b - db * r, L + 2 * r; run = (ux * da * w, uy * da * w, db * w)
            self.neon.quad(at(a0 - sa, b0 - sb), run, (2 * ux * sa, 2 * uy * sa, 2 * sb), col, N); self.neon.quad(at(a0, b0, -r), run, (2 * nx * r, 2 * ny * r, 0.0), col, N)
            for f in (-1, 1):
                self.neon.quad(at(a0 - sa * 0.4, b0 - sb * 0.4, r * 1.05 * f), run, (0.8 * ux * sa, 0.8 * uy * sa, 0.8 * sb), hot, N)
            self.bright.quad(at(a0 - sa * 2.6, b0 - sb * 2.6), run, (5.2 * ux * sa, 5.2 * uy * sa, 5.2 * sb), col, N)

    def blade(self, x, y, z, turn, h, col, seed):
        """an upright sign that stands out from a wall, with a column of the city's puzzle shapes on both sides; turn is the wall's own"""
        a = math.radians(turn); out = np.array((math.sin(a), -math.cos(a), 0.0)); side = np.array((math.cos(a), math.sin(a), 0.0)); w = 0.95; o = np.array((x, y, z)) + out * (0.25 + w / 2); b = self.back; t = 0.09
        for s in (-1, 1):
            b.quad(o - out * w / 2 * s + side * t * s, out * w * s, (0, 0, h), (0.030, 0.034, 0.062)); self.tube([(-w / 2 + 0.07, 0.07), (w / 2 - 0.07, 0.07), (w / 2 - 0.07, h - 0.07), (-w / 2 + 0.07, h - 0.07)], o + side * (t + 0.05) * s, out, col, 0.024)
        for q in (-w / 2, w / 2):
            b.quad(o + out * q - side * t, side * 2 * t, (0, 0, h), (0.06, 0.065, 0.10))
        for q in (0.0, h):
            b.quad(o - out * w / 2 - side * t + (0, 0, q), out * w, side * 2 * t, (0.06, 0.065, 0.10))
        for q in (0.5, h - 0.5):
            b.quad(o - out * (w / 2 + 0.3) - side * 0.03 + (0, 0, q), out * 0.3, (0, 0, 0.07), (0.06, 0.065, 0.10))
        self.glow.pool(o[0] + out[0] * 0.9, o[1] + out[1] * 0.9, 0.17, 3.2, 3.2, col, 0.17)
        for q in np.arange(0.6, h, 1.5):
            self.halos.append(((o[0], o[1], z + q), 1.9, (*(c * 0.30 for c in col), 1)))
        names = list(SHAPES); m = max(2, int((h - 0.4) / 0.92)); rng = np.random.default_rng(seed); order = [names[int(i)] for i in rng.permutation(len(names))]
        for i in range(m):
            zz = 0.2 + (i + 0.5) * (h - 0.4) / m; c = NEON[int(rng.integers(len(NEON)))] if i % 2 else col
            for s in (-1, 1):
                self.tube([(p * 0.29 * s, zz + r * 0.31) for p, r in SHAPES[order[i % len(order)]]], o + side * (t + 0.05) * s, out, c, 0.028)

    # ---- light in the air
    def beam(self, x, y, z, r, col, k):
        """the cone of light under a lamp"""
        m = 14 if self.low else 20; o = len(self.beams.V); tilt = r / z
        for i in range(m + 1):
            a = i / m * math.tau; c, s = math.cos(a), math.sin(a)
            for q, f, b in ((0.10, 0.0, 1.0), (0.10 + (r - 0.10) * 0.45, 0.45, 0.40), (r, 1.0, 0.0)):
                self.beams.V.append((x + c * q, y + s * q, z * (1 - f) + 0.06, c, s, tilt, *col, b * k, 0, 0))
        for i in range(m):
            for j in range(2):
                p = o + 3 * i + j; self.beams.F += [(p, p + 1, p + 4), (p, p + 4, p + 3)]

    # ---- hanging it all up
    def dusk(self, r=250.0):
        """the glow of a big city on the haze round it: violet low down, blue higher up; its towers stand out against it"""
        c = self.city; m = 48; o = len(self.glow.V); x, y = 0.0, c.y0 + c.D / 2
        for i in range(m + 1):
            a = i / m * math.tau; k = 0.85 + 0.25 * math.sin(a * 3 + 1.0) * math.sin(a * 2)
            for z, col, f in self.mood['dusk']:
                self.glow.V.append((x + math.cos(a) * r, y + math.sin(a) * r, z, 0, 0, 1, *col, f * k, 0, 0))
        self.glow.F += [t for i in range(m) for j in range(3) for p in (o + 4 * i + j,) for t in ((p, p + 1, p + 5), (p, p + 5, p + 4))]

    def hang(self, lamps, spot):
        c = self.city; M = self.mood; r, col, k = M['beam']; lamp_col = M['lamp']
        for x, y, z, big in lamps:
            if 3.5 < z < 5.0 and big < 2.0:
                self.beam(x, y, z, r, col, k)
        if M['dusk']:
            self.dusk()
        if M['disc']:                                  # the moon or the low sun, so that it lies on the wet stones too
            q = np.array(c.sun_at, float); w = np.cross(q, (0, 0, 1.0)); w /= np.linalg.norm(w); v = np.cross(w, q); v /= np.linalg.norm(v); R, col = M['disc']; o = len(self.bright.V); at = q + (0.0, c.y0 + c.D / 2, 0.0)
            self.bright.V += [(*at, 0, 0, 1, *col, 0.0, 0, 0)] + [(*(at + (w * math.cos(i / 16 * math.tau) + v * math.sin(i / 16 * math.tau)) * R), 0, 0, 1, *col, 0.0, 0, 0) for i in range(16)]; self.bright.F += [(o, o + 1 + i, o + 1 + (i + 1) % 16) for i in range(16)]
        breathe()
        if self.panes.V:
            n = self.panes.node('windows', 'room'); n.reparentTo(c.node); look.unlit(n); n.setShader(Shader.make(Shader.SL_GLSL, PANE_VS, PANE_FS), 200)
        breathe(); n = self.glow.node('glow'); n.reparentTo(c.node); look.additive(n); n.setTwoSided(True); n.setShader(Shader.make(Shader.SL_GLSL, GLOW_VS, GLOW_FS), 200)
        if self.halos:
            look.halos(self.halos, spot).reparentTo(c.node)
        if self.back.V:
            n = self.back.node('sign-backs'); n.reparentTo(c.node); look.unlit(n); n.setTwoSided(True)
        if self.neon.V:
            n = self.neon.node('neon'); n.reparentTo(c.node); look.unlit(n); n.setTwoSided(True)
        for x, y, z, r in lamps:
            s = 0.10 + 0.10 * r; self.bright.box(x - s, y - s, z - s, x + s, y + s, z + s, lamp_col)
        if self.beams.V:
            n = self.beams.node('beams'); n.reparentTo(c.node); look.additive(n); n.setTwoSided(True); n.setShader(Shader.make(Shader.SL_GLSL, BEAM_VS, BEAM_FS), 200)
        breathe(); self.stand = NodePath('mirror-town'); one = Sheets(); one.V = self.dark.V + self.bright.V; k = len(self.dark.V); one.F = self.dark.F + [tuple(i + k for i in f) for f in self.bright.F]
        if self.extra:
            V, F = [np.asarray(one.V, np.float32)], [np.asarray(one.F, np.uint32)]; k = len(one.V)
            for v, f in self.extra:
                V.append(v); F.append(f + k); k += len(v)
            one.V, one.F = np.concatenate(V), np.concatenate(F)
        n = one.node('stand-in'); n.reparentTo(self.stand); n.setTwoSided(True); n.setShader(Shader.make(Shader.SL_GLSL, FLAT_VS, FLAT_FS)); n.setShaderInput('air', Vec3(*M['air']))
        if c.big is not None:
            melt.split(n, 60.0)
        breathe()
        for n in c.node.findAllMatches('body-*kground*'):
            n.setShader(wet_shader(self.low), 5); n.setShaderInput('wetK', Vec3(*M['wet'])); self.floor.append(n)
        root = c.node; root.setShaderInput('mirRes', Vec3(1, 1, 0)); root.setShaderInput('mirAt', Vec3(0)); root.setShaderInput('mirTex', _black()); self.panes = self.neon = self.dark = self.bright = self.beams = self.back = self.glow = self.halos = self.extra = None

    def update(self):
        """called every picture while you are in the hall or its town"""
        g = self.city.g; m = getattr(g, 'mirror', None)
        if m is None:
            m = g.mirror = Mirror(g)
        m.show(self)


FLAT_AT = -0.02                                                           # a far wall is a flat picture: the light lies just before it
DEEP = {'u_grid': -0.07, 'u_fins': -0.07, 'u_bands': -0.12, 'u_solid': -0.09, 'u_line': -0.07}          # how far behind the wall's face the glass is (minus: inwards)
_BLACK = None


def _black():
    global _BLACK
    if _BLACK is None:
        _BLACK = Texture('no-mirror'); _BLACK.setup2dTexture(1, 1, Texture.T_unsigned_byte, Texture.F_rgb); _BLACK.setRamImage(b'\0\0\0')
    return _BLACK


class Mirror:
    """the camera under the street. One for the whole game; it sleeps when no wet town is near"""
    def __init__(self, g):
        self.g, self.town, self.seen, self.ok, self.buf = g, None, -9, False, None; low = g.save.get('quality') == 'low'; w, h = (480, 270) if low else (800, 450)
        self.tex = Texture('mirror'); fb = FrameBufferProperties(); fb.setRgbColor(True); fb.setRgbaBits(8, 8, 8, 0); fb.setDepthBits(24); b = g.win.makeTextureBuffer('mirror', w, h, self.tex, False, fb)
        if b is None:
            return
        self.buf = b; b.setSort(-20); b.setClearColor(Vec4(0, 0, 0, 1)); self.tex.setWrapU(SamplerState.WM_clamp); self.tex.setWrapV(SamplerState.WM_mirror); self.tex.setMinfilter(SamplerState.FT_linear); self.lens = PerspectiveLens(); self.cam = NodePath(Camera('mirror', self.lens)); dr = b.makeDisplayRegion(); dr.setCamera(self.cam); self.ok = True
        g.taskMgr.add(self.tick, 'mirror', sort=48)

    def show(self, town):
        """this town is in sight"""
        self.seen = self.g.clock.getFrameCount()
        if not self.ok or town is self.town:
            return
        self.town = town; self.buf.setClearColor(Vec4(*town.mood['air'], 1)); self.cam.reparentTo(town.stand); town.city.node.setShaderInput('mirTex', self.tex); self.buf.setActive(True); self.place()

    def place(self):
        g, c = self.g, self.town.city
        if c.node is None or c.node.isEmpty():
            self.rest(); return
        lens = g.camLens; self.lens.setFov(lens.getFov()); self.lens.setNearFar(0.1, 420); self.cam.setMat(g.cam.getMat(c.node) * Plane(Vec3(0, 0, 1), Point3(0, 0, 0.02)).getReflectionMat())
        post = getattr(g, 'post', None); t = post.scene if post is not None else None; w, h = (t.getXSize(), t.getYSize()) if t is not None and t.getXSize() > 1 else (g.win.getXSize(), g.win.getYSize())
        now = (w, h, tuple(c.node.getPos(g.render)))
        if now != getattr(self, 'was', None):
            self.was = now; c.node.setShaderInput('mirRes', Vec3(w, h, 1.0)); c.node.setShaderInput('mirAt', Vec3(*now[2]))

    def rest(self):
        self.town = None; self.was = None; self.cam.detachNode(); self.buf.setActive(False)

    def tick(self, task):
        if self.town is not None:
            if self.g.clock.getFrameCount() - self.seen > 3:
                self.rest()
            else:
                self.place()
        return task.cont
