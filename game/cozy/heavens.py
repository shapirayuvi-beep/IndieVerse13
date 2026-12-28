"""What fills the sky, stage R10: the living face of the sun, the rock belt with what got lost in it, stones in the rings, dust you fly through in open space,
the weather of each world and the paper lanterns that hang over its night side. Everything here is moved by the graphics card; Python only passes a few numbers."""
import math
import functools
import numpy as np
from panda3d.core import (CardMaker, ColorBlendAttrib, Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter, LODNode, NodePath,
                          OmniBoundingVolume, SamplerState, Shader, Texture, TransparencyAttrib, Vec3, Vec4)
from . import assets3d, geo, look, melt


# ------------------------------------------------------------------ one picture of noise for all of it
@functools.lru_cache(maxsize=1)
def noise_texture(n=512):
    """soft layered noise that repeats without a seam: red like fbm over 16 lumps, green finer, blue ridges, alpha single grains.
    Looking it up costs the card far less than working it out for every dot of the sky"""
    rng = np.random.default_rng(31)

    def layer(cells):
        g = rng.random((cells, cells)).astype(np.float32); u = np.arange(n, dtype=np.float32) * cells / n; i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
        a = g[i][:, i] * (1 - f)[None] + g[i][:, j] * f[None]; b = g[j][:, i] * (1 - f)[None] + g[j][:, j] * f[None]
        return a * (1 - f)[:, None] + b * f[:, None]
    L = [layer(16 << k) for k in range(5)]
    red = sum(a * 0.5 ** (k + 1) for k, a in enumerate(L)); green = sum(layer(32 << k) * 0.5 ** (k + 1) for k in range(4)) / 0.9375
    blue = sum((1 - np.abs(layer(16 << k) * 2 - 1)) * 0.5 ** (k + 1) for k in range(4)) / 0.9375
    img = (np.clip(np.stack([blue, green, red, rng.random((n, n)).astype(np.float32)], 2), 0, 1) * 255).astype(np.uint8)          # blue first: that is how Panda keeps it
    t = Texture('sky-noise'); t.setup2dTexture(n, n, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes()); t.setWrapU(SamplerState.WM_repeat); t.setWrapV(SamplerState.WM_repeat)
    t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear); return t


