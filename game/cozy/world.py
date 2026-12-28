"""Builds the little solar system: sun, sky, planets with villages, and everything you can walk up to."""
import functools
import math
import os
import time
import numpy as np
from panda3d.core import (NodePath, Vec3, Point3, Vec4, Shader, Texture, PNMImage, CardMaker, TextNode, PointLight,
                          ColorBlendAttrib, TransparencyAttrib, TransformState, SamplerState, LColor)
from . import geo, models, look, organic, signature, lumen, bazaar, fourworlds, homestead, space, heavens
from . import assets3d, hearth_art, lumen_art, melt, worlds_art
from .kit import Kit
from direct.interval.IntervalGlobal import LerpFunc, LerpHprInterval, LerpPosInterval, Sequence
from .geo import Terrain, Builder, basis_from_up, box, octa
from .data import PLANETS, GAMES, GAME, SHOP_STALLS, DEV_TOOLS, c as hexc

SUN_POS = Point3(0, 0, 0)

RING_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex; in vec2 p3d_MultiTexCoord0;
out vec3 wpos; out vec2 uv; out vec2 flat_;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; wpos = (p3d_ModelMatrix * p3d_Vertex).xyz; uv = p3d_MultiTexCoord0; flat_ = p3d_Vertex.xy; }"""
RING_FS = """#version 150
uniform sampler2D p3d_Texture0; uniform sampler2D noise; uniform vec3 center; uniform float prad; uniform vec3 camPos;
in vec3 wpos; in vec2 uv; in vec2 flat_; out vec4 o;
void main(){
  vec4 t = texture(p3d_Texture0, uv);
  // close by the bands come apart into fine ringlets, and those into single grains with dark between them
  float away_ = length(camPos - wpos), near_ = 1.0 - smoothstep(25.0, 110.0, away_), grain_ = 1.0 - smoothstep(6.0, 42.0, away_), rr = length(flat_), an = atan(flat_.y, flat_.x) / 6.2831853;
  float thread = textureLod(noise, vec2(rr * 0.085, an * 2.0), 0.0).g; vec2 gp = vec2(rr * 0.55, an * 60.0);
  float stones = smoothstep(0.60, 0.92, textureLod(noise, gp, 0.0).a) + 0.7 * smoothstep(0.78, 0.97, textureLod(noise, gp * 0.37 + 0.3, 0.0).a);
  t.a *= mix(1.0, smoothstep(0.30, 0.62, thread) * 1.35, near_ * 0.75) * mix(1.0, 0.30 + 1.15 * stones, grain_); t.a = min(t.a, 0.96); t.rgb *= 1.0 + 0.35 * grain_ * (stones - 0.4);
  vec3 sdir = normalize(-wpos);                         // toward the sun
  vec3 oc = wpos - center;
  float b = dot(oc, sdir);
  float d = length(oc - sdir * b);
  float sh = b < 0.0 ? mix(0.16, 1.0, smoothstep(prad * 0.92, prad * 1.08, d)) : 1.0;   // the planet's shadow on the ring
  vec3 V = normalize(wpos - camPos);
  float fwd = pow(max(dot(V, sdir), 0.0), 8.0);         // ice glows when you look toward the sun through it
  vec3 col = t.rgb * (0.4 + 0.8 * sh) + vec3(1.0, 0.80, 0.52) * fwd * 0.30 * sh;
  o = vec4(col, t.a * (0.85 + 0.25 * fwd));
}"""
SKY_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex; out vec3 wpos;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; gl_Position.z = gl_Position.w; wpos = (p3d_ModelMatrix * p3d_Vertex).xyz; }"""
SKY_FS = """#version 150
uniform sampler2D stars; uniform sampler2D noise; uniform vec3 camPos; uniform vec3 upv; uniform vec3 zenith; uniform vec3 horizon;
uniform float dayAmt; uniform float atmoAmt; uniform vec3 sunDir; uniform float cloudAmt; uniform float osg_FrameTime;
uniform vec4 bodyDir; uniform vec3 bodyCol; uniform vec3 bodyCol2; uniform vec4 bodyRing;   // the big neighbour in this planet's sky
uniform vec4 moonDir; uniform vec3 moonCol;                                                  // and a small moon
in vec3 wpos; out vec4 o;
float fbm(vec2 p){ return texture(noise, p / 16.0).r; }          // heavens.noise_texture: the same lumps, looked up instead of worked out
void main(){
  vec3 d = normalize(wpos - camPos);
  vec2 uv = vec2(atan(d.y, d.x) / 6.2831853 + 0.5, asin(clamp(d.z, -1.0, 1.0)) / 3.14159265 + 0.5);
  vec2 ux = dFdx(uv), uy = dFdy(uv); ux.x -= round(ux.x); uy.x -= round(uy.x);                       // where the picture meets itself the step is small, not a whole turn: no dotted seam
  vec3 sp = textureGrad(stars, uv, ux, uy).rgb; sp *= mix(0.52, 1.06, smoothstep(0.03, 0.42, max(sp.r, max(sp.g, sp.b))));          // the dark between the clouds of stars is really dark
  float h = dot(d, upv);
  float sd = max(dot(d, sunDir), 0.0);
  // three-stop sky: a light band at the horizon, the planet's colour above, deeper at the top
  vec3 sky = mix(horizon, zenith, smoothstep(-0.05, 0.55, h));
  sky = mix(sky, zenith * 0.78, smoothstep(0.55, 1.0, h));
  sky += horizon * 0.22 * (1.0 - smoothstep(0.0, 0.18, abs(h)));
  // warm light on the sun's side of the horizon
  sky += vec3(1.0, 0.78, 0.5) * pow(sd, 3.0) * 0.28 * (1.0 - smoothstep(0.0, 0.5, h));
  float day = atmoAmt * dayAmt;
  vec3 col = sp * (1.0 - day * 0.98);
  col = mix(col, sky, day);
  float night = atmoAmt * (1.0 - dayAmt);
  col += mix(horizon * 0.10, zenith * 0.05, smoothstep(0.0, 0.6, h)) * night;
  // two layers of cloud on a dome above the ground: high thin streaks and, under them, heaps with a lit edge toward the sun and a cool belly
  float hid = 0.0;                                                                              // how much cloud stands before the neighbours
  if (atmoAmt > 0.01 && h > 0.02 && cloudAmt > 0.01) {
    vec3 t1 = normalize(abs(upv.z) < 0.9 ? cross(upv, vec3(0.0, 0.0, 1.0)) : cross(upv, vec3(1.0, 0.0, 0.0)));
    vec3 t2 = cross(upv, t1); vec2 flat_ = vec2(dot(d, t1), dot(d, t2)), sunp = normalize(vec2(dot(sunDir, t1), dot(sunDir, t2)) + 1e-4);
    float t = osg_FrameTime, fade = smoothstep(0.02, 0.22, h) * atmoAmt, low = 1.0 - smoothstep(0.05, 0.55, dot(sunDir, upv));
    vec3 sunl = mix(vec3(1.0, 0.97, 0.92), vec3(1.0, 0.80, 0.60), low);
    vec2 hp = flat_ / (h + 0.20) * vec2(0.55, 1.9) + vec2(t * 0.0022, t * 0.0006);
    float thin = smoothstep(0.46, 0.80, fbm(hp + 0.6 * fbm(hp * 0.4))) * smoothstep(0.10, 0.45, h);
    col = mix(col, mix(sky, sunl, 0.72) * (0.18 + 0.82 * dayAmt), thin * fade * 0.42 * (0.3 + 0.7 * dayAmt));
    vec2 cp = flat_ / (h + 0.12) * 1.6 + vec2(t * 0.006, t * 0.002);
    float n = fbm(cp) + 0.10 * (texture(noise, cp * 0.31).g - 0.5);
    float cover = smoothstep(0.60 - cloudAmt * 0.22, 0.78 - cloudAmt * 0.2, n), core = smoothstep(0.66 - cloudAmt * 0.22, 0.98 - cloudAmt * 0.2, n);
    float toward = n - fbm(cp + sunp * 0.16);                                             // thinner on the sun's side: that edge is lit
    float lit = clamp(0.52 + toward * 3.6 - core * 0.30, 0.0, 1.0);
    vec3 belly = mix(horizon * 0.62 + zenith * 0.16, vec3(0.58, 0.60, 0.70), 0.35), cl = mix(belly, sunl * 1.04, lit) * (0.10 + 0.90 * dayAmt) + (horizon * 0.22 + 0.02) * (1.0 - dayAmt) * (0.5 + 0.7 * lit);
    cl += sunl * pow(sd, 10.0) * (1.0 - core) * 0.55 * dayAmt;                                // the rim shines when the sun is behind it
    hid = cover * fade * (0.80 + 0.15 * dayAmt); col = mix(col, cl, hid);
  }
  col += vec3(1.0, 0.85, 0.6) * (pow(sd, 900.0) * 5.0 + pow(sd, 14.0) * 0.16 * (0.4 + 0.6 * day) + pow(sd, 90.0) * 0.2 * day);
  // celestial neighbours: a big banded world (with a ring on some planets) and a small cratered moon, seen
  // through the air like the moon by day, sharper at night, and fading into the haze at the horizon
  if (atmoAmt > 0.01) {
    float seeAir = smoothstep(-0.02, 0.12, h) * (0.5 + 0.5 * (1.0 - day * 0.55)) * (1.0 - 0.85 * hid);
    for (int k = 0; k < 2; k++) {
      vec4 bd = k == 0 ? bodyDir : moonDir;
      if (bd.w <= 0.0) continue;
      vec3 c = normalize(bd.xyz);
      vec3 e1 = normalize(cross(abs(c.z) < 0.9 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0), c));
      vec3 e2 = cross(c, e1);
      float z = dot(d, c);
      if (z <= 0.0) continue;
      vec2 q = vec2(dot(d, e1), dot(d, e2)) / z / bd.w;
      float r = length(q);
      vec3 Lb = normalize(vec3(dot(sunDir, e1), dot(sunDir, e2), -dot(sunDir, c)));
      if (r < 1.0) {
        float nz = sqrt(1.0 - r * r);
        float lam = clamp(q.x * Lb.x + q.y * Lb.y + nz * Lb.z, 0.0, 1.0);
        vec3 bc;
        if (k == 0) {
          vec2 g = vec2(atan(q.x, nz) + osg_FrameTime * 0.0011, asin(clamp(q.y, -1.0, 1.0)));                 // a place on the ball, turning slowly
          float swirl = texture(noise, g * vec2(0.10, 0.16) + 0.4).r, band = texture(noise, vec2(0.31 + 0.02 * swirl, g.y * 0.115 + swirl * 0.055)).r, fine = texture(noise, vec2(g.x * 0.12 + swirl * 0.16, g.y * 0.34 + swirl * 0.24)).g;
          bc = mix(bodyCol * 0.80, bodyCol2 * 1.04, smoothstep(0.36, 0.64, band * 0.82 + fine * 0.18));
          vec2 st = (g - vec2(0.35, -0.30)) * vec2(1.0, 2.1); float eye = length(st); bc = mix(bc, bodyCol2 * vec3(1.06, 0.94, 0.86), 0.75 * smoothstep(0.30, 0.20, eye + 0.05 * swirl)); bc *= 1.0 - 0.22 * smoothstep(0.05, 0.0, abs(eye - 0.24));
          bc *= (0.92 + 0.16 * fine) * (0.045 + 1.0 * smoothstep(-0.02, 0.85, lam)); bc *= mix(vec3(1.12, 0.86, 0.72), vec3(1.0), smoothstep(0.02, 0.45, lam));
        } else {
          float sea = smoothstep(0.46, 0.62, texture(noise, q * 0.13 + 0.2).r), pit = texture(noise, q * 0.42 + 0.7).b, edge = pit - texture(noise, q * 0.42 + 0.7 - Lb.xy * 0.012).b;
          bc = moonCol * (0.95 - 0.30 * sea - 0.12 * pit) * (0.05 + 0.98 * smoothstep(0.0, 0.8, lam + edge * 1.4));
        }
        bc += pow(1.0 - nz, 3.0) * (k == 0 ? bodyCol2 : moonCol) * 0.35 * smoothstep(0.0, 0.3, lam);
        float a = smoothstep(1.0, 0.985, r) * seeAir;
        col = mix(col, max(bc + sky * 0.25 * day, sky * day * 0.96), a);                           // its dark side is as bright as the air before it
      } else {
        col += (k == 0 ? bodyCol2 : moonCol) * exp(-(r - 1.0) * 18.0) * 0.12 * seeAir;
      }
      if (k == 0 && bodyRing.w > 0.0) {
        vec2 rq = vec2(q.x, q.y / bodyRing.w);
        float rr = length(rq);
        float ring = (smoothstep(1.45, 1.52, rr) - smoothstep(2.1, 2.25, rr)) * smoothstep(0.24, 0.62, texture(noise, vec2(rr * 0.55, 0.17)).r * 0.6 + texture(noise, vec2(rr * 1.7, 0.63)).g * 0.4);
        if (r < 1.0 && q.y < 0.0) ring = 0.0;     // the far half goes behind the planet
        col = mix(col, bodyRing.rgb * (0.35 + 0.65 * (1.0 - day * 0.3)), ring * 0.8 * seeAir);
      }
    }
  }
  o = vec4(col, 1.0);
}"""


def star_texture(w=2048, h=1024, seed=1):
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 3), np.float32)
    img[:] = (0.012, 0.010, 0.030)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # soft nebula clouds along a band
    for i in range(26):
        cx, cy = rng.uniform(0, w), h * 0.5 + rng.normal(0, h * 0.13)
        r = rng.uniform(80, 260); col = np.array([(0.35, 0.22, 0.6), (0.6, 0.25, 0.45), (0.2, 0.35, 0.7), (0.15, 0.5, 0.55), (0.7, 0.45, 0.25)][i % 5])
        # only the patch where the cloud is visible (3 radii), wrapping round the sky; same picture, far less work
        cols = np.arange(int(cx - 3 * r), int(cx + 3 * r) + 1) % w
        rows = np.arange(max(0, int(cy - 1.8 * r)), min(h, int(cy + 1.8 * r) + 1))
        X, Y = xx[np.ix_(rows, cols)], yy[np.ix_(rows, cols)]
        dx = np.minimum(np.abs(X - cx), w - np.abs(X - cx))
        g = np.exp(-((dx / r) ** 2 + ((Y - cy) / (r * 0.6)) ** 2))
        img[np.ix_(rows, cols)] += g[..., None] * col * rng.uniform(0.04, 0.10)
    n = 5500
    sx, sy = rng.integers(0, w, n), (h * 0.5 + rng.normal(0, h * 0.28, n)).clip(0, h - 1).astype(int)
    sy[: n // 2] = rng.integers(0, h, n // 2)
    b = rng.power(6, n) * 0.4 + rng.random(n) ** 8 * 1.2
    tint = np.array([(1, 1, 1), (0.8, 0.88, 1), (1, 0.9, 0.75), (1, 0.8, 0.8)])[rng.integers(0, 4, n)]
    np.add.at(img, (sy, sx), tint * b[:, None])
    big = b > 0.8
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        np.add.at(img, ((sy[big] + dy) % h, (sx[big] + dx) % w), tint[big] * b[big, None] * 0.35)
    img = np.clip(img, 0, 1)
    data = (img[::-1] * 255).astype(np.uint8)[..., ::-1]  # Panda wants bottom-up rows, BGR
    tex = Texture('stars'); tex.setup2dTexture(w, h, Texture.T_unsigned_byte, Texture.F_rgb)
    tex.setRamImage(data.tobytes()); tex.setWrapU(SamplerState.WM_repeat); tex.setMinfilter(SamplerState.FT_linear_mipmap_linear)
    return tex


@functools.lru_cache(maxsize=None)          # one picture for all lamps of a colour, so their glows can be drawn together
def glow_texture(size=128, color=(1, 0.85, 0.55)):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    r = np.hypot(xx - size / 2, yy - size / 2) / (size / 2)
    a = np.clip(1 - r, 0, 1) ** 2.2
    img = np.zeros((size, size, 4), np.float32)
    img[..., 0], img[..., 1], img[..., 2], img[..., 3] = color[2], color[1], color[0], a
    tex = Texture('glow'); tex.setup2dTexture(size, size, Texture.T_unsigned_byte, Texture.F_rgba)
    tex.setRamImage((img * 255).astype(np.uint8).tobytes()); return tex


ART_CORNER = (0.65, 2.2)     # the trial models on Hearth: how far from the pad (radians) and which way; clear, level, sunlit


class Interactable:
    def __init__(self, pos, prompt, action, planet, r=3.4):
        self.pos, self.prompt, self.action, self.planet, self.r = pos, prompt, action, planet, r


class Planet:
    def __init__(self, data):
        self.d = data
        self.id = data['id']
        self.center = Point3(*data['pos'])
        self.R = data['radius']
        self.terrain = Terrain(data)
        self.soi = self.R * 3.4
        self.atmo_top = self.R * 1.55
        self.interactables = []
        self.pad_dir = None

    def surface(self, d):
        """world point on the surface along unit direction d (numpy)"""
        return self.center + geo.to_vec3(d * self.terrain.height(d))


class World:
    def __init__(self, base, font, font_path, progress=None):
        self.base, self.font, self.font_path = base, font, font_path
        self.simple = getattr(base, 'simple', False)
        self.root = base.render.attachNewNode('world')
        self.planets = []
        self.covers = {}
        self._sky()
        self._sun()
        for i, pd in enumerate(PLANETS):
            if progress:
                progress(i, len(PLANETS), pd['name'])
            self.planets.append(self._planet(pd))
        self.by_id = {p.id: p for p in self.planets}
        self.belt = None if self.simple else heavens.belt(self.root)
        if self.belt is None:
            self.belt = space.belt(self.root)

    # ---------------- sky & sun ----------------
    def _sky(self):
        V, F = geo.ico(3)
        pos = V[F].reshape(-1, 3) * 1.0
        node = geo.make_geom(pos, -pos, np.ones((len(pos), 4)), 'sky')
        self.sky = self.base.render.attachNewNode(node)
        self.sky.setScale(4000)
        self.sky.setTwoSided(True)
        self.sky.setBin('background', 0); self.sky.setDepthWrite(False); self.sky.setDepthTest(False)
        self.sky.setLightOff(1); self.sky.setFogOff(1); self.sky.hide(look.SHADOW_MASK)
        self.stars_tex = None
        if self.simple:
            self.sky.setColor(0.02, 0.015, 0.05, 1)
            return
        self.sky.setShader(Shader.make(Shader.SL_GLSL, SKY_VS, SKY_FS), 10)
        look.draw_late(self.sky)
        self.stars_tex = None
        try:      # the painted space sky (tools/make_space_sky.py); the quick generated one if it is missing
            t = self.base.loader.loadTexture('assets/sky/space.jpg')
            t.setWrapU(SamplerState.WM_repeat); t.setWrapV(SamplerState.WM_clamp)
            t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear); t.setAnisotropicDegree(4)
            self.stars_tex = t
        except Exception as e:
            print('space sky picture missing, drawing one:', e)
        if self.stars_tex is None:
            self.stars_tex = star_texture()
        self.sky.setShaderInput('stars', self.stars_tex); self.sky.setShaderInput('noise', heavens.noise_texture())
        self.sky.setShaderInput('cloudAmt', 0.0)
        for k, v in dict(camPos=Vec3(0), upv=Vec3(0, 0, 1), zenith=Vec3(0), horizon=Vec3(0), dayAmt=0.0, atmoAmt=0.0, sunDir=Vec3(0, 0, 1)).items():
            self.sky.setShaderInput(k, v)
        from panda3d.core import Vec4
        for k, v in dict(bodyDir=Vec4(0, 0, 1, 0), bodyRing=Vec4(0, 0, 0, 0), moonDir=Vec4(0, 0, 1, 0)).items():
            self.sky.setShaderInput(k, v)
        for k in ('bodyCol', 'bodyCol2', 'moonCol'):
            self.sky.setShaderInput(k, Vec3(0.5))

    def _sun(self):
        V, F = geo.ico(3)
        pos = V[F].reshape(-1, 3)
        node = geo.make_geom(pos * 42, pos, np.tile([1.0, 0.86, 0.55, 1], (len(pos), 1)), 'sun')
        self.sun = self.root.attachNewNode(node)
        self.sun.setLightOff(1); self.sun.setFogOff(1); self.sun.hide(look.SHADOW_MASK)
        cm = CardMaker('sunglow'); cm.setFrame(-1, 1, -1, 1)
        if not self.simple:
            heavens.sun(self.root, self.sun)
        for sz, a in ((150, 0.9), (420, 0.35)) if self.simple else ((420, 0.22),):
            g = self.root.attachNewNode(cm.generate()); g.setScale(sz); g.setBillboardPointEye(); g.setTexture(glow_texture())
            g.setTransparency(TransparencyAttrib.M_alpha); g.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_incoming_alpha, ColorBlendAttrib.O_one))
            g.setDepthWrite(False); g.setLightOff(1); g.setFogOff(1); g.setColorScale(1, 1, 1, a); g.setBin('fixed', 5); g.hide(look.SHADOW_MASK)
        self.sun_light = self.root.attachNewNode(PointLight('sun'))
        self.sun_light.node().setColor(LColor(1.55, 1.38, 1.15, 1))
        self.sun_light.node().setAttenuation((1, 0, 0))

    # ---------------- planets ----------------
    def _planet(self, d):
        p = Planet(d)
        p.node = self.root.attachNewNode(d['id'])
        p.node.setPos(p.center)
        # village faces the sun (daylight on arrival), except the horror planet which lives on the night side
        to_sun = -np.array(d['pos'], float); to_sun /= np.linalg.norm(to_sun)
        side = np.cross(to_sun, [0, 0, 1.0]); side /= np.linalg.norm(side)
        vd = to_sun * math.cos(0.55) + np.array([0, 0, 1.0]) * math.sin(0.55)
        if d['id'] == 'hollowmoon':
            vd = -to_sun * 0.8 + np.array([0, 0, 0.6])
        vd = vd / np.linalg.norm(vd)
        vd = vd * math.cos(0.3) + side * math.sin(0.3); vd /= np.linalg.norm(vd)
        p.terrain.village = vd
        p.pad_dir = vd
        if d['kind'] in ('genre', 'shop'):
            p.terrain.add_plot(self._landmark_dir(p))             # level ground for the building you walk into
        if d['kind'] == 'shop':
            for dist, br, _, _ in bazaar.FRONTS.values():
                p.terrain.add_plot(self._frame_at(p, dist / p.R, math.radians(br)), 5.0, 8.0)
        for dist, br in {'hearth': [(18.0, 240.0)], 'lumen': [lumen.CROWN]}.get(d['id'], []):
            p.terrain.add_plot(self._frame_at(p, dist / p.R, math.radians(br)), 7.0, 11.0, keep_height=True)
        if d['id'] == 'lumen':
            for dist, br in (lumen.ARENA, lumen.MONOLITH):
                p.terrain.add_plot(self._frame_at(p, dist / p.R, math.radians(br)), 4.8, 7.5, keep_height=True)
        p.sea = p.R * (1 - p.terrain.amp * self.SEA[p.id]) if p.id in self.SEA else None
        p.ground = p.node.attachNewNode(geo.planet_mesh(p.terrain, 5 if p.R > 20 else 4, p.sea))
        p.ground.setShaderInput('terrain', self.TERRAIN_DETAIL.get(d['id'], 1.0))
        if p.sea and not self.simple:
            w = look.water(p.sea); w.reparentTo(p.node)
            w.setShaderInput('pcenter', Vec3(p.center)); w.setShaderInput('waterCol', Vec3(*self.SEA_COL[p.id]))
            w.setShaderInput('skyCol', Vec3(*hexc(p.d['sky'][1])))
            p.water = w
        space.atmosphere(p, hexc(p.d['atmo']), self.simple, self._landmark_dir(p) if p.d['kind'] in ('genre', 'shop') else vd)
        if not self.simple:
            p.lanterns = heavens.lanterns(p)
        self._ring(p)
        self._decorate(p)
        self._village(p)
        light = p.node.attachNewNode(PointLight('village'))
        light.node().setColor(LColor(*[x * 1.6 for x in hexc('#ffb36b')], 1))
        light.node().setAttenuation((1, 0, 0.012))
        light.setPos(geo.to_vec3(vd * (p.terrain.height(vd) + 4)))
        if hasattr(p, 'fire_pos'):
            light.setPos(p.fire_pos)
        self._genre_sign(p)
        self._landmarks(p)
        if hearth_art.ready(p):
            if os.environ.get('COZY_ARTSHOTS'):
                self._art_corner(p)
            hearth_art.spring(p, self); hearth_art.wilds(self, p); hearth_art.ground(p, self); hearth_art.grass(p, self)
        if worlds_art.ready(p):
            worlds_art.dress(self, p)
        if hearth_art.ready(p) or worlds_art.ready(p):
            if look.ACTIVE and not os.environ.get('COZY_NOMELT'):
                t0 = time.perf_counter(); a, b, marks = melt.village(p.node); p.joined = list(marks.getChildren()); print('joined', a, 'models into', b, 'groups', round(time.perf_counter() - t0, 2), 's')
        p.node.setLight(light)
        p.village_light = light
        self._look_inputs(p)
        return p

    AMB_BOOST = {'ironpeak': 1.35, 'kettle': 1.3, 'tessera': 1.18, 'bazaar': 1.1}

    # pale caps on the high peaks and sand at the water line, by world
    CAP_COL = {'hearth': (0.9, 0.9, 0.93), 'lumen': (0.8, 0.8, 1.0), 'bazaar': (0.96, 0.86, 0.66), 'ironpeak': (0.84, 0.72, 0.62),
               'hollowmoon': (0.62, 0.72, 0.64), 'bloomfall': (0.97, 0.91, 0.93), 'kettle': (0.96, 0.83, 0.58),
               'tessera': (0.8, 0.92, 0.88), 'skyhop': (0.95, 0.96, 0.99)}
    SAND_COL = {'hearth': (0.86, 0.78, 0.6), 'bloomfall': (0.9, 0.83, 0.72), 'skyhop': (0.92, 0.85, 0.66),
                'tessera': (0.8, 0.84, 0.72), 'kettle': (0.82, 0.68, 0.5)}

    SEA = {'hearth': 0.32, 'bloomfall': 0.3, 'skyhop': 0.38, 'tessera': 0.35, 'kettle': 0.45}
    SEA_COL = {'hearth': (0.12, 0.38, 0.55), 'bloomfall': (0.22, 0.45, 0.62), 'skyhop': (0.14, 0.42, 0.72), 'tessera': (0.1, 0.5, 0.5), 'kettle': (0.25, 0.4, 0.45)}

    def _look_inputs(self, p):
        z, hz = hexc(p.d['sky'][0]), hexc(p.d['sky'][1])
        hi = hexc(p.d['ground'][1])
        sky = Vec3(*[z[i] * 0.36 + hz[i] * 0.12 + 0.05 for i in range(3)])
        bounce = Vec3(*[hi[i] * 0.28 + 0.05 for i in range(3)])
        night = 0.62
        # worlds whose villages sit in a low evening sun get a little more sky light in the shade, so big landmarks read
        # as warm dark shapes with detail, not black cut-outs
        ab = self.AMB_BOOST.get(p.id, 1.0)
        sky = sky * ab; bounce = bounce * ab
        if p.id == 'hollowmoon':
            sky = Vec3(0.26, 0.38, 0.42); bounce = Vec3(0.12, 0.17, 0.14); night = 1.7
        cap = self.CAP_COL.get(p.id, (0.9, 0.9, 0.9)); sand = self.SAND_COL.get(p.id, (0.86, 0.78, 0.6))
        p.node.setShaderInput('pRad', float(p.R)); p.ground.setShaderInput('pAmp', float(p.terrain.amp))
        p.ground.setShaderInput('seaLvl', float(p.sea or 0.0))
        p.ground.setShaderInput('capCol', Vec3(*cap)); p.ground.setShaderInput('sandCol', Vec3(*sand))
        p.ground.setShaderInput('rockTint', Vec3(*hexc(p.d['ground'][2])))
        p.look = dict(pcenter=Vec3(p.center), skyCol=sky, bounceCol=bounce, rimCol=Vec3(*hexc(p.d['atmo'])) * 0.55, nightAmb=night,
                      sunCol=Vec3(*self.SUN_COL.get(p.id, (1.5, 1.32, 1.08))))
        for k, v in p.look.items():
            p.node.setShaderInput(k, v)
        p.node.setShaderInput('soft', 1.0)
        lp = p.village_light.getPos(self.root) + p.node.getPos(self.root) * 0
        p.lamp = (p.village_light.getPos(self.base.render), (1.6, 0.92, 0.55), 0.02)
        look.set_lamps(p.node, [p.lamp])

    # what you see in each planet's sky: (azimuth, elevation in degrees, size, colour, second colour, ring colour or None,
    # ring flatness) for the big neighbour, then (azimuth, elevation, size, colour) for a small moon
    SKY_BODIES = {
        'hearth':     ((40, 26, 0.16, (0.78, 0.74, 0.7), (0.92, 0.88, 0.8), None, 0), (-60, 40, 0.04, (0.85, 0.8, 0.75))),
        'lumen':      ((120, 18, 0.3, (0.48, 0.38, 0.78), (0.78, 0.66, 0.95), (0.86, 0.8, 1.0), 0.26), (-30, 48, 0.035, (0.8, 0.85, 1.0))),
        'bazaar':     ((70, 22, 0.08, (0.95, 0.62, 0.38), (1.0, 0.8, 0.55), None, 0), (95, 30, 0.05, (0.92, 0.9, 0.85))),
        'ironpeak':   ((-20, 10, 0.42, (0.85, 0.52, 0.32), (0.98, 0.78, 0.55), None, 0), (60, 45, 0.035, (0.75, 0.7, 0.72))),
        'hollowmoon': ((30, 32, 0.22, (0.55, 0.62, 0.58), (0.78, 0.84, 0.78), None, 0), (-80, 20, 0.03, (0.7, 0.9, 0.75))),
        'bloomfall':  ((150, 28, 0.2, (0.95, 0.85, 0.88), (0.82, 0.88, 0.98), (1.0, 0.9, 0.95), 0.3), (20, 45, 0.04, (0.95, 0.92, 0.9))),
        'kettle':     ((-75, 14, 0.3, (0.98, 0.82, 0.5), (0.95, 0.65, 0.42), None, 0), (40, 38, 0.04, (0.95, 0.9, 0.82))),
        'tessera':    ((80, 22, 0.28, (0.36, 0.7, 0.72), (0.8, 0.9, 0.82), (0.9, 0.98, 0.92), 0.22), (-40, 42, 0.035, (0.92, 0.9, 0.78))),
        'skyhop':     ((130, 24, 0.18, (0.62, 0.74, 0.95), (0.9, 0.94, 1.0), None, 0), (60, 34, 0.05, (0.97, 0.96, 0.95))),
    }

    def sky_bodies(self, p):
        """world directions of the big neighbour and the small moon in planet p's sky (fixed over its village)"""
        if getattr(p, 'sky_b', None) is None:
            spec = self.SKY_BODIES.get(p.id)
            if spec is None:
                p.sky_b = None
                return None
            up = np.asarray(p.pad_dir, float); B = basis_from_up(up)
            def dirv(az, el):
                a, e = math.radians(az), math.radians(el)
                v = up * math.sin(e) + (B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a)) * math.cos(e)
                return v / np.linalg.norm(v)
            b, m = spec
            p.sky_b = dict(body=dirv(b[0], b[1]), bsize=b[2], c1=b[3], c2=b[4], ring=b[5], flat=b[6], moon=dirv(m[0], m[1]), msize=m[2], mc=m[3])
        return p.sky_b

    RINGS = {'bloomfall': ((1.0, 0.78, 0.88), 1, 0.0), 'tessera': ((0.62, 0.98, 0.92), -1, 0.3), 'ironpeak': ((1.0, 0.72, 0.5), -1, 0.3)}      # colour, which way it leans, how far it opens toward the sun

    def _ring(self, p):
        """rings of dust and ice round a few planets: a bright banded main ring and a faint wide dust ring outside it.
        A shader lights them by the sun, darkens the part in the planet's shadow and makes them glow when you look
        toward the sun through them."""
        if p.id not in self.RINGS or self.simple:
            return
        col, lean, open_ = self.RINGS[p.id]
        rng = np.random.default_rng(sum(map(ord, p.id)))
        from .ui import _rgba_tex
        from panda3d.core import GeomVertexFormat, GeomVertexData, GeomVertexWriter, GeomTriangles, Geom, GeomNode
        holder = p.node.attachNewNode('rings')
        holder.setQuat(space.ring_quat(self._landmark_dir(p), p.center, lean, open_))
        sh = Shader.make(Shader.SL_GLSL, RING_VS, RING_FS)
        for layer, (r0k, r1k, nb, amax, tint) in enumerate(((1.75, 2.9, 16, 0.88, 1.0), (2.85, 3.7, 7, 0.32, 0.85))):
            n = 1024
            x = np.linspace(0, 1, n)
            bands = np.zeros(n)
            for _ in range(nb):
                c, w, a = rng.uniform(0.05, 0.95), rng.uniform(0.006, 0.07), rng.uniform(0.2, 1.0)
                bands += a * np.exp(-((x - c) / w) ** 2)
            gaps = 1.0 - 0.85 * np.exp(-((x - rng.uniform(0.35, 0.7)) / 0.012) ** 2)        # one clean gap, like a moon swept it
            bands = np.clip(bands, 0, 1) * gaps * np.clip(x / 0.06, 0, 1) * np.clip((1 - x) / 0.1, 0, 1)
            fine = 0.72 + 0.28 * np.sin(x * 520 + rng.uniform(0, 6)) * np.sin(x * 97 + rng.uniform(0, 6))
            img = np.zeros((4, n, 4), np.float32)
            hue = 0.78 + 0.22 * np.sin(x * 11.0 + layer * 2.0)
            for k in range(3):
                img[..., k] = np.clip(col[k] * hue * tint + (0.08 if k == 2 else 0.0) * (1 - x), 0, 1)
            img[..., 3] = bands * fine * amax
            tex = _rgba_tex(img, f'ring-{p.id}-{layer}')
            tex.setWrapU(SamplerState.WM_clamp)
            vd = GeomVertexData('ring', GeomVertexFormat.getV3t2(), Geom.UH_static)
            vw, tw = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'texcoord')
            r0, r1, seg = p.R * r0k, p.R * r1k, 200
            tris = GeomTriangles(Geom.UH_static)
            for i in range(seg + 1):
                a = 2 * math.pi * i / seg
                ca, sa = math.cos(a), math.sin(a)
                vw.addData3(ca * r0, sa * r0, 0); tw.addData2(0.0, 0.5)
                vw.addData3(ca * r1, sa * r1, 0); tw.addData2(1.0, 0.5)
                if i < seg:
                    b = i * 2
                    tris.addVertices(b, b + 1, b + 3); tris.addVertices(b, b + 3, b + 2)
            g = Geom(vd); g.addPrimitive(tris)
            gn = GeomNode('ring'); gn.addGeom(g)
            r = holder.attachNewNode(gn)
            r.setTexture(tex); r.setTwoSided(True); r.setDepthWrite(False); r.setLightOff(1); r.setFogOff(1)
            r.setTransparency(TransparencyAttrib.M_alpha); r.setBin('transparent', 5 + layer); r.hide(look.SHADOW_MASK)
            r.setShader(sh, 30); r.setShaderInput('noise', heavens.noise_texture())
            r.setShaderInput('center', Vec3(p.center)); r.setShaderInput('prad', float(p.R) * 1.02)
        p.ring = holder; heavens.ring_rocks(holder, p.R, sum(map(ord, p.id)) + 5)

    # the colour of sunlight on each world: golden desert, rosy meadows, cool crystal light, pale moonlight...
    SUN_COL = {'hearth': (1.55, 1.34, 1.06), 'lumen': (1.32, 1.28, 1.62), 'bazaar': (1.75, 1.36, 0.92), 'ironpeak': (1.72, 1.16, 0.86),
               'hollowmoon': (0.92, 1.12, 1.02), 'bloomfall': (1.62, 1.26, 1.3), 'kettle': (1.68, 1.34, 0.98),
               'tessera': (1.24, 1.46, 1.6), 'skyhop': (1.52, 1.5, 1.44)}
    TERRAIN_DETAIL = {'tessera': 0.45, 'lumen': 0.8, 'bazaar': 1.0, 'ironpeak': 1.0}

    # what grows and lies around on each world: (kind, how many, size)
    DECOR = {
        'hearth': [('broadleaf', 28, 1.05), ('young', 12, 1.0), ('pine', 9, 1.0), ('bush', 24, 0.9), ('rock_group', 11, 0.9), ('rock', 12, 0.9), ('mushroom', 8, 0.6), ('reeds', 12, 0.8)],
        'lumen': [('crystal', 34, 0.9), ('bulb_plant', 34, 1.0), ('mound', 40, 0.9), ('rock_group', 14, 1.0), ('rock', 14, 0.9)],
        'bazaar': [('cactus', 36, 1.0), ('rock_group', 12, 1.1), ('rock', 10, 1.0), ('tent', 3, 0.8), ('bush', 14, 0.6)],
        'ironpeak': [('rock_group', 32, 1.3), ('rock', 32, 1.2), ('sword_ground', 24, 1.0), ('banner', 16, 1.0), ('dead_tree', 10, 1.0)],
        'hollowmoon': [('dead_tree', 40, 1.2), ('grave', 44, 1.0), ('rock_group', 14, 1.0), ('mushroom', 18, 0.8), ('bulb_plant', 18, 0.8)],
        'bloomfall': [('blossom', 24, 1.15), ('broadleaf', 14, 1.15), ('willow', 8, 1.1), ('lotus', 12, 0.9), ('bush', 22, 1.0), ('rock_group', 10, 1.0), ('reeds', 18, 0.9), ('mushroom', 8, 0.7)],
        'kettle': [('broadleaf', 44, 1.05), ('house', 13, 0.86), ('wheat', 60, 0.8), ('pine', 12, 0.9), ('bush', 22, 0.8), ('rock_group', 10, 1.0), ('rock', 8, 0.9)],
        'tessera': [('cube', 7, 0.7), ('monolith', 12, 0.9), ('crystal', 12, 0.7), ('bulb_plant', 26, 0.9), ('shrub', 44, 0.7), ('rock_group', 8, 0.9)],
        'skyhop': [('lollipop', 34, 1.0), ('pine', 16, 0.8), ('bush', 26, 0.8), ('rock_group', 14, 1.0), ('rock', 10, 0.9), ('reeds', 12, 0.8)],
        'forge': [('rock', 58, 1.2), ('antenna', 8, 1.0), ('crystal', 14, 0.7)],
    }
    LEAVES = {'hearth': {'broadleaf': [(0.36, 0.48, 0.24), (0.44, 0.52, 0.24)], 'young': [(0.55, 0.6, 0.27)], 'pine': [(0.2, 0.36, 0.25)]},
              'kettle': {'broadleaf': [(0.85, 0.43, 0.16), (0.88, 0.66, 0.26), (0.68, 0.27, 0.17)], 'pine': [(0.3, 0.38, 0.22)]},
              'bloomfall': {'blossom': [(0.86, 0.52, 0.68), (0.9, 0.63, 0.74)], 'broadleaf': [(0.4, 0.58, 0.28)], 'willow': [(0.52, 0.66, 0.34)]},
              'skyhop': {'lollipop': [(0.33, 0.6, 0.3), (0.45, 0.66, 0.3)], 'pine': [(0.22, 0.42, 0.25)]}}
    MOSS = {'hearth': (0.4, 0.5, 0.26), 'bloomfall': (0.45, 0.58, 0.3), 'skyhop': (0.42, 0.62, 0.34), 'hollowmoon': (0.27, 0.37, 0.27)}

    def _decorate(self, p):
        rng = np.random.default_rng(p.d['seed'] + 100)
        b = Builder()
        accent = hexc(p.d['ground'][3])
        T = p.terrain
        old_tree = self._frame_at(p, 18.0 / p.R, math.radians(240)) if p.id == 'hearth' else None
        high, rock = hexc(p.d['ground'][1]), hexc(p.d['ground'][2])
        moss = self.MOSS.get(p.id)
        tall = ('broadleaf', 'blossom', 'willow', 'young', 'pine', 'lollipop'); new = hearth_art.ready(p); other = worlds_art.ready(p)

        def free(d, tree=False):
            """may something stand here? not in the village, on a landmark's level place, in the water, or under the old tree"""
            if d @ p.pad_dir > math.cos(T.flat_r * 1.05) or T.on_plot(d):
                return False
            if tree and old_tree is not None and d @ old_tree > math.cos(15.0 / p.R):
                return False
            return not (p.sea and T.height(d) < p.sea + 0.35)

        for kind, count, scale in self.DECOR[p.id]:
            fn = models.PROPS[{'blossom': 'broadleaf', 'shrub': 'bush', 'wheat': 'reeds'}.get(kind, kind)]
            placed = 0; tries = 0; row = None
            while placed < count and tries < count * 6:
                tries += 1
                if kind == 'cactus' and p.id == 'bazaar':      # small groups of three with empty sand between them
                    if row is None or row[2] == 0:
                        row = [rng.normal(size=3), None, 3]
                    row[2] -= 1
                    d = row[0] / np.linalg.norm(row[0]) + rng.normal(size=3) * 1.3 / p.R
                elif kind in ('shrub', 'wheat') or (kind == 'bulb_plant' and p.id == 'tessera'):        # planted in short straight rows, as if by a gardener
                    if row is None or row[2] == 0:
                        c = rng.normal(size=3); c /= np.linalg.norm(c); row = [c, basis_from_up(c, rng.uniform(0, 3))[:, 0], 5]
                    row[2] -= 1
                    d = row[0] + row[1] * (row[2] - 2) * 1.7 / p.R
                else:
                    d = rng.normal(size=3)
                d = d / np.linalg.norm(d)
                if not free(d, kind in tall):
                    continue
                M = basis_from_up(d, rng.uniform(0, math.tau))
                o = d * (T.height(d) - 0.12)
                s = scale * rng.uniform(0.75, 1.3) * (p.R / 32) ** 0.4
                if new and hearth_art.plant(p, kind, d, M, s, rng) or other and worlds_art.plant(p, kind, d, M, s):
                    placed += 1; continue
                kw = {}
                cols = self.LEAVES.get(p.id, {}).get(kind)
                if cols:
                    kw['col'] = cols[int(rng.integers(len(cols)))]
                if kind == 'blossom':
                    kw['blossom'] = (0.98, 0.84, 0.88)
                if kind == 'crystal':
                    kw['col'] = tuple(x * 0.82 for x in accent) if p.id != 'lumen' else [(0.32, 0.74, 0.78), (0.5, 0.42, 0.8)][placed % 2]
                if kind in ('rock', 'rock_group'):
                    kw['col'] = tuple(min(1, x * 1.12) for x in rock); kw['moss'] = moss
                if kind in ('bush', 'shrub'):
                    kw['col'] = {'bloomfall': (0.62, 0.45, 0.56), 'tessera': (0.36, 0.6, 0.5), 'bazaar': (0.55, 0.5, 0.3)}.get(p.id, tuple(x * 0.72 for x in high))
                if kind == 'mound':
                    kw['col'] = (0.44, 0.38, 0.66)
                if kind == 'mushroom' and p.id == 'hollowmoon':
                    kw['col'] = (0.66, 0.68, 0.6)
                if kind == 'bulb_plant':
                    kw['col'] = {'lumen': (0.4, 0.86, 0.92), 'hollowmoon': (0.68, 0.92, 0.5), 'tessera': (0.95, 0.85, 0.55)}.get(p.id, accent)
                if kind == 'wheat':
                    kw['col'] = [(0.86, 0.66, 0.3), (0.78, 0.55, 0.25)][placed % 2]
                if kind == 'reeds':
                    kw['col'] = tuple(x * 0.85 for x in high)
                if kind == 'cube':
                    kw['col'] = [hexc('#3fa7a0'), hexc('#dccd8c'), hexc('#1d5f6b')][placed % 3]
                fn(b, M, o, rng, s, **kw)
                placed += 1
        # grass where the ground is green, also around the village, and flowers that grow in drifts of five to nine
        if p.id in ('hearth', 'bloomfall', 'kettle', 'skyhop'):
            gcol = np.array(high) * 0.85
            fcols = {'hearth': [(0.95, 0.9, 0.74), (0.93, 0.74, 0.3)], 'skyhop': [(0.97, 0.82, 0.32), (0.96, 0.95, 0.88)],
                     'kettle': [(0.93, 0.62, 0.25), (0.95, 0.86, 0.6)]}.get(p.id, [(0.92, 0.6, 0.76), (0.96, 0.9, 0.88), (0.72, 0.6, 0.9)])

            def grows(d):
                return d @ p.pad_dir < math.cos(0.15) and not T.on_plot(d) and not (p.sea and T.height(d) < p.sea + 0.3)
            for i in range(0 if new or other and look.ACTIVE else 850):
                d = rng.normal(size=3); d /= np.linalg.norm(d)
                if grows(d):
                    models.tuft(b, basis_from_up(d, rng.uniform(0, 6.3)), d * (T.height(d) - 0.04), rng, rng.uniform(0.7, 1.3), col=gcol)
            for i in range(0 if new or other and look.ACTIVE else 55):
                c = rng.normal(size=3); c /= np.linalg.norm(c); col = fcols[i % len(fcols)]
                for _ in range(int(rng.integers(5, 10))):
                    d = c + rng.normal(size=3) * 0.9 / p.R; d /= np.linalg.norm(d)
                    if grows(d):
                        models.flower(b, basis_from_up(d, rng.uniform(0, 6.3)), d * (T.height(d) - 0.04), rng, rng.uniform(0.8, 1.25), col=col)
        self.decor_tris = getattr(self, 'decor_tris', {}); self.decor_tris[p.id] = b.tris()
        node = p.node.attachNewNode(b.node('decor'))
        node.setShaderInput('swayAmt', 1.0)
        if look.ACTIVE and (hearth_art.ready(p) or other and p.id in ('bloomfall', 'kettle', 'skyhop', 'lumen')):
            p.clouds = hearth_art.clouds(p, rng)
        elif p.id in ('hearth', 'bloomfall', 'kettle', 'skyhop', 'lumen'):
            cb = Builder()
            for i in range(16):
                d = rng.normal(size=3); d /= np.linalg.norm(d)
                M = basis_from_up(d, rng.uniform(0, 6.3)); o = d * p.R * rng.uniform(1.2, 1.32)
                q = [((k - 2) * 1.8, rng.uniform(-1, 1), 0, rng.uniform(1.4, 2.2) * (1.15 - 0.2 * abs(k - 2)), 0.55) for k in range(5)]
                c = organic.crown(q, (0.97, 0.96, 0.95) if p.id != 'lumen' else (0.86, 0.82, 1.0), i, f=4, top=(1, 1, 1), bend=0.35, rough=0.05)
                cb.soft(c.V, c.F, 0.72 + 0.28 * c.C[:, :3], N=c.N, M=M, o=o)
            p.clouds = p.node.attachNewNode(cb.node('clouds'))
            p.clouds.setTransparency(TransparencyAttrib.M_alpha); p.clouds.setAlphaScale(0.93); p.clouds.setShaderInput('swayAmt', -1.0)
            p.clouds.setShaderInput('nightAmb', 0.7); p.clouds.setShaderInput('grain', 0.0); p.clouds.setShaderInput('gloss', 0.0)
            p.clouds.setShaderInput('skyCol', Vec3(0.62, 0.62, 0.68)); p.clouds.setShaderInput('bounceCol', Vec3(0.5, 0.46, 0.46))
        # Skyhop: floating platforms in the sky; Tessera: floating cubes
        if p.id in ('skyhop', 'tessera'):
            fb = Builder(); hung = p.node.attachNewNode('floaters')
            for i in range(26 if p.id == 'skyhop' else 11):
                d = rng.normal(size=3); d /= np.linalg.norm(d)
                if d @ p.pad_dir > math.cos(9.0 / p.R) or d @ self._landmark_dir(p) > math.cos(20.0 / p.R):
                    continue        # nothing hangs over the pad or in front of the big building
                M = basis_from_up(d, rng.uniform(0, math.tau))
                alt = p.terrain.height(d) + rng.uniform(4, 14)
                s = rng.uniform(0.8, 1.5) * (1.0 if p.id == 'skyhop' else 0.75)
                if other:
                    worlds_art.floaters(p, hung, i, d, M, alt, s)
                else:
                    (models.platform if p.id == 'skyhop' else models.cube)(fb, M, d * alt, rng, s)
            p.floaters = hung
            if other and look.ACTIVE and not os.environ.get('COZY_NOMELT'):
                melt.village(hung)
            elif not other:
                hung.attachNewNode(fb.node('blocks')); hung.setShaderInput('swayAmt', -0.6)
        # glowing bits: crystals and lanterns are unlit so they glow in the bloom
        if p.id in ('lumen', 'hollowmoon', 'bazaar', 'tessera') and not (other and p.id != 'hollowmoon'):
            gb = Builder()
            for i in range(40 if p.id != 'bazaar' else 20):
                d = rng.normal(size=3); d /= np.linalg.norm(d)
                if math.acos(np.clip(d @ p.pad_dir, -1, 1)) < p.terrain.flat_r * 1.05:
                    continue
                M = basis_from_up(d, rng.uniform(0, math.tau)); h = p.terrain.height(d)
                if p.id == 'lumen':
                    models.crystal(gb, M, d * (h - 0.2), rng, rng.uniform(0.5, 1.0), col=(0.32, 0.78, 0.82), glow=True)
                elif p.id == 'tessera':
                    v, f = geo.octa(0.25, 0.6, 0); gb.add(v, f, (1.0, 0.95, 0.6), M=M, o=d * (h + rng.uniform(2, 6)))
                else:
                    v, f = geo.box(0.35, 0.35, 0.5, 0.9); gb.add(v, f, (0.75, 1.0, 0.5) if p.id == 'hollowmoon' else (1.0, 0.8, 0.4), M=M, o=d * h)
                    v, f = geo.cylinder(0.05, 0.9, 5); gb.add(v, f, (0.15, 0.15, 0.15), M=M, o=d * h)
            g = p.node.attachNewNode(gb.node('glow')); g.setLightOff(1)
        # fireflies / pollen drifting around the village
        # (and on the dry worlds: drifting dust, warm embers or pollen, so the air itself has a colour)
        if not self.simple:
            col = {'hearth': (1.0, 0.85, 0.45), 'hollowmoon': (0.7, 1.0, 0.5), 'bloomfall': (1.0, 0.7, 0.9), 'kettle': (1.0, 0.8, 0.4),
                   'lumen': (0.6, 0.95, 1.0), 'tessera': (1.0, 0.95, 0.65), 'bazaar': (1.0, 0.86, 0.62), 'ironpeak': (1.0, 0.62, 0.4),
                   'skyhop': (1.0, 1.0, 0.85)}[p.id]
            tex = glow_texture(64, (1, 1, 1))
            pts = []
            for i in range(95):
                ang = rng.uniform(0.02, p.terrain.flat_r * 2.6); br = rng.uniform(0, math.tau)
                d = self._frame_at_raw(p, ang, br)
                pts.append(geo.to_vec3(d * (p.terrain.height(d) + rng.uniform(0.6, 4.5))))
            motes = look.mote_cloud(pts, col, tex)
            motes.reparentTo(p.node)
            p.motes = motes
        return node

    def _art_corner(self, p):
        """stage R0 of the Blender redesign: three trial models on Hearth, only with COZY_ART=1 (see art/README.md)"""
        from . import assets3d
        d0 = self._frame_at(p, *ART_CORNER)
        F = self._facing_basis(p, d0); p.art_dir = d0
        for name, x, y, turn, sink in (('hearth_door', 0.0, 0.0, 0, 0.0), ('hearth_rock', 3.0, 0.7, 20, 0.10), ('hearth_lamp', -1.9, -0.7, -8, 0.04)):
            q = d0 * p.R + F[:, 0] * x + F[:, 1] * y; q /= np.linalg.norm(q)
            M = self._facing_basis(p, q); a = math.radians(turn)
            M = np.stack([M[:, 0] * math.cos(a) + M[:, 1] * math.sin(a), M[:, 1] * math.cos(a) - M[:, 0] * math.sin(a), M[:, 2]], axis=1)
            o = q * (p.terrain.height(q) - sink)
            assets3d.place(p.node, name, o, M)
            if name == 'hearth_lamp':
                at = geo.to_vec3(o + M @ np.array([0.585, 0.0, 1.98]))
                p.lights = getattr(p, 'lights', []) + [(p.center + at, (0.75, 0.45, 0.17), 0.22)]
                cm = CardMaker('lampglow'); cm.setFrame(-1, 1, -1, 1); g = p.node.attachNewNode(cm.generate()); g.setPos(at); g.setScale(0.5)
                g.setBillboardPointEye(); g.setTexture(glow_texture(128, (1.0, 0.7, 0.35))); look.additive(g); g.setColorScale(1, 0.75, 0.45, 0.45)

    def _landmarks(self, p):
        """the big handcrafted shapes you see from far away, and the small spots that tell a story (landmarks.py)"""
        from . import landmarks
        b, gl, dirs = landmarks.build(self, p)
        n = p.node.attachNewNode(b.node('landmarks'))
        n.setShaderInput('swayAmt', 0.0)
        g = p.node.attachNewNode(gl.node('landmark-glow')); g.setLightOff(1); look.unlit(g)
        p.landmark_dirs = dirs
        tree = [d for name, d, *_ in dirs if name == 'giant_tree']
        p.name_dir = geo.to_vec3(tree[0]) if p.id == 'hearth' and tree else Vec3(p.landmark_up)      # where the shape that names this world stands
        print('landmarks', p.id, ' '.join(d[0] for d in dirs), 'triangles', b.tris() + gl.tris())

    def _frame_at_raw(self, p, ang, bearing):
        vd = p.pad_dir
        B = basis_from_up(vd)
        t = B[:, 0] * math.cos(bearing) + B[:, 1] * math.sin(bearing)
        d = vd * math.cos(ang) + t * math.sin(ang)
        return d / np.linalg.norm(d)

    # ---------------- villages ----------------
    def _frame_at(self, p, ang, bearing):
        """direction at angular distance ang from the pad, toward bearing (radians)"""
        vd = p.pad_dir
        B = basis_from_up(vd)
        t = B[:, 0] * math.cos(bearing) + B[:, 1] * math.sin(bearing)
        d = vd * math.cos(ang) + t * math.sin(ang)
        return d / np.linalg.norm(d)

    def _facing_basis(self, p, d):
        """basis at d whose local -Y looks toward the pad (so cards and fronts face visitors)"""
        up = d
        pad = p.pad_dir * p.terrain.height(p.pad_dir)
        here = d * p.terrain.height(d)
        f = pad - here; f -= up * (f @ up)
        n = np.linalg.norm(f)
        f = f / n if n > 1e-6 else basis_from_up(up)[:, 1]
        y = -f
        x = np.cross(y, up); x /= np.linalg.norm(x)
        return np.stack([x, y, up], axis=1)

    def label(self, parent, text, pos, scale=0.9, color=(0.97, 0.94, 0.88, 1)):
        tn = TextNode('label'); tn.setText(text); tn.setFont(self.font); tn.setAlign(TextNode.A_center)
        tn.setTextColor(*color); tn.setShadow(0.05, 0.05); tn.setShadowColor(0, 0, 0, 0.6)
        tn.setCardColor(0.075, 0.045, 0.032, 0.70); tn.setCardAsMargin(0.4, 0.4, 0.25, 0.15); tn.setCardDecal(True)
        tn.setBin('fixed'); tn.setDrawOrder(12)      # drawn in order: card, shadow, letters. So the shadow never covers a letter
        np_ = parent.attachNewNode(tn); np_.setPos(pos); np_.setScale(scale); np_.setBillboardPointEye(); np_.setLightOff(1); np_.setFogOff(1)
        np_.setDepthOffset(2); np_.setDepthWrite(False); np_.hide(look.SHADOW_MASK)
        return np_

    def cover_tex(self, gid):
        if gid not in self.covers:
            from . import bigscreens
            m = GAME.get(gid, {}); t = bigscreens.picture(m['cover']) if m.get('mine') else None; t = t or self.base.loader.loadTexture(f"assets/covers/{'teacup' if gid.startswith('my-') else gid}.png"); t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setAnisotropicDegree(4)
            self.covers[gid] = t
        return self.covers[gid]

    def _poster(self, p, M, o, tex, w=2.2, h=2.9):
        cm = CardMaker('poster'); cm.setFrame(-w / 2, w / 2, 0, h)
        n = p.node.attachNewNode(cm.generate())
        mat = np.eye(4); mat[:3, :3] = M
        from panda3d.core import LMatrix4f
        lm = LMatrix4f(*[float(x) for x in np.array([[M[0, 0], M[1, 0], M[2, 0], 0], [M[0, 1], M[1, 1], M[2, 1], 0], [M[0, 2], M[1, 2], M[2, 2], 0], [o[0], o[1], o[2], 1]]).ravel()])
        n.setMat(lm)
        n.setY(n, -0.02); n.setTexture(tex); n.setTwoSided(True)
        return n

    def _add(self, p, d, prompt, action, label_text=None, lift=3.8, r=3.4):
        here = d * p.terrain.height(d)
        world = p.center + geo.to_vec3(here + d * 1.2)
        p.interactables.append(Interactable(world, prompt, action, p, r))
        if label_text:
            self.label(p.node, label_text, geo.to_vec3(here + d * lift), 0.42)

    def _village(self, p):
        b, vg = Builder(), Builder()               # lit things, and what shines by itself
        rng = np.random.default_rng(p.d['seed'] + 7)

        def kit(M, o):
            k = Kit(b, vg, M, o, np.random.default_rng(5)); k.smooth, k.R = True, p.R
            return k
        vd = p.pad_dir
        h0 = p.terrain.height(vd)
        Mpad = basis_from_up(vd)
        new = hearth_art.ready(p); other = worlds_art.ready(p)                    # the Blender models (stage R1), else the shapes drawn here
        if new or other:
            hearth_art.pad(p, vd, h0)
        else:
            models.pad(b, Mpad, vd * (h0 - 0.25))
        p.pad_point = p.center + geo.to_vec3(vd * (h0 + 0.2))
        title = f"{p.d['name']}  ·  {p.d['title']}"
        p.name_label = self.label(p.node, title, geo.to_vec3(vd * (h0 + 12)), 0.95)
        scale = p.R / 30.0
        ring = 0.27 * (30.0 / p.R) ** 0.5  # angular distance of the ring of places

        def spot(i, n, extra=0.0, start=0.6):
            return self._frame_at(p, ring + extra, start + i / n * math.tau)

        kind = p.d['kind']
        if kind == 'genre':
            games = [g for g in GAMES if g[3] == p.d['genre']]
            n = len(games) + 1
            for i, g in enumerate(games):
                d = spot(i, n)
                M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - 0.1)
                if other:
                    worlds_art.stand(p, M, o)
                else:
                    homestead.kiosk(kit(M, o))
                self._poster(p, M, o + M[:, 2] * 0.85 - M[:, 1] * 0.0, self.cover_tex(g[0]), 2.1, 2.7)
                self._add(p, d, f'Look at {g[1]}', ('game', g[0]))
            d = spot(len(games), n, 0.04)
            M = self._facing_basis(p, d)
            worlds_art.games_gate(p, M, d) if other else models.arch(b, M, d * (p.terrain.height(d) - 0.2), col=hexc(p.d['ground'][2]) * 1.4 if False else tuple(min(1, x * 1.5) for x in hexc(p.d['ground'][2])), accent=hexc(p.d['ground'][3]), s=1.0)
            self._add(p, d, f"Browse all {p.d['title']} games", ('genre', p.d['genre']), f"All {p.d['title']} games", 6.6, 4.5)
        elif kind == 'home':
            spots = [('cabin', 'Go into your cabin', ('room',), 'My cabin', 7.0), ('shelf', 'Open your library', ('library',), 'Library', 4.6),
                     ('campfire', 'Sit by the campfire (rank and quests)', ('profile',), 'Campfire', 3.2), ('kiosk', 'Open your wishlist', ('wishlist',), 'Wishlist', 4.4)]
            for i, (what, prompt, action, lab, lift) in enumerate(spots):
                d = spot(i, len(spots), 0.03 if what == 'cabin' else 0.0)
                M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - 0.15)
                if what == 'cabin':
                    top = hearth_art.cabin(p, M, o) if new else homestead.cabin(kit(M, o)); self._steam(p, o + M @ np.array(top), M, n=5, size=0.7, rise=4.5, secs=11.0, col=(0.92, 0.9, 0.9), drift=1.2)
                elif what == 'shelf':
                    hearth_art.library(p, M, o) if new else homestead.bookcase(kit(M, o))
                elif what == 'campfire':
                    hearth_art.campfire(p, M, o, self) if new else homestead.campfire(kit(M, o)); self._fire(p, M, o)
                else:
                    if new:
                        hearth_art.wishlist(p, M, o)
                    else:
                        homestead.kiosk(kit(M, o), roof=(0.74, 0.36, 0.4))
                        self._sign_card(p, M, o + M[:, 2] * 1.45, 'Wishlist', '#ec4f7a')
                self._add(p, d, prompt, action, None if new else lab, lift, 4.6 if what == 'cabin' else 3.4)       # wooden signs carry the names in the new look
            if new:
                hearth_art.dress(self, p)
        elif kind == 'discovery':
            spots = [('sword', 'Draw the sword: play Game Match', ('match',), 'Game Match', 4.4), ('telescope', 'Look through the telescope (picks for you)', ('telescope',), 'Taste Telescope', 5.0),
                     ('beacon', 'Catch a mystery comet', ('mystery',), 'Mystery Comet', 5.4), ('cave', 'Enter the Hidden Gems cave', ('gems',), 'Hidden Gems', 6.2),
                     ('kiosk', 'Open the full catalog', ('catalog',), 'Catalog', 4.4)]
            for i, (what, prompt, action, lab, lift) in enumerate(spots):
                d = spot(i, len(spots), 0.03 if what == 'cave' else 0.0)
                if what in ('sword', 'kiosk'):
                    self._lumen_place(p, b, what, prompt, action, lab); continue
                if what in ('beacon', 'cave'):
                    d = self._frame_at(p, ring + (0.03 if what == 'cave' else 0.0), math.radians(lumen.BEACON_BEARING if what == 'beacon' else lumen.CAVE_BEARING))
                M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - 0.15)
                if other:
                    lumen_art.place(p, what, d, M); self._add(p, d, prompt, action, lab, 6.6 if what == 'beacon' else lift, 4.2 if what == 'cave' else 3.4); continue
                {'telescope': models.telescope, 'beacon': models.beacon, 'cave': models.cave}.get(what, lambda b, M, o: None)(b, M, o)
                if what == 'beacon':
                    gb = Builder(); v, f = geo.blob(0.6, 1, seed=3, z0=4.4); gb.add(v, f, (1.0, 0.85, 0.4), M=M, o=o)
                    g = p.node.attachNewNode(gb.node('beaconglow')); g.setLightOff(1)
                self._add(p, d, prompt, action, lab, lift, 4.2 if what == 'cave' else 3.4)
            p.match_spot = self._frame_at(p, lumen.ARENA[0] / p.R, math.radians(lumen.ARENA[1]))
        elif kind == 'shop':
            for key in bazaar.FRONTS:             # the Star Shop itself is the big building (see the landmark below)
                self._shop_front(p, b, key)
        elif kind == 'dev':
            n = len(DEV_TOOLS)
            for i, (name, text, url) in enumerate(DEV_TOOLS):
                d = self._frame_at(p, ring * (1.0 if i % 2 else 1.45), 0.3 + i / n * math.tau)
                M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - 0.15)
                homestead.kiosk(kit(M, o), roof=(0.62, 0.7, 0.8))
                self._sign_card(p, M, o + M[:, 2] * 0.85, name, '#4a5d70')
                self._add(p, d, f'Open {name}', ('tool', i), None)
        # teleport gate between two of the places, just outside the ring
        gap = self._gap(p) if kind != 'shop' else math.radians(bazaar.GATE_BEARING)
        d = self._frame_at(p, ring * 1.5, gap)
        M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - 0.2)
        if not (assets3d.on() and hearth_art.gate(self, p, d, M, new)):
            homestead.gate(kit(M, o))
            gb = Builder(); models.portal_glow(gb, M, o)
            glow = p.node.attachNewNode(gb.node('portal')); glow.setLightOff(1)
        here = d * p.terrain.height(d)
        p.portal_center = p.center + geo.to_vec3(here + d * 2.0)
        front = d * math.cos(0.08 * 30 / p.R) + (p.pad_dir - d * (p.pad_dir @ d)) / max(1e-6, np.linalg.norm(p.pad_dir - d * (p.pad_dir @ d))) * math.sin(0.08 * 30 / p.R)
        p.portal_arrive = front / np.linalg.norm(front)
        p.interactables.append(Interactable(p.portal_center, 'Use the teleport gate', ('teleport',), p, 3.6))
        if not new:
            self.label(p.node, 'Teleport', geo.to_vec3(here + d * 6.2), 0.42)
        # the world's landmark, in its genre's style: on the genre worlds and the shop it is the big building you walk into
        d = self._landmark_dir(p)
        M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - 0.4)
        p.landmark_pos = p.center + geo.to_vec3(o); p.landmark_up = geo.to_vec3(d)
        if kind == 'discovery':              # the crown is Lumen's big landmark (landmarks.py builds it)
            q = self._frame_at(p, lumen.CROWN[0] / p.R, math.radians(lumen.CROWN[1]))
            p.landmark_pos, p.landmark_up, p.landmark_top = p.center + geo.to_vec3(q * p.terrain.height(q)), geo.to_vec3(q), lumen.CROWN_TOP
        lg = Builder()
        key = p.d.get('genre') if kind == 'genre' else ('shop' if kind == 'shop' else None)
        if key in signature.SIGNATURE:
            o = d * (p.terrain.height(d) - 0.25)
            p.landmark_pos = p.center + geo.to_vec3(o)
            k = Kit(b, lg, M, o, rng)
            dist = self._signature(p, k, key)
            self._hall_door(p, M, o, dist, key)
        if lg.P or lg.S:
            g2 = p.node.attachNewNode(lg.node('landmark-glow')); g2.setLightOff(1)
        if p.id == 'tessera':
            self._inlay(p, b)
        p.node.attachNewNode(b.node('village')); look.unlit(p.node.attachNewNode(vg.node('village-glow')))
        print('village', p.id, 'triangles', b.tris() + vg.tris())

    def _shop_front(self, p, b, key):
        """one of the four small shops on Bazaar's square (bazaar.py); E leads to its own part of the Star Shop"""
        dist, br, prompt, col = bazaar.FRONTS[key]
        d = self._frame_at(p, dist / p.R, math.radians(br))
        M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - signature.SINK)
        gl, me, ga = Builder(), Builder(), Builder()
        k = Kit(b, gl, M, o, np.random.default_rng(5)); k.R, k.font_path, k.metal, k.smooth, k.glass = p.R, self.font_path, me, True, ga
        if worlds_art.ready(p):
            z = signature.ground(k, 0, -1.8) - 0.05; worlds_art.front(p, key, o, M, z)
        else:
            z = bazaar.BUILD[key](k, col)
        look.unlit(p.node.attachNewNode(gl.node(key + '-glow'))); self._glass(p, ga)
        if me.S or me.P:
            n = p.node.attachNewNode(me.node(key + '-metal')); n.setShaderInput('metal', 0.6); n.setShaderInput('gloss', 0.8)
        if key == 'hangar':
            root = p.node.attachNewNode('hangar-show'); root.setMat(geo.to_mat4(M, o))
            toy = root.attachNewNode(models.ship()); toy.setScale(0.36); toy.setPos(0, 0.5, z + 1.05); toy.setH(215)
        at = d * p.terrain.height(d) - M[:, 1] * 2.6
        p.interactables.append(Interactable(p.center + geo.to_vec3(at + d * 1.2), prompt, ('shopfront', key), p, 2.8))
        print('shop front', key, 'triangles', gl.tris() + me.tris() + ga.tris())

    def _glass(self, p, builder):
        if builder.S or builder.P:
            n = p.node.attachNewNode(builder.node('glass')); look.additive(n)

    def _lumen_place(self, p, b, what, prompt, action, lab):
        """the Game Match arena or the catalog monolith (lumen.py), with the parts that move"""
        dist, br = lumen.ARENA if what == 'sword' else lumen.MONOLITH
        d = self._frame_at(p, dist / p.R, math.radians(br))
        M = self._facing_basis(p, d); o = d * (p.terrain.height(d) - signature.SINK)
        gl = Builder(); k = Kit(b, gl, M, o, np.random.default_rng(5)); k.R, k.font_path, k.metal, k.smooth = p.R, self.font_path, Builder(), True
        root = p.node.attachNewNode('lumen-' + what); root.setMat(geo.to_mat4(M, o))
        if what == 'sword':
            new = worlds_art.ready(p)
            lumen_art.arena(p, o, M, d) if new else lumen.arena(k)
            card = root.attachNewNode('card'); f, body = Builder(), Builder()
            lumen.card_frame(Kit(f), 2.0, 2.67); Kit(body).slab(0, 0.02, -1.335, 2.0, 0.09, 2.67, lumen.STONE_COL * 0.7)
            if new:
                lumen_art.card_frame(card, 2.0, 2.67)
            else:
                look.unlit(card.attachNewNode(f.node('frame'))); card.attachNewNode(body.node('body'))
            cm = CardMaker('cover'); cm.setFrame(-0.98, 0.98, -1.31, 1.31)
            cov = card.attachNewNode(cm.generate()); cov.setY(-0.035); cov.setTexture(self.cover_tex(max(GAMES, key=lambda g: g[5])[0])); look.unlit(cov)
            self._float(card, (0.7, 0.3, 3.05), 0.1, 6.0, 7)
            sword = root.attachNewNode('sword') if new else root.attachNewNode(models.hero_sword()); sword.setScale(0.92); sword.setR(180)
            if new:
                lumen_art.sword(sword)
            self._float(sword, (-1.05, -0.25, 4.15), 0.07, 5.0, 0)
            for side, x in ((-1, -2.6), (1, 2.85)):
                if new:
                    lumen_art.pointer(root, side, 1.4).setPos(x, 0.2, 3.05); continue
                a = Builder(); lumen.arrow(Kit(a), side, 1.4, with_heart=side > 0)
                look.unlit(root.attachNewNode(a.node('arrow'))).setPos(x, 0.2, 3.05)
            self._add(p, d, prompt, action, lab, 6.6, 4.8)
        else:
            new = worlds_art.ready(p)
            lumen_art.catalog(p, o, M) if new else lumen.monolith(k)
            hw, z0, z1 = lumen.SCREEN_BOX; tilt = math.degrees(math.atan2(lumen.MONO_D / 2 * lumen.MONO_IN, lumen.MONO_H))
            cm = CardMaker('icons'); cm.setFrame(-hw, hw, 0, z1 - z0)
            s = root.attachNewNode(cm.generate()); s.setPos(0, lumen.mono_front(z0) - (0.05 if new else 0.02), z0 + signature.SINK); s.setP(-tilt)
            s.setTexture(lumen.icon_sheet('assets/covers')); look.unlit(s)
            toy = root.attachNewNode(models.ship()); toy.setScale(0.25)
            toy.setPos(0, -2.75, signature.SINK + k.dip(0, -2.75) + 1.72)
            LerpHprInterval(toy, 14.0, (360, 0, 0), startHpr=(0, 0, 0)).loop()
            self._add(p, d, prompt, action, None, r=5.4)
        g = p.node.attachNewNode(gl.node(what + '-glow')); look.unlit(g)
        n = p.node.attachNewNode(k.metal.node(what + '-metal')); n.setShaderInput('metal', 0.6); n.setShaderInput('gloss', 0.8)
        print('lumen', what, 'triangles', gl.tris() + k.metal.tris())

    def _float(self, n, pos, lift, secs, turn):
        """a slow rise and fall, and a small turn, for something that hangs in the air"""
        lo, hi = Point3(*pos), Point3(pos[0], pos[1], pos[2] + lift); h = n.getHpr()
        n.setPos(lo)
        Sequence(LerpPosInterval(n, secs / 2, hi, startPos=lo, blendType='easeInOut'), LerpPosInterval(n, secs / 2, lo, startPos=hi, blendType='easeInOut')).loop()
        if turn:
            a, z = h + Vec3(turn, 0, 0), h - Vec3(turn, 0, 0)
            Sequence(LerpHprInterval(n, secs * 0.7, a, startHpr=z, blendType='easeInOut'), LerpHprInterval(n, secs * 0.7, z, startHpr=a, blendType='easeInOut')).loop()

    def _signature(self, p, k, key):
        """the landmark that is the door of its world (signature.py), with its metal parts and its pond; returns the door's distance"""
        k.R, k.font_path, k.metal, k.water, k.glass, k.glaze = p.R, self.font_path, Builder(), None, Builder(), Builder()
        dist = worlds_art.landmark(self, p, k, key) if worlds_art.ready(p) else signature.SIGNATURE[key](k)
        p.landmark_top = signature.TOP[key]
        if k.metal.P or k.metal.S:
            n = p.node.attachNewNode(k.metal.node('landmark-metal'))
            n.setShaderInput('metal', 0.6); n.setShaderInput('gloss', 0.8)
        if k.glaze.S:                              # glazed clay: a soft shine, no mirror
            p.node.attachNewNode(k.glaze.node('landmark-glaze')).setShaderInput('gloss', 0.7)
        self._moving(p, k, key)
        self._glass(p, k.glass)
        if k.water:
            V, F = k.water; V = np.asarray(k.o) + V @ np.asarray(k.M).T
            if self.simple:
                k.b.soft(V, F, self.SEA_COL[p.id], N=V / np.linalg.norm(V, axis=1)[:, None])
            else:
                w = look.water_skin(V, F); w.reparentTo(p.node)
                w.setShaderInput('pcenter', Vec3(p.center)); w.setShaderInput('waterCol', Vec3(*self.SEA_COL[p.id]))
                w.setShaderInput('skyCol', Vec3(*hexc(p.d['sky'][1])))
        return dist

    def _moving(self, p, k, key):
        """the parts of a landmark that move by themselves, all slowly: steam from the spout, the puzzle cube, the wind vane"""
        def part(name, build, at):
            b, m, gl = Builder(), Builder(), Builder(); q = Kit(b, gl, rng=np.random.default_rng(3)); q.metal, q.smooth = m, True; build(q)
            root = p.node.attachNewNode(name); root.setMat(geo.to_mat4(np.asarray(k.M), np.asarray(k.p(*at)))); turn = root.attachNewNode('turn')
            turn.attachNewNode(b.node('body')); look.unlit(turn.attachNewNode(gl.node('glow')))
            if m.S or m.P:
                n = turn.attachNewNode(m.node('metal')); n.setShaderInput('metal', 0.6); n.setShaderInput('gloss', 0.8)
            return turn
        if key == 'puzzle':
            turn = worlds_art.cube(p, k, fourworlds.CUBE_AT) if worlds_art.ready(p) else part('cube', fourworlds.cube, (0, 0, fourworlds.CUBE_AT))
            LerpHprInterval(turn, 60.0, (360, 0, 0), startHpr=(0, 0, 0)).loop()
        elif key == 'platformer':
            if worlds_art.ready(p):
                root = p.node.attachNewNode('vane'); root.setMat(geo.to_mat4(np.asarray(k.M), np.asarray(k.p(*k.vane)))); t = assets3d.place(root, 'sky_vane', (0, 0, 0))
            else:
                t = part('vane', fourworlds.vane, k.vane)
            Sequence(LerpHprInterval(t, 9.0, (28, 0, 0), startHpr=(-24, 0, 0), blendType='easeInOut'), LerpHprInterval(t, 11.0, (-24, 0, 0), startHpr=(28, 0, 0), blendType='easeInOut')).loop()
        elif key == 'cozy':
            self._steam(p, k.p(*k.spout), np.asarray(k.M))

    def _steam(self, p, at, M, n=7, size=1.0, rise=5.5, secs=9.0, col=(1.0, 0.95, 0.88), drift=1.6):
        """a slow column of soft puffs that rise, grow and fade; drift moves them along the local x"""
        root = p.node.attachNewNode('steam'); root.setMat(geo.to_mat4(M, np.asarray(at))); puff = glow_texture(64, (1, 1, 1))
        for i in range(n):
            cm = CardMaker('puff'); cm.setFrame(-1, 1, -1, 1); c = root.attachNewNode(cm.generate())
            c.setTexture(puff); c.setBillboardPointEye(); look.unlit(c); c.setTransparency(TransparencyAttrib.M_alpha); c.setDepthWrite(False); c.setBin('fixed', 21)

            def go(t, c=c, i=i):
                u = (t + i / n) % 1.0; a = 0.3 * math.sin(math.pi * min(1.0, u * 1.02)) ** 0.8 * (1 - 0.35 * u)
                c.setPos(drift * u ** 1.4 + 0.25 * size * math.sin(u * 6 + i), 0.2 * math.sin(u * 5 + i * 2), rise * u); c.setScale(size * (0.45 + 1.25 * u)); c.setColorScale(col[0], col[1], col[2], a)
            LerpFunc(go, duration=secs).loop()

    def _inlay(self, p, b):
        """Tessera's thin pale lines let into the ground: a ring around the pad and two lines that lead to the door"""
        d1 = self._landmark_dir(p); vd = np.asarray(p.pad_dir, float)
        ax = d1 - vd * (d1 @ vd); ax /= np.linalg.norm(ax); side = np.cross(vd, ax)
        end = math.acos(np.clip(d1 @ vd, -1, 1)) * p.R - 5.0

        def line(pts, w=0.07):
            V = []
            P = [q / np.linalg.norm(q) for q in pts]; P = [q * (p.terrain.height(q) + 0.035) for q in P]
            for i, q in enumerate(P):
                t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; s = np.cross(t, q); s /= np.linalg.norm(s)
                V += [q - s * w, q + s * w]
            F = [f for i in range(len(P) - 1) for f in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]
            V = np.array(V); b.soft(V, np.array(F), hexc(p.d['ground'][3]), N=V / np.linalg.norm(V, axis=1)[:, None])
        for x in (-1.3, 1.3):
            line([vd * p.R + ax * y + side * x for y in np.arange(5.0, end, 0.5)])
        for r in (4.9, 5.4):
            line([vd * p.R + (ax * math.cos(a) + side * math.sin(a)) * r for a in np.linspace(0, math.tau, 65)])

    def _n_places(self, p):
        kind = p.d['kind']
        return max(1, {'genre': len([g for g in GAMES if g[3] == p.d.get('genre')]) + 1, 'home': 4, 'discovery': 5, 'shop': 0}.get(kind, len(DEV_TOOLS)))

    def _gap(self, p):
        return 0.6 + 0.5 / self._n_places(p) * math.tau

    def _landmark_dir(self, p):
        # far side of the ring, half way between two places, so nothing stands between the pad and the building's door
        n = self._n_places(p)
        ring = 0.27 * (30.0 / p.R) ** 0.5
        return self._frame_at(p, ring * 1.85, 0.6 + (n // 2 + 0.5) / n * math.tau)

    def _hall_door(self, p, M, o, dist, key):
        """the building's front door: walk up and press E to go inside"""
        from .data import CITY_NAMES, HALLS
        name = CITY_NAMES.get(key) or HALLS[key][0]
        pt = np.asarray(o) - M[:, 1] * dist
        dd = pt / np.linalg.norm(pt)
        Md = self._facing_basis(p, dd)
        here = dd * p.terrain.height(dd)
        front = here - Md[:, 1] * 1.4
        p.interactables.append(Interactable(p.center + geo.to_vec3(front + dd * 1.2), f'Enter {name}', ('hall', key), p, 3.0))
        p.hall_key = key
        p.hall_door = (p.center + geo.to_vec3(here - Md[:, 1] * 3.2), dd)
        p.hall_look = p.center + geo.to_vec3(here + dd * 1.9)

    def _genre_sign(self, p):
        up = Vec3(0, 0, 1)
        top = self.root.attachNewNode('sign')
        top.setPos(p.center + up * (p.atmo_top + p.R * 0.25))
        tn = TextNode('genre'); tn.setText(p.d['title'].upper()); tn.setFont(self.font); tn.setAlign(TextNode.A_center)
        r, g, bb = hexc(p.d['atmo']); tn.setTextColor(min(1, r * 1.1), min(1, g * 1.1), min(1, bb * 1.1), 1)
        tn.setShadow(0.06, 0.06); tn.setShadowColor(0, 0, 0, 0.7)
        t = top.attachNewNode(tn); t.setScale(p.R * 0.2)
        sub = TextNode('name'); sub.setText(p.d['name']); sub.setFont(self.font); sub.setAlign(TextNode.A_center); sub.setTextColor(0.97, 0.94, 0.88, 1)
        s2 = top.attachNewNode(sub); s2.setScale(p.R * 0.1); s2.setZ(-p.R * 0.17)
        top.setBillboardPointEye(); top.setLightOff(1); top.setFogOff(1); top.setBin('fixed', 20); top.setDepthWrite(False)
        p.sign = top

    def _sign_card(self, p, M, o, text, col):
        tex = self.text_texture(text, col)
        self._poster(p, M, o, tex, 2.1, 1.4)

    def text_texture(self, text, col):
        img = PNMImage(512, 340, 4); r, g, bb = hexc(col)
        img.fill(r, g, bb); img.alphaFill(1)
        from panda3d.core import PNMTextMaker
        tm = PNMTextMaker(self.font_path, 0); tm.setPixelSize(58 if len(text) < 14 else 44); tm.setAlign(TextNode.A_center)
        tm.setFg(LColor(0.97, 0.94, 0.88, 1))
        words = text.split(); lines = [text] if len(text) < 14 else [' '.join(words[:len(words) // 2 + len(words) % 2]), ' '.join(words[len(words) // 2 + len(words) % 2:])]
        for k, ln in enumerate(lines):
            tm.generateInto(ln, img, 256, int(185 + (k - (len(lines) - 1) / 2) * 64))
        t = Texture(text); t.load(img); return t

    def _fire(self, p, M, o):
        gb = Builder(); homestead.flames(Kit(Builder(), gb))
        root = p.node.attachNewNode('fire-place'); root.setMat(geo.to_mat4(M, np.asarray(o)))       # it flickers around its own foot
        if look.ACTIVE and hearth_art.ready(p):
            p.fire = look.flames(root.attachNewNode('fire'), ((0.0, 0.0, 0.2, 1.25, 1.35, 1.0), (-0.16, 0.1, 0.18, 0.8, 0.85, 5.3), (0.2, -0.08, 0.18, 0.75, 0.75, 9.1)))
        else:
            p.fire = look.unlit(root.attachNewNode(gb.node('fire')))
        cm = CardMaker('fireglow'); cm.setFrame(-1, 1, -1, 1)
        g = p.node.attachNewNode(cm.generate()); g.setPos(geo.to_vec3(np.asarray(o) + M[:, 2] * 1.0)); g.setScale(2.6)
        g.setBillboardPointEye(); g.setTexture(glow_texture(128, (1.0, 0.6, 0.25))); look.additive(g); g.setColorScale(1, 0.7, 0.4, 0.8)
        p.fire_pos = geo.to_vec3(np.asarray(o) + M[:, 2] * 1.5)

    # ---------------- queries ----------------
    def planet_at(self, pos):
        """the planet whose gravity holds pos, or None"""
        best, bd = None, 1e9
        for p in self.planets:
            dist = (pos - p.center).length()
            if dist < p.soi and dist / p.R < bd:
                best, bd = p, dist / p.R
        return best