# ------------------------------------------------------------------ the sun
SUN_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix, p3d_ModelMatrix; in vec4 p3d_Vertex; in vec3 p3d_Normal; out vec3 n; out vec3 w;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; n = p3d_Normal; w = (p3d_ModelMatrix * p3d_Vertex).xyz; }"""
SUN_FS = """#version 150
uniform sampler2D noise; uniform vec3 camPos; uniform float osg_FrameTime; uniform float haze; in vec3 n; in vec3 w; out vec4 o;
vec3 tri(vec3 p, vec3 b){ return texture(noise, p.yz).rgb * b.x + texture(noise, p.zx).rgb * b.y + texture(noise, p.xy).rgb * b.z; }
void main(){
  vec3 d = normalize(n), b = abs(d); b = b * b * b; b /= b.x + b.y + b.z; float t = osg_FrameTime;
  vec3 slow = tri(d * 0.085 + vec3(t * 0.00035, 0.0, t * 0.0002), b);                                        // great slow streams push the small ones about
  vec3 q = d * 0.30 + (slow - 0.5) * 0.10;
  float cells = tri(q + vec3(0.0, t * 0.0011, 0.0), b).b * 0.55 + tri(q * 2.3 - vec3(t * 0.0017, 0.0, 0.0), b).b * 0.45;
  float spot = smoothstep(0.60, 0.70, slow.r) * smoothstep(0.35, 0.6, tri(d * 0.2, b).g);
  float mu = max(dot(d, normalize(camPos - w)), 0.0), rim = pow(1.0 - mu, 3.0);                               // the edge is cooler and redder
  float heat = clamp(0.30 + 0.95 * smoothstep(0.30, 0.86, cells) - 0.62 * spot, 0.0, 1.2);
  vec3 c = mix(vec3(0.86, 0.24, 0.05), vec3(1.0, 0.56, 0.14), smoothstep(0.0, 0.5, heat)); c = mix(c, vec3(1.0, 0.88, 0.56), smoothstep(0.45, 1.1, heat));
  c = c * (0.55 + 0.42 * mu) + vec3(1.0, 0.42, 0.12) * rim * 0.45; o = vec4(mix(c, vec3(1.25, 1.12, 0.90) + c * 0.12, haze), 1.0);          // through the air of a world by day it is only a white glare
}"""
CORONA_VS = """#version 150
uniform mat4 p3d_ModelViewMatrix, p3d_ProjectionMatrix; in vec4 p3d_Vertex; out vec2 q;
void main(){ q = p3d_Vertex.xz; vec4 v = p3d_ModelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0); v.xy += q * 230.0; gl_Position = p3d_ProjectionMatrix * v; }"""
CORONA_FS = """#version 150
uniform sampler2D noise; uniform float osg_FrameTime; in vec2 q; out vec4 o;
void main(){
  float r = length(q) * 230.0 / 42.0; if (r > 5.4) discard; float a = atan(q.y, q.x) / 6.2831853, t = osg_FrameTime;
  float fade = smoothstep(5.4, 1.0, r); fade *= fade * fade;
  float ray = textureLod(noise, vec2(a, 0.13 + t * 0.0007), 2.0).r * 0.6 + textureLod(noise, vec2(a * 3.0 + 0.3, 0.61 - t * 0.0009), 1.0).r * 0.4;       // a repeats once round, so there is no seam
  float veil = fade * (0.20 + 0.62 * smoothstep(0.38, 0.72, ray));
  float reach = 1.0 + 0.30 * smoothstep(0.50, 0.75, textureLod(noise, vec2(a, 0.37 + t * 0.0012), 1.5).r);                                                       // tongues of fire that rise and sink in a minute
  float flare = smoothstep(reach + 0.06, 0.98, r) * smoothstep(0.95, 1.02, r) * smoothstep(0.28, 0.80, textureLod(noise, vec2(a * 3.0, r * 0.10 - t * 0.003), 2.5).r);
  vec3 c = mix(vec3(1.0, 0.52, 0.20), vec3(1.0, 0.80, 0.52), smoothstep(3.0, 1.0, r)) * veil * 0.46 + vec3(1.0, 0.40, 0.10) * flare * 0.9;
  o = vec4(c, 1.0);
}"""


def _adding(n, order):
    n.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_one, ColorBlendAttrib.O_one)); n.setDepthWrite(False); n.setLightOff(1); n.setFogOff(1); n.setBin('fixed', order); n.hide(look.SHADOW_MASK)


def sun(root, ball):
    """a slow boiling face for the ball of the sun, and its corona"""
    ball.setShader(Shader.make(Shader.SL_GLSL, SUN_VS, SUN_FS), 20); ball.setShaderInput('noise', noise_texture()); ball.setShaderInput('camPos', Vec3(0, -500, 0)); ball.setShaderInput('haze', 0.0)
    cm = CardMaker('corona'); cm.setFrame(-1, 1, -1, 1); c = root.attachNewNode(cm.generate()); _adding(c, 6); c.node().setBounds(OmniBoundingVolume()); c.node().setFinal(True)
    c.setShader(Shader.make(Shader.SL_GLSL, CORONA_VS, CORONA_FS), 20); c.setShaderInput('noise', noise_texture()); return c


# ------------------------------------------------------------------ the rock belt
RADIUS, SECTORS = 760.0, 24
FOUND = {'belt_wreck': ((0.62, -9.0, 7.0, 2.1), (3.71, 16.0, -5.0, 1.7)), 'belt_buoy': ((0.71, -15.0, 11.0, 2.2), (2.15, -4.0, 9.0, 2.2), (5.05, 6.0, -8.0, 2.2)), 'belt_home': ((4.52, -14.0, 6.0, 2.4),)}         # where: angle, metres outward, metres up, size


def _turn(rng):
    q = rng.normal(size=4); q /= np.linalg.norm(q); w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _joined(parent, names, spots, steps, name):
    """rocks as one mesh for each distance. spots: (which, place, turn, size, tint); steps: (which mesh of the models, up to how many metres)"""
    lod = LODNode('lod'); ln = parent.attachNewNode(lod); mid = sum((Vec3(*s[1]) for s in spots), Vec3(0)) / len(spots); lod.setCenter(mid); near = 0.0
    for step, far in steps:
        pieces = []; src = None
        for k, at, M, size, tint in spots:
            c = assets3d.load(names[k]).find('lod').getChild(step).find('**/+GeomNode'); src = src or c; h = NodePath('h'); h.setMat(geo_mat(M * size, at)); pieces.append((c.node(), h.getMat(), tint))
        g = ln.attachNewNode(f'lod{step}'); gn, top = melt.join(pieces, f'{name}{step}'); melt.dressed(src, gn, g, top); lod.addSwitch(far, near); near = far
    return ln


def geo_mat(M, at):
    from panda3d.core import LMatrix4f
    m = LMatrix4f(); [m.setCell(c, r, float(M[r, c])) for r in range(3) for c in range(3)]; m.setRow(3, Vec3(*[float(v) for v in at])); return m


ROCKS = ('belt_a', 'belt_b', 'belt_c', 'belt_d', 'belt_e')


def belt(root):
    """the belt from the Blender rocks, or None when they are not there. Same places round the sun as the plain belt it replaces"""
    if not (assets3d.on() and look.ACTIVE and all(assets3d.load(n) is not None for n in ROCKS)):
        return None
    rng = np.random.default_rng(99); n = root.attachNewNode('belt'); n.hide(look.SHADOW_MASK); lots = [[] for _ in range(SECTORS)]
    for i in range(620):
        a = rng.uniform(0, math.tau); r = RADIUS + rng.normal(0, 28); size = rng.uniform(0.9, 4.2) * (1 if rng.random() > 0.05 else 2.4); warm = rng.uniform(0.82, 1.25)
        lots[int(a / math.tau * SECTORS) % SECTORS].append((int(rng.integers(5)), (math.cos(a) * r, math.sin(a) * r, rng.normal(0, 9)), _turn(rng), size, (warm, warm * rng.uniform(0.93, 1.0), warm * rng.uniform(0.86, 1.02))))
    for i, spots in enumerate(lots):
        _joined(n, ROCKS, spots, ((0, 115.0), (1, 270.0), (2, 100000.0)), f'belt{i}-')
    for name, places in FOUND.items():
        if assets3d.load(name) is None:
            continue
        for a, out, up, size in places:
            o = np.array([math.cos(a), math.sin(a), 0.0]); M = np.column_stack([np.cross(o, (0, 0, 1.0)), o, (0, 0, 1.0)]); lean = 0.0 if name != 'belt_wreck' else 0.5
            M = M @ np.array([[math.cos(lean), 0, math.sin(lean)], [0, 1, 0], [-math.sin(lean), 0, math.cos(lean)]])          # doors and engine bells look toward the sun and the worlds
            assets3d.place(n, name, o * (RADIUS + out) + np.array([0, 0, up]), M, size)
    return n


# ------------------------------------------------------------------ the rings, close by
def ring_rocks(holder, R, seed):
    """stones that ride in the bright ring; from afar the painted bands are enough"""
    if not (assets3d.on() and look.ACTIVE) or assets3d.load('belt_a') is None:
        return
    rng = np.random.default_rng(seed)
    for part in range(8):
        spots = []
        for _ in range(46):
            a = (part + rng.random()) * math.tau / 8; r = R * rng.uniform(1.85, 2.8); size = 0.10 + 0.75 * rng.random() ** 4; c = rng.uniform(0.95, 1.5)
            spots.append((int(rng.integers(5)), (math.cos(a) * r, math.sin(a) * r, rng.normal(0, 0.35)), _turn(rng), size, (c, c, c * 1.04)))
        _joined(holder, ROCKS, spots, ((1, 45.0), (2, 150.0)), f'ring{part}-')


# ------------------------------------------------------------------ dust in space and weather on the ground: a box of specks that goes along with the eye
AIR_VS = """#version 150
uniform mat4 p3d_ViewMatrix, p3d_ProjectionMatrix; uniform vec3 eye; uniform vec3 moved; uniform vec4 box; uniform vec4 shape; uniform vec3 upv; uniform float osg_FrameTime;
// box: metres across, size of a speck, how much it sways, how it fades; shape: length against width, falls along upv (1) or turns to the eye (0), spin, least size on the screen
in vec4 p3d_Vertex; in vec2 p3d_MultiTexCoord0; out vec2 uv; out float a; out float pick;
void main(){
  float L = box.x, id = p3d_Vertex.x * 91.7 + p3d_Vertex.y * 37.3, t = osg_FrameTime;
  vec3 sway = vec3(sin(t * 0.7 + id), cos(t * 0.55 + id * 1.7), sin(t * 0.43 + id * 2.3)) * box.z;
  vec3 p = mod(p3d_Vertex.xyz * L + moved + sway - eye, L) - 0.5 * L; float r = length(p);
  vec4 v = p3d_ViewMatrix * vec4(p + eye, 1.0); vec2 c = p3d_MultiTexCoord0 - 0.5; pick = fract(id * 0.137);
  float s = max(box.y * (0.6 + 0.8 * fract(id * 0.317)), shape.w * -v.z); float an = shape.z * (t * (0.6 + pick) + id); vec2 k = vec2(cos(an), sin(an));
  vec2 side = shape.z > 0.0 ? vec2(c.x * k.x - c.y * k.y * (0.35 + 0.65 * abs(k.x)), c.x * k.y + c.y * k.x) : c;
  vec3 fall = mat3(p3d_ViewMatrix) * upv; vec2 f = normalize(fall.xy + vec2(1e-4));
  v.xy += shape.y > 0.5 ? (f * c.y * shape.x + vec2(f.y, -f.x) * c.x) * s : side * s;
  a = smoothstep(0.5 * L, 0.5 * L * box.w, r) * smoothstep(0.25, 1.4, -v.z); uv = p3d_MultiTexCoord0; gl_Position = p3d_ProjectionMatrix * v;
}"""
AIR_FS = """#version 150
uniform vec4 tint; uniform vec4 tint2; uniform float soft; uniform float light; in vec2 uv; in float a; in float pick; out vec4 o;
void main(){
  vec2 q = uv * 2.0 - 1.0; float m = soft > 1.5 ? smoothstep(1.0, 0.72, length(vec2(q.x / max(0.08, 0.62 * sqrt(max(0.0, 1.0 - q.y * q.y)) * (1.0 - 0.35 * q.y)), q.y)))        // a petal or a leaf
                                              : soft > 0.5 ? pow(max(0.0, 1.0 - length(q)), 1.6) : (1.0 - abs(q.x)) * (1.0 - q.y * q.y);                                            // a glowing speck, a drop
  vec4 c = mix(tint, tint2, step(0.5, pick)); float k = m * a * c.a * light; if (k < 0.004) discard;
  o = vec4(c.rgb * (soft > 1.5 ? 0.75 + 0.25 * light : 1.0), k);
}"""


def _specks(n, seed):
    rng = np.random.default_rng(seed); vd = GeomVertexData('air', GeomVertexFormat.getV3t2(), Geom.UH_static); vd.setNumRows(4 * n); vw, tw = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'texcoord'); tr = GeomTriangles(Geom.UH_static)
    for i, p in enumerate(rng.random((n, 3))):
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            vw.addData3(*[float(x) for x in p]); tw.addData2(u, v)
        tr.addVertices(4 * i, 4 * i + 1, 4 * i + 2); tr.addVertices(4 * i, 4 * i + 2, 4 * i + 3)
    g = Geom(vd); g.addPrimitive(tr); gn = GeomNode('air'); gn.addGeom(g); gn.setBounds(OmniBoundingVolume()); gn.setFinal(True); return gn


# specks, box, size, sway, fade | length, falling, spin, least size | speed down, wind | colours | kind (0 drop, 1 glow, 2 petal), shines by itself, on the day side only
WEATHER = {
    'space':      (420, 90.0, 0.10, 0.0, 0.55, 1.0, 0, 0.0, 0.0011, 0.0, 0.0, (0.72, 0.78, 1.0, 0.55), (1.0, 0.86, 0.68, 0.45), 1, 1),
    'hearth':     (150, 26.0, 0.07, 0.9, 0.45, 1.0, 0, 0.0, 0.0016, -0.05, 0.35, (1.0, 0.93, 0.66, 0.55), (1.0, 0.98, 0.86, 0.45), 1, 0),        # pollen
    'lumen':      (150, 28.0, 0.07, 0.8, 0.45, 1.0, 0, 0.0, 0.0016, -0.10, 0.10, (0.72, 0.62, 1.0, 0.75), (0.55, 0.86, 1.0, 0.65), 1, 1),        # glints from the crystals
    'bazaar':     (190, 26.0, 0.10, 0.4, 0.45, 1.0, 0, 0.0, 0.0014, 0.05, 1.60, (1.0, 0.82, 0.55, 0.40), (0.96, 0.74, 0.46, 0.34), 1, 0),        # sand on the wind
    'ironpeak':   (120, 26.0, 0.06, 1.1, 0.45, 1.0, 0, 0.0, 0.0016, -0.70, 0.50, (1.0, 0.52, 0.18, 0.85), (1.0, 0.34, 0.12, 0.75), 1, 1),        # embers of the forges
    'hollowmoon': (420, 20.0, 0.022, 0.0, 0.40, 26.0, 1, 0.0, 0.0012, 7.50, 0.70, (0.62, 0.78, 0.76, 0.34), (0.70, 0.84, 0.82, 0.26), 0, 1),      # thin rain
    'bloomfall':  (130, 26.0, 0.15, 0.9, 0.50, 1.0, 0, 1.0, 0.0, 0.55, 0.60, (0.98, 0.70, 0.80, 0.95), (1.0, 0.86, 0.90, 0.95), 2, 0),          # petals
    'kettle':     (90, 26.0, 0.19, 1.0, 0.50, 1.0, 0, 0.9, 0.0, 0.70, 0.80, (0.86, 0.44, 0.14, 0.95), (0.92, 0.68, 0.24, 0.95), 2, 0),          # leaves
    'tessera':    (120, 28.0, 0.07, 0.7, 0.45, 1.0, 0, 0.0, 0.0016, -0.15, 0.10, (0.60, 1.0, 0.92, 0.65), (0.90, 1.0, 0.80, 0.50), 1, 1),        # motes of cold light
    'skyhop':     (90, 28.0, 0.14, 1.2, 0.50, 1.0, 0, 0.7, 0.0, 0.25, 1.10, (1.0, 1.0, 1.0, 0.85), (0.90, 0.95, 1.0, 0.80), 2, 0),              # down from the birds
}


class Air:
    """the specks round the eye: one mesh for space or for the world you are on, changed when you go from one to the other"""

    def __init__(self, base):
        self.base, self.nodes, self.now, self.k = base, {}, None, 0.0; self.moved = Vec3(0); self.last = None
        self.shader = Shader.make(Shader.SL_GLSL, AIR_VS, AIR_FS)

    def _make(self, key):
        n, L, size, sway, fade, long, falls, spin, least, down, wind, c1, c2, kind, own = WEATHER[key]
        q = self.base.render.attachNewNode(_specks(n, len(key))); q.setTransparency(TransparencyAttrib.M_alpha); q.setDepthWrite(False); q.setBin('fixed', 18); q.hide(look.SHADOW_MASK); q.setLightOff(1); q.setFogOff(1); q.setShader(self.shader, 200)
        if kind == 1:
            q.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_incoming_alpha, ColorBlendAttrib.O_one))
        for k, v in dict(box=Vec4(L, size, sway, fade), shape=Vec4(long, falls, spin, least), tint=Vec4(*c1), tint2=Vec4(*c2), soft=float(kind), light=0.0, upv=Vec3(0, 0, 1), eye=Vec3(0), moved=Vec3(0)).items():
            q.setShaderInput(k, v)
        return q

    def tick(self, dt, eye, planet, day, on):
        """planet: the world whose air the eye is in, or None in space; day 0..1; on: is this a moment for it at all"""
        key = (planet.id if planet is not None else 'space') if on else None
        if key not in WEATHER:
            key = None
        if key != self.now:                                 # the old one fades before the new one comes
            self.k = max(0.0, self.k - dt * 1.6)
            if self.k <= 0.0 or self.now is None:
                if self.now in self.nodes:
                    self.nodes[self.now].stash()
                self.now = key; self.k = 0.0; self.moved = Vec3(0)
                if key is not None:
                    if key not in self.nodes:
                        self.nodes[key] = self._make(key)
                    self.nodes[key].unstash()
        else:
            self.k = min(1.0, self.k + dt * 0.8)
        if self.now is None:
            return
        n = self.nodes[self.now]; W = WEATHER[self.now]; L = W[1]
        if planet is not None and self.now == planet.id:
            up = eye - planet.center; up.normalize(); side = up.cross(Vec3(0.31, 0.24, 0.92)); side.normalize()
            self.moved += (side * W[10] - up * W[9]) * dt; self.moved = Vec3(*[v % L for v in self.moved]); n.setShaderInput('upv', up); n.setShaderInput('moved', self.moved)
        n.setShaderInput('eye', eye); n.setShaderInput('light', self.k * (1.0 if W[14] else 0.12 + 0.88 * day))


# ------------------------------------------------------------------ paper lanterns over the night side
LAMP_VS = """#version 150
uniform mat4 p3d_ModelViewMatrix, p3d_ProjectionMatrix; uniform float osg_FrameTime; in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec4 p3d_Color; in vec2 p3d_MultiTexCoord0; out vec2 uv; out vec4 col; out float body;
void main(){
  float id = p3d_Color.a * 40.0; vec4 v = p3d_ModelViewMatrix * vec4(p3d_Vertex.xyz + p3d_Normal * 0.35 * sin(osg_FrameTime * 0.4 + id), 1.0); uv = p3d_MultiTexCoord0 * 2.0 - 1.0;
  body = smoothstep(90.0, 25.0, -v.z); v.xy += uv * max(0.95, -v.z * 0.0052); gl_Position = p3d_ProjectionMatrix * v; col = p3d_Color;
}"""
LAMP_FS = """#version 150
in vec2 uv; in vec4 col; in float body; out vec4 o;
void main(){                                                           // near by a round paper lamp with ribs, from afar a warm point
  float r = length(uv), glow = pow(max(0.0, 1.0 - r), 2.2) * 0.75; vec2 p = uv / vec2(0.34, 0.30); float q = length(p), lamp = smoothstep(1.0, 0.94, q);
  float rib = 0.80 + 0.20 * smoothstep(0.05, 0.22, abs(fract(p.y * 3.0 + 0.5) - 0.5)); vec3 paper = mix(col.rgb, vec3(1.0, 0.90, 0.66), 0.65 * (1.0 - q * q)) * rib * (0.75 + 0.25 * p.y * -1.0);
  o = vec4(mix(col.rgb * col.rgb * glow, paper * 1.05, lamp * body), lamp * body);
}"""
LAMP_COL = {'hollowmoon': ((0.62, 1.0, 0.72), (1.0, 0.70, 0.36)), 'lumen': ((0.80, 0.62, 1.0), (1.0, 0.76, 0.5)), 'tessera': ((0.55, 0.95, 0.9), (1.0, 0.8, 0.5))}


def lanterns(p, n=26):
    """little lamps in groups over the dark side of a world, a few metres up, so a village can be seen from the ship at night"""
    rng = np.random.default_rng(sum(map(ord, p.id))); s = -np.array([*p.center], float); s /= np.linalg.norm(s); vd = GeomVertexData('lanterns', GeomVertexFormat.getV3n3c4t2(), Geom.UH_static)
    vw, nw, cw, tw = (GeomVertexWriter(vd, k) for k in ('vertex', 'normal', 'color', 'texcoord')); tr = GeomTriangles(Geom.UH_static); cols = LAMP_COL.get(p.id, ((1.0, 0.66, 0.32), (1.0, 0.80, 0.50))); groups = []
    while len(groups) < 5:
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        if -0.95 < d @ s < -0.35 and all(d @ g < 0.75 for g in groups) and d @ np.asarray(p.pad_dir, float) < 0.8:
            groups.append(d)
    for i in range(n):
        d = groups[i % 5] + rng.normal(size=3) * 0.11; d /= np.linalg.norm(d); at = d * (max(p.terrain.height(d), p.sea or 0.0) + rng.uniform(3.2, 7.5)); c = cols[int(rng.random() < 0.3)]
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            vw.addData3(*[float(x) for x in at]); nw.addData3(*[float(x) for x in d]); cw.addData4(*c, i / n); tw.addData2(u, v)
        tr.addVertices(4 * i, 4 * i + 1, 4 * i + 2); tr.addVertices(4 * i, 4 * i + 2, 4 * i + 3)
    g = Geom(vd); g.addPrimitive(tr); gn = GeomNode('lanterns'); gn.addGeom(g); q = p.node.attachNewNode(gn); q.setDepthWrite(False); q.setLightOff(1); q.setFogOff(1); q.setBin('fixed', 17); q.hide(look.SHADOW_MASK)
    q.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_one, ColorBlendAttrib.O_one_minus_incoming_alpha)); q.setShader(Shader.make(Shader.SL_GLSL, LAMP_VS, LAMP_FS), 200); return q
