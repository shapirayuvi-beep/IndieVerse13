"""The look: one lighting shader for everything (sun with soft shadows, sky light, warm lamps, rim glow, haze),
water, nebula skies for the Discovery stages, and a small particle system."""
import math
import random
import numpy as np
from panda3d.core import (LVecBase3f, LVecBase4f, PTA_LVecBase3f, PTA_LVecBase4f, PTA_float, NodePath, Shader, Texture, SamplerState, FrameBufferProperties, WindowProperties, GraphicsPipe,
                          GraphicsOutput, OrthographicLens, Camera, BitMask32, Vec3, Vec4, Point3, LightAttrib, CardMaker,
                          TransparencyAttrib, ColorBlendAttrib, ClockObject)

SHADOW_MASK = BitMask32.bit(3)
SHADOW_SIZE = 2048
ACTIVE = False          # True once the world shader is on; the simple look on old graphics cards never turns it on

WORLD_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
uniform mat4 trans_model_to_clip_of_shadowcam;
uniform float swayAmt; uniform float osg_FrameTime;
in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec4 p3d_Color; in vec2 p3d_MultiTexCoord0;
out vec3 wpos; out vec3 wnrm; out vec4 vcol; out vec2 uv; out vec4 spos;
void main(){
  vec4 v = p3d_Vertex;
  if (swayAmt > 0.0) {
    // leaves (green, or warm autumn foliage) move a little in the wind; trunks and rocks stay put
    // (swayAmt under 0.75: halls and cities, where only what is marked as leaves moves, not every green thing)
    float a = p3d_Color.a;
    float leafy = a > 0.65 && a < 0.75 ? 1.0 : swayAmt > 0.75 ? smoothstep(0.03, 0.18, p3d_Color.g - max(p3d_Color.b, p3d_Color.r * 0.8)) : 0.0;
    if (a > 0.955 && a < 0.985) leafy = 0.0;               // the foot of a blade of grass stays in the ground
    vec3 wp = (p3d_ModelMatrix * v).xyz;
    float t = osg_FrameTime;
    // gusts travel over the land: the wind swells, leans everything the same way for a while, and calms down again
    float gust = 0.5 + 0.5 * sin(dot(wp, vec3(0.13, 0.10, 0.08)) - t * 0.75 + 1.5 * sin(dot(wp, vec3(-0.05, 0.07, 0.06)) + t * 0.17));
    gust *= gust;
    vec3 lean = vec3(sin(t * 1.3 + wp.x * 0.35 + wp.y * 0.2), cos(t * 1.1 + wp.y * 0.3), sin(t * 0.9 + wp.z * 0.3));
    vec3 flutter = sin(vec3(3.1, 2.7, 3.5) * t + wp.yzx * 2.3);
    v.xyz += (lean * (0.045 + 0.06 * gust) + vec3(0.6, 0.5, 0.4) * 0.10 * gust + flutter * 0.018 * (0.3 + gust)) * leafy * swayAmt;
  } else if (swayAmt < 0.0) {
    // clouds and floating islands: each rides up and down on its own slow wave
    vec3 q = v.xyz;
    v.xyz += normalize(q) * sin(osg_FrameTime * 0.45 + dot(q, vec3(0.071, 0.053, 0.063))) * 0.55 * -swayAmt;
  }
  gl_Position = p3d_ModelViewProjectionMatrix * v;
  wpos = (p3d_ModelMatrix * v).xyz;
  wnrm = mat3(p3d_ModelMatrix) * p3d_Normal;
  vcol = p3d_Color; uv = p3d_MultiTexCoord0;
  spos = trans_model_to_clip_of_shadowcam * vec4(v.xyz + p3d_Normal * 0.16, 1.0);
}"""

WORLD_FS = """#version 150
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
uniform vec3 camPos; uniform vec3 pcenter;
uniform vec3 skyCol; uniform vec3 bounceCol; uniform vec3 rimCol; uniform vec3 sunCol;
uniform float unlit; uniform float sunAmt; uniform float nightAmb;
uniform vec4 pl0p; uniform vec4 pl0c; uniform vec4 pl1p; uniform vec4 pl1c;
uniform vec4 pl2p; uniform vec4 pl2c; uniform vec4 pl3p; uniform vec4 pl3c;
uniform vec4 pl4p; uniform vec4 pl4c; uniform vec4 pl5p; uniform vec4 pl5c;
uniform vec3 fogCol; uniform float fogDens; uniform float airK;          // airK: how much far ground pales on top of the fog
uniform sampler2DShadow shadowMap; uniform float shadowOn;
uniform vec4 sunOv; uniform float gloss; uniform float grain;
uniform float metal; uniform float terrain; uniform float shadowTexel;
uniform float pRad; uniform float pAmp; uniform float seaLvl; uniform vec3 capCol; uniform vec3 sandCol; uniform vec3 rockTint;
uniform float osg_FrameTime; uniform float soft;
in vec3 wpos; in vec3 wnrm; in vec4 vcol; in vec2 uv; in vec4 spos;
out vec4 o;

vec3 lamp(vec4 p, vec4 c, vec3 n){
  if (c.r + c.g + c.b <= 0.0) return vec3(0.0);        // an empty slot
  vec3 d = p.xyz - wpos; float l = length(d); d /= max(l, 1e-4);
  float a = 1.0 / (1.0 + c.w * l * l);
  return c.rgb * a * clamp(dot(n, d) * 0.75 + 0.25, 0.0, 1.0);
}

float shadowAt(float ndl){
  vec3 sp = spos.xyz / spos.w * 0.5 + 0.5;
  if (sp.x < 0.002 || sp.x > 0.998 || sp.y < 0.002 || sp.y > 0.998 || sp.z > 0.999 || sp.z < 0.0) return 1.0;
  float t = shadowTexel; float b = 0.0010 + 0.0030 * (1.0 - clamp(ndl, 0.0, 1.0));   // more bias on surfaces turned from the sun (no speckles)
  // nine soft taps (a rotated grid) for smooth shadow edges; the four corners first: if they agree this is no edge
  vec3 q = vec3(sp.xy, sp.z - b); vec2 u1 = vec2(1.2, 0.6) * t; vec2 u2 = vec2(0.6, -1.2) * t;
  float s = texture(shadowMap, q + vec3(u1, 0.0)) + texture(shadowMap, q - vec3(u1, 0.0)) + texture(shadowMap, q + vec3(u2, 0.0)) + texture(shadowMap, q - vec3(u2, 0.0));
  if (s > 0.01 && s < 3.99) {
    vec2 v1 = vec2(0.9, -0.3) * t; vec2 v2 = vec2(0.3, 0.9) * t;
    s = (s + texture(shadowMap, q) + texture(shadowMap, q + vec3(v1, 0.0)) + texture(shadowMap, q - vec3(v1, 0.0)) + texture(shadowMap, q + vec3(v2, 0.0)) + texture(shadowMap, q - vec3(v2, 0.0))) / 9.0;
  } else s *= 0.25;
  vec2 e = min(sp.xy, 1.0 - sp.xy);
  float edge = smoothstep(0.0, 0.08, min(e.x, e.y));
  return mix(1.0, s, edge);
}

float hsh(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p){
  vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hsh(i), hsh(i + vec3(1,0,0)), f.x), mix(hsh(i + vec3(0,1,0)), hsh(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(hsh(i + vec3(0,0,1)), hsh(i + vec3(1,0,1)), f.x), mix(hsh(i + vec3(0,1,1)), hsh(i + vec3(1,1,1)), f.x), f.y), f.z);
}

// tilt the normal by the slope of a height h between neighbouring pixels. The slope is limited, and fades where the
// surface is seen edge-on or one pixel covers a long stretch of it: there the slope means nothing
vec3 dented(vec3 n, float h, float amt) {
  vec3 dx = dFdx(wpos); vec3 dy = dFdy(wpos);
  vec3 r1 = cross(dy, n); vec3 r2 = cross(n, dx); float det = dot(dx, r1);
  vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2) / max(abs(det), 1e-9) * amt;
  g *= min(1.0, 0.9 / max(length(g), 1e-4)) * smoothstep(0.04, 0.2, abs(dot(normalize(cross(dx, dy) + 1e-12), normalize(camPos - wpos))))
       * (1.0 - smoothstep(0.12, 0.4, max(length(dx), length(dy))));
  return normalize(n - g);
}
void main(){
  vec4 base = vcol * texture(p3d_Texture0, uv) * p3d_ColorScale;
  if (unlit > 0.5) { o = base; return; }
  // gentle variation in the surface colour (dust, wear, sun-bleach) so big flat areas never look plastic
  // on a planet the noise is measured from its centre: a plain mod(wpos) jumps where a world axis crosses the planet
  vec3 mp = pRad > 0.0 ? wpos - pcenter + 400.0 : mod(wpos, 997.0);
  float dist = length(camPos - wpos);
  float mat = vcol.a > 0.95 || vcol.a < 0.65 ? 0.0 : floor((1.0 - vcol.a) * 10.0 + 0.5);    // 1 stone, 2 wood, 3 leaves (organic.py)
  if (mat > 0.5) base.a /= vcol.a;
  float var = vnoise(mp * 0.45);
  if (mat < 0.5) var = var * 0.6 + vnoise(mp * 0.09) * 0.4;       // the grain of a material takes the place of the broad stains
  base.rgb *= mix(1.0, 0.86 + 0.28 * var, grain);
  vec3 V = normalize(camPos - wpos);
  vec3 n = wnrm; float nl = length(n); n = nl > 0.001 ? n / nl : V;
  if (!gl_FrontFacing) n = -n;
  vec3 L = sunOv.w > 0.5 ? normalize(sunOv.xyz) : normalize(-wpos);
  vec3 up = normalize(wpos - pcenter);
  float gloss2 = gloss;
  if (mat > 0.5) {
    // the grain of stone, bark and leaves: one noise, stretched and cut differently, that both paints and dents the surface
    float near = 1.0 - smoothstep(12.0, 60.0, dist);
    float hh; float dent;
    // around the thing (tang) and up along it (tall), measured on the planet or in a room
    float tall = pRad > 0.0 ? length(wpos - pcenter) - pRad : mp.z;
    vec3 tang = pRad > 0.0 ? up * pRad + 400.0 : vec3(mp.xy, 0.0);
    if (mat < 1.5) {
      hh = vnoise(tang * 1.1 + vec3(1.3, 1.1, 0.9) * tall);          // squeezed along the height, so it reads as layers
      float crack = (1.0 - smoothstep(0.0, 0.05, abs(hh - 0.47))) * smoothstep(0.5, 0.75, var);   // a crack here and there, never a net
      base.rgb *= 0.84 + 0.32 * hh - 0.28 * crack * near;
      hh = hh * 0.8 - crack * 0.1; dent = 0.2; gloss2 = 0.03;
    } else if (mat < 2.5) {
      hh = vnoise(tang * 5.0 + vec3(0.5, 0.4, 0.3) * tall); hh = abs(hh - 0.5) * 2.0;
      base.rgb *= mix(1.0, 0.62 + 0.75 * hh, 0.35 + 0.65 * near);
      dent = 0.09; gloss2 = 0.05;
    } else {
      hh = smoothstep(0.2, 0.8, vnoise(mp * 5.2));
      base.rgb *= mix(1.0, 0.76 + 0.42 * hh, 0.3 + 0.7 * near);
      dent = 0.1; gloss2 = 0.03;
    }
    n = dented(n, hh, dent * near);
  }
  if (terrain > 0.0) {
    // planet ground: rock shows through on steep slopes, small hollows hold shade, and the surface gets a fine
    // bumpy relief that catches the low sun
    float slope = 1.0 - clamp(dot(n, up), 0.0, 1.0);
    float rock = smoothstep(0.22, 0.5, slope + (var - 0.5) * 0.25) * terrain;
    vec3 rockCol = vec3(dot(base.rgb, vec3(0.3, 0.5, 0.2))) * vec3(0.82, 0.78, 0.74) + base.rgb * 0.25;
    if (pRad > 0.0) rockCol = mix(rockCol, rockTint * 1.18, 0.6);      // each world's own stone colour
    // the rock is laid down in layers: soft bands of lighter and darker, warmer and cooler stone that follow the height
    float hr = length(wpos - pcenter);
    float wob = vnoise(mp * 0.22) * 2.4;
    float layer = mix(0.1, sin(hr * 2.1 + wob * 0.3), airK);              // bands stay level, with only a gentle wave
    rockCol *= 0.88 + 0.18 * smoothstep(-0.35, 0.55, layer);
    rockCol = mix(rockCol, rockCol * vec3(1.1, 0.96, 0.86), smoothstep(0.55, 0.75, fract(hr * 0.31 + wob * 0.12)) * 0.7);
    base.rgb = mix(base.rgb, rockCol, rock * 0.75);
    if (pRad > 0.0) {
      float hN = (hr - pRad) / max(pRad * pAmp, 0.01);
      // a pale band of sand just above the water line
      if (seaLvl > 0.0) {
        float bch = (1.0 - smoothstep(0.12, 0.75, hr - seaLvl - (var - 0.5) * 0.3)) * (1.0 - rock * 0.7);
        base.rgb = mix(base.rgb, sandCol * (0.92 + 0.16 * var), bch * 0.8);
        if (hr - seaLvl < 0.4) {
        // a thin line of foam where the water laps the shore, breathing in and out with the waves
        float dz = hr - seaLvl;
        float lap = 0.06 + 0.07 * sin(osg_FrameTime * 1.3 + vnoise(mp * 0.7) * 6.0);
        float foam = smoothstep(-0.28, -0.08, dz - lap) * (1.0 - smoothstep(0.0, 0.1, dz - lap));
        foam *= 0.55 + 0.45 * vnoise(mp * 3.1 + vec3(osg_FrameTime * 0.4));
        base.rgb = mix(base.rgb, vec3(0.96, 0.97, 0.95), clamp(foam, 0.0, 1.0) * 0.85);
        }
      }
    }
    float cav = vnoise(mp * 1.9) * 0.5 + vnoise(mp * 4.3) * 0.5;
    float fadeC = 1.0 - smoothstep(20.0, 70.0, dist);    // fine speckle fades out with distance (no shimmer from orbit)
    base.rgb *= mix(1.0, 0.82 + 0.3 * cav, 0.7 * terrain * mix(0.25, 1.0, fadeC) * (1.0 - 0.75 * rock));
    if (pRad > 0.0) {
      // only the tops of the high ranges catch a pale cap (snow, salt, crystal dust or bleached stone, by world);
      // it settles on the gentler ledges and leaves the steep faces as bare layered rock
      float hN = (hr - pRad) / max(pRad * pAmp, 0.01);
      float capk = smoothstep(3.6, 4.8, hN + (var - 0.5) * 0.7) * (1.0 - smoothstep(0.35, 0.7, slope) * 0.75);
      base.rgb = mix(base.rgb, capCol * (0.95 + 0.08 * var), capk * 0.9);
    }
    // small dents that catch the low sun, taken from the way the noise changes between neighbouring pixels
    float h0 = vnoise(mp * 1.3) + 0.35 * cav;
    float fadeB = 1.0 - smoothstep(16.0, 50.0, dist);
    n = dented(n, h0, (0.34 + 0.12 * rock) * terrain * fadeB);
  }
  float elev = dot(up, L);
  float day = smoothstep(-0.16, 0.24, elev);
  // the sun turns warm and golden near sunrise and sunset
  vec3 sunT = sunCol * mix(vec3(1.0, 0.58, 0.36), vec3(1.0), smoothstep(-0.04, 0.42, elev));
  float ndl = dot(n, L);
  // a painted light ramp: lit faces read as one soft warm plane, shaded faces as another, with a gentle edge
  // between them (handcrafted look instead of a plastic gradient)
  float diff = smoothstep(-0.05, 0.42, ndl) * 0.78 + clamp(ndl, 0.0, 1.0) * 0.22;
  float sh = shadowOn > 0.5 && ndl > -0.25 && day > 0.0 ? shadowAt(ndl) : 1.0;      // no need to look where the sun cannot reach
  vec3 sun = sunT * diff * day * sh * sunAmt * (1.0 - 0.45 * metal);
  float hemi = dot(n, up) * 0.5 + 0.5;
  vec3 amb = mix(bounceCol, skyCol, hemi) * mix(nightAmb, 1.0, day * sunAmt);
  // shade is cool, light is warm: where the sun does not reach, the ambient leans toward blue-violet
  float litK = clamp(diff * sh, 0.0, 1.0) * day * sunAmt;
  amb *= mix(vec3(0.86, 0.92, 1.14), vec3(1.0), litK);
  // a thin warm band where light turns into shade (the terminator glow of a low sun)
  sun += sunT * 0.16 * (smoothstep(-0.25, 0.0, ndl) - smoothstep(0.0, 0.3, ndl)) * day * sunAmt * sh;
  vec3 lp = lamp(pl0p, pl0c, n) + lamp(pl1p, pl1c, n) + lamp(pl2p, pl2c, n) + lamp(pl3p, pl3c, n) + lamp(pl4p, pl4c, n) + lamp(pl5p, pl5c, n);
  float rim = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 3.0);
  vec3 rimc = rimCol * rim * (0.3 + 0.7 * day);
  vec3 Hh = normalize(L + V);
  float sp = pow(max(dot(n, Hh), 0.0), mix(40.0, 90.0, metal)) * gloss2 * (0.4 + 0.6 * pow(1.0 - max(dot(n, V), 0.0), 2.0) * 2.0) * (1.0 + 2.5 * metal);
  vec3 col = base.rgb * (sun + amb + lp) + rimc * (base.rgb * 0.6 + 0.12) + sunT * sp * day * sh * sunAmt * mix(vec3(1.0), base.rgb * 1.5 + 0.2, metal);
  if (metal > 0.0) {
    // metal mirrors its surroundings: the sky above, the ground or deep space below, brighter at grazing angles
    vec3 R = reflect(-V, n);
    float ru = dot(R, up);
    vec3 env = mix(bounceCol * 0.8, skyCol * 1.5 + rimCol * 0.4, smoothstep(-0.3, 0.7, ru));
    float fr = 0.12 + 0.88 * pow(1.0 - max(dot(n, V), 0.0), 5.0);
    col += env * metal * fr * (base.rgb * 0.8 + 0.25);
  }
  if (soft > 0.0) {
    // out on the planets: strong sun bends over gently and keeps its hue, so sunlit sand stays sand and never turns white
    float m = max(max(col.r, col.g), max(col.b, 1e-4));
    float m2 = m < 0.6 ? m : 0.6 + 0.32 * (1.0 - exp(-(m - 0.6) / 0.6));
    vec3 c2 = col * (m2 / m);
    c2 = mix(c2, vec3(m2), 0.34 * smoothstep(0.75, 1.9, m));       // the brightest light bleaches the paint a little
    col = mix(col, c2, soft * (1.0 - 0.6 * metal));
  }
  // soft filmic shoulder so bright warm light never clips flat
  col = col / (1.0 + max(col - 1.0, 0.0) * 0.6);
  float thick = 1.0;                                                         // the air lies thicker in the low places, thinner on the hills
  if (pRad > 0.0 && fogDens > 0.0) thick = 0.72 + 1.15 * exp(-max(length(wpos - pcenter) - pRad + 1.0, 0.0) * 0.30);
  float f = 1.0 - exp(-length(camPos - wpos) * fogDens * thick);
  // the haze glows on the side where the sun is (light scattered in the air)
  vec3 fc = fogCol + sunT * 0.3 * pow(max(dot(-V, L), 0.0), 6.0) * day;
  col = mix(col, fc, clamp(f, 0.0, 1.0));
  if (terrain > 0.0 && fogDens > 0.0) {
    // air between you and the far ground: distant ridges turn lighter and lean toward the colour of the horizon, so
    // the ranges sit behind the landmarks in layers
    float aer = smoothstep(30.0, 95.0, length(camPos - wpos)) * 0.5 * airK;
    col = mix(col, fc * 1.12 + 0.03, aer);
  }
  o = vec4(col, base.a);
}"""

DEPTH_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex; in vec2 p3d_MultiTexCoord0; out vec2 uv;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; uv = p3d_MultiTexCoord0; }"""
DEPTH_FS = """#version 150
uniform sampler2D p3d_Texture0; in vec2 uv; out vec4 o;
void main(){ if (texture(p3d_Texture0, uv).a < 0.5) discard; o = vec4(1.0); }        // leaves throw the shade of leaves, not of cards"""

WATER_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex;
out vec3 wpos;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; wpos = (p3d_ModelMatrix * p3d_Vertex).xyz; }"""
WATER_FS = """#version 150
uniform vec3 camPos; uniform vec3 pcenter; uniform vec3 waterCol; uniform vec3 skyCol; uniform vec3 fogCol; uniform float fogDens;
uniform vec3 sunCol; uniform float osg_FrameTime;
in vec3 wpos; out vec4 o;
float h3(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
void main(){
  float t = osg_FrameTime;
  vec3 up = normalize(wpos - pcenter);
  vec3 a1 = normalize(cross(up, vec3(0.0, 0.0, 1.0) + vec3(0.001, 0.0, 0.0)));
  vec3 a2 = cross(up, a1);
  vec2 q = vec2(dot(wpos, a1), dot(wpos, a2));
  // four wave trains in different directions and sizes; their slopes tilt the surface
  vec2 g = vec2(0.0);
  float far = length(camPos - wpos);
  q += 0.9 * sin(q.yx * vec2(0.41, 0.33) + t * vec2(0.13, -0.11)) + 0.35 * sin(q.yx * vec2(1.13, 0.97) + 2.0);   // bent wave fronts, so no grid shows
  // the waves come in groups: patches of livelier and calmer water wander over the sea
  float grp = 0.75 + 0.45 * sin(dot(q, vec2(0.21, 0.13)) + t * 0.22) * sin(dot(q, vec2(-0.11, 0.24)) - t * 0.17);
  vec4 dirs[4] = vec4[4](vec4(1.0, 0.2, 0.9, 1.3), vec4(-0.4, 1.0, 1.7, 1.0), vec4(0.7, -0.8, 3.1, 1.7), vec4(-0.35, -0.94, 4.7, 2.3));
  for (int i = 0; i < 4; i++) {
    vec2 d = normalize(dirs[i].xy); float k = dirs[i].z; float sp = dirs[i].w;
    float ph = dot(q, d) * k + t * sp;
    g += d * cos(ph) * (0.062 / sqrt(k)) * grp / (1.0 + far * k * 0.022);     // small waves melt together far away
  }
  vec3 n = normalize(up - a1 * g.x - a2 * g.y);
  vec3 V = normalize(camPos - wpos); vec3 L = normalize(-wpos);
  float elev = dot(up, L);
  float day = smoothstep(-0.16, 0.24, elev);
  vec3 sunT = sunCol * mix(vec3(1.0, 0.58, 0.36), vec3(1.0), smoothstep(-0.04, 0.42, elev));
  float fres = 0.04 + 0.96 * pow(1.0 - max(dot(n, V), 0.0), 5.0);
  vec3 R = reflect(-V, n);
  vec3 refl = mix(skyCol * 1.5, skyCol * 2.2 + sunT * 0.15, smoothstep(0.0, 0.5, dot(R, up))) * (0.35 + 0.65 * day);
  float sd = max(dot(R, L), 0.0);
  // a sharp sun highlight and a scatter of glints around it
  // (each glint swells and fades on its own slow beat, so the water sparkles without blinking)
  float seed = h3(floor(wpos * 6.0));
  float glint = pow(0.5 + 0.5 * sin(t * (0.9 + seed) + seed * 97.0), 10.0) * smoothstep(0.35, 0.8, fract(seed * 7.3)) * pow(sd, 30.0);
  vec3 spec = sunT * (pow(sd, 260.0) * 3.0 + pow(sd, 40.0) * 0.18 + glint * 1.2) * day;
  float diff = clamp(dot(n, L) * 0.6 + 0.4, 0.0, 1.0) * (0.25 + 0.75 * day);
  vec3 deep = waterCol * (0.3 + 0.8 * diff);
  vec3 col = mix(deep, refl, fres * 0.85) + spec;
  float f = 1.0 - exp(-length(camPos - wpos) * fogDens);
  col = mix(col, fogCol, clamp(f, 0.0, 1.0));
  o = vec4(col, mix(0.7, 0.97, fres));
}"""

NEBULA_VS = WATER_VS
NEBULA_FS = """#version 150
uniform sampler2D stars; uniform vec3 camPos; uniform vec3 c1; uniform vec3 c2; uniform vec3 c3; uniform float osg_FrameTime;
in vec3 wpos; out vec4 o;
float h(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float noise(vec3 p){
  vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(h(i), h(i + vec3(1,0,0)), f.x), mix(h(i + vec3(0,1,0)), h(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(h(i + vec3(0,0,1)), h(i + vec3(1,0,1)), f.x), mix(h(i + vec3(0,1,1)), h(i + vec3(1,1,1)), f.x), f.y), f.z);
}
float fbm(vec3 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a * noise(p); p = p * 2.03 + 1.7; a *= 0.5; } return s; }
void main(){
  vec3 d = normalize(wpos - camPos);
  vec2 uv = vec2(atan(d.y, d.x) / 6.2831853 + 0.5, asin(clamp(d.z, -1.0, 1.0)) / 3.14159265 + 0.5);
  vec3 sp = texture(stars, uv * vec2(2.0, 1.0)).rgb;
  float t = osg_FrameTime * 0.015;
  float a = fbm(d * 2.2 + vec3(t, 0.0, -t));
  float b = fbm(d * 4.5 - vec3(0.0, t * 1.5, 0.0) + a);
  float band = exp(-pow(d.z * 2.2 - 0.3 + (a - 0.5) * 1.4, 2.0));
  vec3 col = c1 * 0.35 + mix(c2, c3, smoothstep(0.35, 0.75, b)) * pow(b, 2.2) * band * 1.8;
  col += c3 * pow(max(a - 0.45, 0.0) * 2.0, 3.0) * 0.6;
  col += sp * 1.2;
  o = vec4(col, 1.0);
}"""


def world_shader():
    return Shader.make(Shader.SL_GLSL, WORLD_VS, WORLD_FS)


def _textured_fs():
    """the world shader with painted images on top: the same sun, shade, lamps and haze, but the bumps, the hollows and
    the shine come from images baked in Blender (assets3d.py) instead of the painted-on noise"""
    def swap(src, old, new):
        assert src.count(old) == 1, old          # a change in WORLD_FS must not switch the images off silently
        return src.replace(old, new)
    fs = swap(WORLD_FS, 'uniform float unlit;', 'flat in vec4 vturn; uniform sampler2D nrmTex; uniform sampler2D ormTex; uniform mat4 p3d_ModelMatrix; uniform vec4 repaint;\nuniform float unlit;')
    fs = swap(fs, '  vec3 L = sunOv.w', """  vec4 orm = texture(ormTex, uv);       // z of the direction rides in its last channel (tools/build_art.py)
  n = vec3(texture(nrmTex, uv).rg, orm.a) * 2.0 - 1.0;
  n += 2.0 * cross(vturn.xyz, cross(vturn.xyz, n) + vturn.w * n);           // how this piece of a joined mesh was turned (melt.py)
  n = normalize(mat3(p3d_ModelMatrix) * n);
  vec3 L = sunOv.w""")
    fs = swap(fs, '  float gloss2 = gloss;', """  float gloss2 = 0.5 * (1.0 - orm.g) * (1.0 - orm.g) + 0.5 * orm.b * (1.0 - orm.g); float metal = 0.7 * orm.b;""")
    fs = swap(fs, 'uniform float metal; ', '')
    fs = swap(fs, '  if (unlit > 0.5)', '  if (repaint.a > 0.0) { float bare = repaint.a > 2.0 ? smoothstep(0.30, 0.60, texture(ormTex, uv).b) : 0.0; base.rgb = mix(base.rgb, repaint.rgb * dot(base.rgb, vec3(0.3, 0.5, 0.2)) / (repaint.a > 2.0 ? repaint.a - 2.0 : repaint.a), 0.94 * (1.0 - bare)); }\n  if (unlit > 0.5)')
    # the images already hold the stains and the grain: leave the noise out, it costs more than the images do
    a, b = fs.index('  float mat = vcol.a'), fs.index('  vec3 V = normalize(camPos - wpos);')
    fs = fs[:a] + fs[b:]
    a, b = fs.index('  if (mat > 0.5) {\n    // the grain'), fs.index('  float elev = dot(up, L);')
    fs = fs[:a] + fs[b:]
    fs = swap(fs, '  vec3 lp = lamp(', '  amb *= orm.r; sun *= 0.65 + 0.35 * orm.r;\n  vec3 lp = lamp(')
    return fs


def _turned_vs():
    """the world's vertex shader, handing on the turn of each piece of a joined mesh; a model by itself has no such column and reads (0, 0, 0, 1), no turn"""
    a, b = 'out vec3 wpos;', 'void main(){'
    assert WORLD_VS.count(a) == 1 and WORLD_VS.count(b) == 1
    return WORLD_VS.replace(a, 'in vec4 turn; flat out vec4 vturn; ' + a).replace(b, b + ' vturn = turn;')


def _stony_fs():
    """the textured shader for landmarks as big as a house: near the eye the grain of real stone (the ground's rock image, laid on from three sides) joins their own image"""
    fs = _textured_fs()
    a = '  vec3 L = sunOv.w'; assert fs.count(a) == 1 and fs.count('uniform vec4 repaint;') == 1
    fs = fs.replace('uniform vec4 repaint;', 'uniform vec4 repaint; uniform sampler2D grainTex;')
    return fs.replace(a, '''  float gd = length(camPos - wpos); float stony = (1.0 - smoothstep(14.0, 34.0, gd)) * (1.0 - smoothstep(0.1, 0.4, orm.b));
  if (stony > 0.01) {
    vec3 q = (wpos - pcenter) / 2.3; vec3 w = pow(abs(n), vec3(5.0)); w /= w.x + w.y + w.z;
    vec4 g = texture(grainTex, q.yz) * w.x + texture(grainTex, q.zx) * w.y + texture(grainTex, q.xy) * w.z;
    base.rgb *= mix(1.0, clamp(dot(g.rgb, vec3(0.3, 0.55, 0.15)) / 0.458, 0.45, 1.6), 0.75 * stony);
    n = dented(n, g.a * 0.05, stony * (1.0 - smoothstep(5.0, 14.0, gd)));
  }
''' + a)


def stony_shader():
    """like textured_shader, for the great stone landmarks; give the node grainTex too"""
    return _make('stony', _stony_fs, _turned_vs)


def textured_shader():
    """for models with baked images (see _textured_fs); give the node nrmTex and ormTex"""
    global _TEXTURED
    if _TEXTURED is None:
        _TEXTURED = Shader.make(Shader.SL_GLSL, _turned_vs(), _textured_fs())
    return _TEXTURED


_TEXTURED = None


def _cut(src, a, b, new=''):
    i, j = src.index(a), src.index(b)
    assert i < j and src.count(a) == 1 and src.count(b) == 1, a
    return src[:i] + new + src[j:]


def _leaf_fs():
    """leaves and grass: cut out by the picture's see-through part, never flipped (the normals point out of the crown), and with
    the sun shining through them from behind"""
    fs = _cut(WORLD_FS, '  // gentle variation in the surface colour', '  vec3 V = normalize(camPos - wpos);', '''  vec2 px = fwidth(uv * 1024.0);
  if (base.a / vcol.a * (1.0 + 0.22 * log2(max(1.0, max(px.x, px.y)))) < 0.5) discard;      // small far leaves keep their size
''')
    fs = _cut(fs, '  if (!gl_FrontFacing) n = -n;', '  vec3 L = sunOv.w')
    fs = _cut(fs, '  if (mat > 0.5) {\n    // the grain', '  float elev = dot(up, L);')
    # leaves lie many layers deep, so each has to be cheap: two shadow looks, and no shine
    fs = _cut(fs, '  // nine soft taps', '  vec2 e = min(sp.xy', '  float s = 0.5 * (texture(shadowMap, vec3(sp.xy + 0.7 * t, sp.z - b)) + texture(shadowMap, vec3(sp.xy - 0.7 * t, sp.z - b)));\n')
    fs = _cut(fs, '  vec3 Hh = normalize(L + V);', '  vec3 col = base.rgb * (sun', '  float sp = 0.0;\n')
    a = '  vec3 lp = lamp('
    assert fs.count(a) == 1
    fs = fs.replace('ndl > -0.25 && ', '')              # light shines through a leaf from behind, so its shade counts on both sides
    return fs.replace(a, '  sun += sunT * vec3(0.62, 0.72, 0.22) * pow(clamp(dot(-V, L), 0.0, 1.0), 3.0) * (0.25 + 0.75 * sh) * day * sunAmt * 0.8;\n' + a).replace('float gloss2 = gloss;', 'float gloss2 = 0.03;').replace('o = vec4(col, base.a);', 'o = vec4(col, 1.0);')


def _ground_fs():
    """the ground of Hearth: images of meadow, earth and rock laid on from three sides, and paths worn between the places"""
    fs = WORLD_FS.replace('uniform float unlit;', '''uniform sampler2D grassTex; uniform sampler2D soilTex; uniform sampler2D rockTex; uniform vec4 pathA[8]; uniform vec4 pathB[8]; uniform vec4 tintG; uniform vec4 tintS; uniform vec4 tintR;
uniform float unlit;''', 1)
    fs = fs.replace('void main(){', '''vec3 dyed(vec3 c, vec4 t){ return mix(c, vec3(dot(c, vec3(0.3, 0.55, 0.15))), t.w) * t.rgb; }      // one set of images serves several worlds
vec4 sides(sampler2D t, vec3 q, vec3 dx, vec3 dy, vec3 w){
  vec4 c = vec4(0.0);
  if (w.x > 0.01) c += textureGrad(t, q.yz, dx.yz, dy.yz) * w.x;
  if (w.y > 0.01) c += textureGrad(t, q.zx, dx.zx, dy.zx) * w.y;
  if (w.z > 0.01) c += textureGrad(t, q.xy, dx.xy, dy.xy) * w.z;
  return c;
}
float trodden(vec3 u, float wob){
  float k = 0.0;
  for (int i = 0; i < 8; i++) {
    if (pathA[i].w < 0.0) continue;
    vec3 a = pathA[i].xyz; vec3 e = pathB[i].xyz - a;              // the nearest place on the straight line, put back on the globe
    float d = length(u - normalize(a + e * clamp(dot(u - a, e) / max(dot(e, e), 1e-6), 0.0, 1.0))) * pRad;
    k = max(k, 1.0 - smoothstep(pathA[i].w - 0.35, pathA[i].w + 0.75, d + wob));
  }
  return k;
}
void main(){''', 1)
    a, b = '    float cav = vnoise(mp * 1.9)', '  float elev = dot(up, L);'
    return _cut(fs, a, b, '''    // the images: the meadow keeps the broad drifts of colour that the planet's mesh carries
    vec3 q = (wpos - pcenter) / 2.6; vec3 dx = dFdx(q); vec3 dy = dFdy(q); vec3 w = max(pow(abs(up), vec3(8.0)) - 0.004, 0.0); w /= w.x + w.y + w.z;
    float nearT = 1.0 - smoothstep(30.0, 90.0, dist);
    vec4 g1 = sides(grassTex, q, dx, dy, w);
    float mixN = smoothstep(0.35, 0.65, wob / 2.4);
    if (mixN > 0.02) g1 = mix(g1, sides(grassTex, q.yzx * 0.63 + 0.37, dx.yzx * 0.63, dy.yzx * 0.63, w.yzx), mixN);        // a second scale hides the repeat
    g1.rgb = dyed(g1.rgb, tintG);
    float trod = trodden(up, (var - 0.5) * 0.9 + (g1.a - 0.4) * 0.7);
    trod = max(trod, 1.0 - smoothstep(4.9, 6.1, acos(clamp(dot(up, pathA[0].xyz), -1.0, 1.0)) * pRad + (g1.a - 0.4) * 1.1 + (var - 0.5)));
    float bald = smoothstep(0.70, 0.80, vnoise(mp * 0.55 + 9.0) * 0.8 + 0.2 * (1.0 - g1.a)) * 0.75;
    float hrs = hr - seaLvl; float beach = seaLvl > 0.0 ? 1.0 - smoothstep(0.3, 1.0, hrs) : 0.0;
    vec3 broad = base.rgb / max(dot(base.rgb, vec3(0.3, 0.5, 0.2)), 0.05);
    float lumB = dot(base.rgb, vec3(0.3, 0.5, 0.2));
    vec3 mead = g1.rgb * mix(vec3(1.0), broad, 0.30) * (0.46 + 0.8 * lumB) * vec3(1.04, 1.0, 0.98);
    mead *= mix(vec3(0.74, 0.84, 0.74), vec3(1.12, 1.04, 0.92), smoothstep(0.25, 0.75, 0.6 - 0.25 * wob + var * 0.4));       // cooler hollows, sun-dried rises
    float hgt = g1.a * 0.6; vec3 surf = mead;
    float so = clamp(max(trod, bald) * (1.0 - rock), 0.0, 1.0);
    if (so > 0.01) {
      vec4 s1 = sides(soilTex, q * 0.9, dx * 0.9, dy * 0.9, w); float k = smoothstep(0.25, 0.6, so + (s1.a - g1.a) * 0.35);
      surf = mix(surf, dyed(s1.rgb, tintS) * (0.95 + 0.2 * var), k); hgt = mix(hgt, s1.a, k);
    }
    if (rock > 0.01) {
      vec3 wr = pow(abs(n), vec3(5.0)); wr /= wr.x + wr.y + wr.z;
      vec4 r1 = sides(rockTex, q * 0.55, dx * 0.55, dy * 0.55, wr); float k = smoothstep(0.2, 0.6, rock * 1.2 + (r1.a - g1.a) * 0.3);
      surf = mix(surf, dyed(r1.rgb, tintR) * (0.85 + 0.3 * smoothstep(-0.35, 0.55, layer)), k); hgt = mix(hgt, r1.a * 1.6, k);
    }
    base.rgb = mix(base.rgb, surf, (1.0 - beach) * (0.55 + 0.45 * nearT) );
    n = dented(n, hgt * 0.012, 1.0 - smoothstep(2.0, 6.0, dist));
    gloss2 = 0.04;
  }
''')


FLAME_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; in vec4 p3d_Vertex; in vec2 p3d_MultiTexCoord0; out vec2 uv;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; uv = p3d_MultiTexCoord0; }"""
FLAME_FS = """#version 150
uniform float osg_FrameTime; uniform float seed; in vec2 uv; out vec4 o;
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float n2(vec2 p){ vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void main(){
  // tongues of fire: noise that climbs, pinched toward the tips and torn into licks; it glides, it never flashes
  float t = osg_FrameTime * 1.25 + seed; vec2 p = vec2(uv.x * 2.0 - 1.0, uv.y);
  float a = n2(vec2(p.x * 2.2 + seed, p.y * 1.8 - t * 1.3)); float b = n2(vec2(p.x * 5.0 - seed, p.y * 3.6 - t * 2.4)); float c = n2(vec2(p.x * 11.0, p.y * 7.0 - t * 3.6));
  p.x += (a - 0.5) * 0.75 * p.y + (b - 0.5) * 0.28 * p.y;
  float wide = mix(0.62, 0.05, pow(p.y, 0.8)) * smoothstep(-0.12, 0.14, p.y);
  float body = 1.0 - abs(p.x) / max(wide, 0.01);
  float heat = body * 0.95 + (b * 0.55 + c * 0.35 - 0.42) * (0.35 + 1.5 * p.y) - p.y * 0.30;
  float al = smoothstep(0.02, 0.30, heat) * (1.0 - smoothstep(0.86, 1.0, p.y)) * smoothstep(0.0, 0.06, uv.y);
  vec3 col = mix(vec3(0.86, 0.20, 0.03), vec3(1.0, 0.50, 0.08), smoothstep(0.05, 0.38, heat));
  col = mix(col, vec3(1.0, 0.80, 0.34), smoothstep(0.32, 0.66, heat)); col = mix(col, vec3(1.0, 0.95, 0.74), smoothstep(0.62, 1.0, heat) * (1.0 - p.y));
  o = vec4(col, al * 0.94);
}"""


def flames(parent, cards):
    """a wood fire: cards are (x, y, z, width, height, seed); each turns to the camera round its own foot"""
    for x, y, z, wd, hg, seed in cards:
        cm = CardMaker('flame'); cm.setFrame(-wd / 2, wd / 2, 0, hg); n = parent.attachNewNode(cm.generate()); n.setPos(x, y, z); n.setBillboardAxis()
        n.setTransparency(TransparencyAttrib.M_alpha); n.setDepthWrite(False); n.setBin('fixed', 18); unlit(n)
        n.setShader(Shader.make(Shader.SL_GLSL, FLAME_VS, FLAME_FS), 20); n.setShaderInput('seed', float(seed))
    return parent


CLOUD_VS = """#version 150
// one card for each puff: p3d_Vertex is the middle of the puff, p3d_Normal its place in the cloud (-1..1), p3d_Color size, picture, bearing of the picture, thickness
uniform mat4 p3d_ModelViewMatrix, p3d_ProjectionMatrix, p3d_ModelMatrix; in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec4 p3d_Color; in vec2 p3d_MultiTexCoord0;
out vec2 uv; out vec3 wpos; out vec3 place; out vec2 cor; out float dens; out float near; out mat3 toWorld;
void main(){
  vec2 c = p3d_MultiTexCoord0 - 0.5; float a = p3d_Color.z * 6.2832, k = floor(p3d_Color.y * 4.0 - 0.001);
  vec4 v = p3d_ModelViewMatrix * vec4(p3d_Vertex.xyz, 1.0); v.xy += c * p3d_Color.x * 10.0; near = -v.z; gl_Position = p3d_ProjectionMatrix * v; cor = c * 2.0;
  uv = (mat2(cos(a), sin(a), -sin(a), cos(a)) * c * 0.94 + 0.5) * 0.5 + 0.5 * vec2(mod(k, 2.0), floor(k / 2.0));
  wpos = (p3d_ModelMatrix * vec4(p3d_Vertex.xyz, 1.0)).xyz; place = mat3(p3d_ModelMatrix) * p3d_Normal; dens = p3d_Color.w; toWorld = transpose(mat3(p3d_ModelViewMatrix)) ;
  toWorld = mat3(p3d_ModelMatrix) * toWorld;
}"""
CLOUD_FS = """#version 150
uniform sampler2D p3d_Texture0; uniform vec3 pcenter; uniform vec3 sunCol;
in vec2 uv; in vec3 wpos; in vec3 place; in vec2 cor; in float dens; in float near; in mat3 toWorld; out vec4 o;
void main(){
  vec4 t = texture(p3d_Texture0, uv); float a = t.a * dens * smoothstep(2.0, 9.0, near) * (1.0 - smoothstep(0.82, 0.98, length(cor))); if (a < 0.004) discard;
  vec3 up = normalize(wpos - pcenter), L = normalize(-wpos), n = normalize(toWorld * vec3(cor, sqrt(max(0.05, 1.0 - dot(cor, cor)))) * 0.8 + place * 1.3 + up * (t.r - 0.5) * 1.2);
  float day = smoothstep(-0.12, 0.35, dot(up, L)), low = 1.0 - smoothstep(0.0, 0.5, dot(up, L)), lit = smoothstep(-0.55, 0.9, dot(n, L)), belly = 0.5 + 0.5 * dot(n, up);
  vec3 sun = mix(vec3(1.0, 0.96, 0.9), vec3(1.0, 0.72, 0.5), low * 0.8), shade = mix(vec3(0.62, 0.64, 0.74), vec3(0.82, 0.83, 0.88), belly);
  vec3 c = mix(shade, sun * 1.02, lit) * (0.86 + 0.2 * t.r); c = mix(vec3(0.07, 0.09, 0.16) * (0.7 + 0.6 * belly), c, day);
  o = vec4(c, a);
}"""


def cloud_picture(n=256):
    """four different puffs in one picture: alpha is how thick the puff is there, red its lumps"""
    img = np.zeros((2 * n, 2 * n, 4), np.uint8); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n - 0.5
    for k in range(4):
        rng = np.random.default_rng(70 + k); f = np.zeros((n, n), np.float32); amp, tot = 1.0, 0.0
        for o in (3, 6, 12, 24, 48):
            g = rng.random((o + 1, o + 1)).astype(np.float32); u = np.linspace(0, o - 0.001, n); i = u.astype(int); w = u - i; w = w * w * (3 - 2 * w)
            r = g[i][:, i] * (1 - w)[None] + g[i][:, i + 1] * w[None]; q = g[i + 1][:, i] * (1 - w)[None] + g[i + 1][:, i + 1] * w[None]; f += amp * (r * (1 - w)[:, None] + q * w[:, None]); tot += amp; amp *= 0.55
        f /= tot; r = np.hypot(xx, yy) * 2; a = np.clip((1 - r * r) * 1.05 + (f - 0.5) * 1.5 - 0.12, 0, 1) * np.clip((1 - r) / 0.12, 0, 1); a = a * a * (3 - 2 * a); y, x = (k // 2) * n, (k % 2) * n
        img[y:y + n, x:x + n, :3] = (np.clip(f, 0, 1) * 255).astype(np.uint8)[..., None]; img[y:y + n, x:x + n, 3] = (a * 255).astype(np.uint8)
    t = Texture('cloud-puffs'); t.setup2dTexture(2 * n, 2 * n, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes()); t.setMinfilter(SamplerState.FT_linear_mipmap_linear); return t


def cloud_bank(puffs):
    """soft clouds as one mesh of puffs that turn to the camera. puffs: (middle xyz, place in the cloud xyz, metres across, picture 0..3, bearing 0..1, thickness 0..1)"""
    from panda3d.core import Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter, OmniBoundingVolume
    vd = GeomVertexData('clouds', GeomVertexFormat.getV3n3c4t2(), Geom.UH_static); vw, nw, cw, tw = (GeomVertexWriter(vd, n) for n in ('vertex', 'normal', 'color', 'texcoord')); tr = GeomTriangles(Geom.UH_static)
    for k, (c, q, size, pic, turn, dens) in enumerate(puffs):
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            vw.addData3(*[float(x) for x in c]); nw.addData3(*[float(x) for x in q]); cw.addData4(min(1.0, size / 10.0), (pic + 1) / 4.0, turn, dens); tw.addData2(u, v)
        tr.addVertices(4 * k, 4 * k + 1, 4 * k + 2); tr.addVertices(4 * k, 4 * k + 2, 4 * k + 3)
    g = Geom(vd); g.addPrimitive(tr); gn = GeomNode('clouds'); gn.addGeom(g); gn.setBounds(OmniBoundingVolume()); gn.setFinal(True); n = NodePath(gn); n.setTexture(cloud_picture()); n.setTransparency(TransparencyAttrib.M_alpha); n.setDepthWrite(False); n.setBin('transparent', 20)
    n.setShader(Shader.make(Shader.SL_GLSL, CLOUD_VS, CLOUD_FS), 30); n.hide(SHADOW_MASK); return n


FALL_FS = """#version 150
uniform float osg_FrameTime; uniform vec3 pcenter; in vec2 at; in vec3 wpos; out vec4 o;          // a brook has 2 added to at.x
float h(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void main(){
  float brook = step(1.5, at.x); vec2 uv = at - vec2(2.0 * brook, 0.0);
  float t = osg_FrameTime, e = min(uv.x, 1.0 - uv.x), k = mix(1.0, 5.0, brook), s = n(vec2(uv.x * mix(16.0, 6.0, brook), uv.y * 3.0 * k + t * mix(2.6, 1.5, brook))) * 0.6 + n(vec2(uv.x * mix(34.0, 13.0, brook) + 9.0, uv.y * 7.0 * k + t * mix(4.4, 2.3, brook))) * 0.4;
  float foam = mix(smoothstep(0.52, 0.8, s) * (0.35 + 0.65 * (1.0 - uv.y)) + smoothstep(0.22, 0.0, uv.y) * 0.55, smoothstep(0.62, 0.78, s) * 0.55 + smoothstep(0.9, 1.0, uv.y) * 0.8, brook);
  float a = smoothstep(0.0, 0.16, e + (s - 0.5) * 0.12) * (0.42 + 0.5 * foam) * mix(1.0, smoothstep(0.0, 0.25, uv.y), brook);
  float day = smoothstep(-0.12, 0.35, dot(normalize(wpos - pcenter), normalize(-wpos)));
  o = vec4(mix(vec3(0.2, 0.42, 0.46), vec3(0.93, 0.97, 0.98), foam) * (0.22 + 0.78 * day), a);
}"""
FALL_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix, p3d_ModelMatrix; in vec4 p3d_Vertex; in vec2 p3d_MultiTexCoord0; out vec2 at; out vec3 wpos;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; at = p3d_MultiTexCoord0; wpos = (p3d_ModelMatrix * p3d_Vertex).xyz; }"""


def falling_water(rows, flat=False):
    """a running sheet of water; rows: (left xyz, right xyz) from the top to the foot. flat: a slow brook with little foam that fades out at its end"""
    from panda3d.core import Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexWriter
    vd = GeomVertexData('water', GeomVertexFormat.getV3t2(), Geom.UH_static); vw, tw = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'texcoord'); tr = GeomTriangles(Geom.UH_static); m = len(rows) - 1
    for i, (a, b) in enumerate(rows):
        vw.addData3(*a); tw.addData2(2.0 * flat, 1 - i / m); vw.addData3(*b); tw.addData2(1 + 2.0 * flat, 1 - i / m)
        if i < m:
            tr.addVertices(2 * i, 2 * i + 2, 2 * i + 1); tr.addVertices(2 * i + 1, 2 * i + 2, 2 * i + 3)
    g = Geom(vd); g.addPrimitive(tr); gn = GeomNode('water'); gn.addGeom(g); n = NodePath(gn); n.setTwoSided(True); n.setTransparency(TransparencyAttrib.M_alpha); n.setDepthWrite(False); n.setBin('transparent', 12)
    n.setShader(Shader.make(Shader.SL_GLSL, FALL_VS, FALL_FS), 30); n.hide(SHADOW_MASK); return n


def ground_shader():
    """for Hearth's ground: give the node grassTex, soilTex, rockTex, pathA and pathB (hearth_art.py)"""
    return _make('ground', _ground_fs)


def _blade_fs():
    """blades of grass: real shapes with no picture to cut, so the card can skip what is hidden"""
    fs = _cut(_leaf_fs(), '  vec2 px = fwidth(uv', '  vec3 V = normalize(camPos - wpos);')
    return fs


def blade_shader():
    return _make('blade', _blade_fs)


def leaf_shader():
    return _make('leaf', _leaf_fs)


def _make(key, fs, vs=None):
    if key not in _MADE:
        _MADE[key] = Shader.make(Shader.SL_GLSL, vs() if vs else WORLD_VS, fs())
    return _MADE[key]


_MADE = {}


DEFAULTS = dict(camPos=Vec3(0), pcenter=Vec3(0, 0, -1e6), skyCol=Vec3(0.2, 0.2, 0.3), bounceCol=Vec3(0.1, 0.08, 0.1), rimCol=Vec3(0),
                sunCol=Vec3(1.5, 1.32, 1.08), unlit=0.0, sunAmt=1.0, nightAmb=0.45, fogCol=Vec3(0), fogDens=0.0, airK=1.0, shadowOn=0.0,
                sunOv=Vec4(0, 0, 1, 0), gloss=0.22, grain=1.0, metal=0.0, terrain=0.0, swayAmt=0.0, soft=0.0, pRad=0.0, pAmp=0.05, seaLvl=0.0,
                capCol=Vec3(0.9), sandCol=Vec3(0.85, 0.78, 0.6), rockTint=Vec3(0.5),
                shadowTexel=1.0 / 2048)


def live(np_, name, v):
    """A value for the shaders that changes from picture to picture. setShaderInput gives the node a new state each time, and the state of everything under it
    has to be worked out again; here the node keeps one state and the number behind it is written in place"""
    kind = PTA_LVecBase3f if isinstance(v, LVecBase3f) else PTA_LVecBase4f if isinstance(v, LVecBase4f) else PTA_float if isinstance(v, (int, float)) else None
    if kind is None:
        np_.setShaderInput(name, v); return
    kept = np_.getPythonTag('live')
    if kept is None:
        kept = {}; np_.setPythonTag('live', kept)
    q = kept.get(name)
    if q is None or q[0] is not kind or np_.getShaderInput(name) != q[2]:          # new here, or somebody gave the node a fixed value since
        a = kind.emptyArray(1); a[0] = v; np_.setShaderInput(name, a); kept[name] = (kind, a, np_.getShaderInput(name)); return
    q[1][0] = v


def set_lamps(np_, lamps):
    """lamps: up to 6 of (pos Vec3, (r,g,b), k). Missing slots are switched off."""
    for i in range(6):
        if i < len(lamps):
            pos, col, k = lamps[i]
            live(np_, f'pl{i}p', Vec4(pos[0], pos[1], pos[2], 1)); live(np_, f'pl{i}c', Vec4(col[0], col[1], col[2], k))
        else:
            live(np_, f'pl{i}p', Vec4(0, 0, 0, 1)); live(np_, f'pl{i}c', Vec4(0, 0, 0, 1))


def install(base):
    """Put the lighting shader on the whole scene. Returns the shadow rig (or None)."""
    global ACTIVE
    ACTIVE = True
    r = base.render
    r.setShader(world_shader(), 1)
    for k, v in DEFAULTS.items():
        r.setShaderInput(k, v)
    set_lamps(r, [])
    q = base.save.get('quality') if getattr(base, 'save', None) is not None else None
    size = 4096 if q == 'ultra' else SHADOW_SIZE        # Ultra: a sharper shadow map (takes effect at start-up)
    rig = Shadows(base, size=size)
    r.setShaderInput('shadowTexel', 1.0 / size)
    r.setShaderInput('shadowcam', rig.cam)
    r.setShaderInput('shadowMap', rig.tex)
    return rig


def mark_unlit(root):
    """Anything that had its lights switched off (glows, labels, flames) is drawn as pure colour."""
    for np_ in list(root.findAllMatches('**/+GeomNode')) + list(root.findAllMatches('**/+TextNode')):
        la = np_.getNetState().getAttrib(LightAttrib)
        if la is not None and la.hasAllOff():
            np_.setShaderInput('unlit', 1.0)
    for np_ in root.findAllMatches('**/+TextNode'):
        np_.setShaderOff(10)     # 3D text glyphs are alpha-only textures: draw them the plain way so they keep their colour


def unlit(np_):
    np_.setLightOff(1); np_.setShaderInput('unlit', 1.0); np_.hide(SHADOW_MASK)
    return np_


class Shadows:
    """A sun shadow map that follows the player around the planet they are on."""

    def __init__(self, base, film=120.0, size=SHADOW_SIZE):
        self.base, self.ok = base, False
        self.size = size; self.on = self.drawn = False
        self.tex = Texture('shadow')
        self.tex.setMinfilter(SamplerState.FT_shadow); self.tex.setMagfilter(SamplerState.FT_shadow)
        self.tex.setWrapU(SamplerState.WM_clamp); self.tex.setWrapV(SamplerState.WM_clamp)
        lens = OrthographicLens(); lens.setFilmSize(film, film); lens.setNearFar(1, 700)
        buf = None
        try:
            props = FrameBufferProperties(); props.setRgbColor(True); props.setDepthBits(24)
            buf = base.graphicsEngine.makeOutput(base.pipe, 'shadowbuf', -3, props, WindowProperties.size(size, size),
                                                 GraphicsPipe.BFRefuseWindow, base.win.getGsg(), base.win)
        except Exception as e:
            print('shadows off:', e)
        if buf:
            buf.addRenderTexture(self.tex, GraphicsOutput.RTMBindOrCopy, GraphicsOutput.RTPDepth)
            buf.setClearColor(Vec4(1)); buf.setClearDepth(1.0)
            self.cam = base.makeCamera(buf, lens=lens, camName='shadowcam')
            self.cam.node().setCameraMask(SHADOW_MASK)
            self.cam.node().setLodCenter(base.cam)      # shadows use the mesh the player sees, not the one for the far-off sun
            tmp = NodePath('depth'); tmp.setShader(Shader.make(Shader.SL_GLSL, DEPTH_VS, DEPTH_FS), 3000)
            tmp.setTwoSided(True, 3000)
            self.cam.node().setInitialState(tmp.getState())
            from . import assets3d, folk
            if assets3d.on():
                folk.shade_rule(self)
            self.buf = buf; self.ok = True
        else:
            # a dummy so the shader input exists; the map is a plain white texture
            self.cam = base.render.attachNewNode(Camera('shadowcam', lens))
            self.tex.setup2dTexture(1, 1, Texture.T_float, Texture.F_depth_component)
            self.tex.setRamImage(np.ones(1, np.float32).tobytes())
        self.cam.reparentTo(base.render)

    def follow(self, target, sun=None):
        """centre the map on target. It is drawn afresh in every second picture; in between, the last map stays with the place it was
        drawn from, so shadows on the ground stand still and only what moves by itself is one picture behind"""
        if self.ok:
            self.drawn = not (self.on and self.drawn); self.buf.setActive(self.on and self.drawn)
            if self.on and not self.drawn:
                return
        L = Vec3(sun) if sun is not None else Vec3(-target); L.normalize()
        self.cam.setPos(target + L * 340)
        upr = Vec3(0, 0, 1) if abs(L.z) < 0.9 else Vec3(1, 0, 0)
        self.cam.lookAt(target, upr)
        # move the shadow map in whole texels only, so shadow edges don't crawl while you walk
        q = self.cam.getQuat(self.base.render)
        rt, up = q.getRight(), q.getUp()
        ts = 120.0 / float(getattr(self, 'size', SHADOW_SIZE))
        x, y = target.dot(rt), target.dot(up)
        self.cam.setPos(self.cam.getPos() + rt * (round(x / ts) * ts - x) + up * (round(y / ts) * ts - y))

    def set_active(self, on):
        on = on and getattr(self, 'allowed', True)
        if self.ok and on != self.on:
            self.buf.setActive(on); self.drawn = False
        self.on = on
        live(self.base.render, 'shadowOn', 1.0 if (on and self.ok) else 0.0)


def water(radius, level=5):
    from . import geo
    V, F = geo.ico(level)
    return water_skin(V * radius, F)


def water_skin(V, F):
    """any surface of the planet, drawn as moving water (a pond, a whole sea)"""
    from . import geo
    pos = V[F].reshape(-1, 3)
    node = geo.make_geom(*(w := geo.weld(pos, pos / np.linalg.norm(pos, axis=1)[:, None], np.ones((len(pos), 4))))[:3], 'water', w[3])
    w = NodePath(node)
    w.setShader(Shader.make(Shader.SL_GLSL, WATER_VS, WATER_FS), 10)
    w.setTransparency(TransparencyAttrib.M_alpha); w.setDepthWrite(False); w.setBin('transparent', 0)
    w.hide(SHADOW_MASK)
    return w


def nebula_dome(stars_tex, c1, c2, c3):
    from . import geo
    V, F = geo.ico(3)
    pos = V[F].reshape(-1, 3)
    d = NodePath(geo.make_geom(pos * 1.0, -pos, np.ones((len(pos), 4)), 'nebula'))
    d.setScale(3000); d.setTwoSided(True)
    d.setBin('background', 0); d.setDepthWrite(False); d.setDepthTest(False); d.setLightOff(1)
    d.setShader(Shader.make(Shader.SL_GLSL, NEBULA_VS, NEBULA_FS), 10)
    d.setShaderInput('stars', stars_tex)
    d.setShaderInput('c1', Vec3(*c1)); d.setShaderInput('c2', Vec3(*c2)); d.setShaderInput('c3', Vec3(*c3))
    d.hide(SHADOW_MASK)
    return d


def _bins():
    from panda3d.core import CullBinManager
    m = CullBinManager.getGlobalPtr()
    if m.findBin('near_first') < 0:
        m.addBin('near_first', CullBinManager.BT_front_to_back, 15); m.addBin('late', CullBinManager.BT_fixed, 25)


def draw_early(np_):
    """big solid things: drawn first and nearest first, so what they hide is never painted"""
    _bins(); np_.setBin('near_first', 0)


def draw_late(np_, order=10):
    """the sky (its shader puts it at the far end of the depth range) and costly ground: painted only where nothing covers them"""
    from panda3d.core import DepthTestAttrib, RenderAttrib
    _bins(); np_.setBin('late', order); np_.setAttrib(DepthTestAttrib.make(RenderAttrib.M_less_equal))


def additive(np_):
    np_.setTransparency(TransparencyAttrib.M_alpha)
    np_.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_incoming_alpha, ColorBlendAttrib.O_one))
    np_.setDepthWrite(False); np_.setBin('fixed', 20)
    unlit(np_)
    return np_


PLUME_VS = """#version 150
uniform mat4 p3d_ModelViewMatrix; uniform mat4 p3d_ProjectionMatrix; uniform mat3 p3d_NormalMatrix; uniform vec4 p3d_ColorScale;
in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec4 p3d_Color; out vec3 n; out vec3 v; out vec3 p; out vec3 axis; out vec4 col;
void main(){ axis = p3d_NormalMatrix * vec3(0, 1, 0); vec4 e = p3d_ModelViewMatrix * p3d_Vertex; v = e.xyz; n = p3d_NormalMatrix * p3d_Normal; p = p3d_Vertex.xyz; col = p3d_Color * p3d_ColorScale; gl_Position = p3d_ProjectionMatrix * e; }"""
PLUME_FS = """#version 150
uniform float osg_FrameTime; in vec3 n; in vec3 v; in vec3 p; in vec3 axis; in vec4 col; out vec4 o;
void main(){
  float face = abs(dot(normalize(n), normalize(v))); float t = osg_FrameTime;
  float flow = sin(p.y * 5.0 + t * 9.0 + sin(p.x * 7.0 + t * 2.1) * 0.8) * 0.5 + sin(p.y * 11.3 + t * 15.0 + p.z * 6.0) * 0.3;      // soft folds that run away from the engine
  float along = abs(dot(normalize(axis), normalize(v))); along *= along;                    // looking into the flame from behind: its whole depth shines
  o = vec4(col.rgb, col.a * mix(1.5 * face * face, 0.75, along) * (0.90 + 0.16 * flow));
}"""


def plume(np_):
    """an engine flame: added to the picture, clear at its rim, with folds of light running along it"""
    additive(np_)
    if ACTIVE:
        np_.setShader(Shader.make(Shader.SL_GLSL, PLUME_VS, PLUME_FS), 50)
    return np_


MOTE_VS = """#version 150
uniform mat4 p3d_ModelViewMatrix; uniform mat4 p3d_ProjectionMatrix; uniform float osg_FrameTime;
in vec4 p3d_Vertex; in vec2 p3d_MultiTexCoord0; in vec4 p3d_Color;
out vec2 uv; out vec4 col;
void main(){
  vec2 corner = p3d_MultiTexCoord0 - 0.5;
  float i = p3d_Color.a * 255.0;                 // each mote's own number, so they drift apart
  float t = osg_FrameTime;
  vec3 drift = vec3(sin(t * 0.5 + i), cos(t * 0.4 + i * 1.7), sin(t * 0.7 + i * 0.6)) * 0.8;
  vec4 v = p3d_ModelViewMatrix * vec4(p3d_Vertex.xyz + drift, 1.0);
  float size = fract(i * 0.6180339) * 0.18 + 0.12;
  v.xy += corner * size;
  gl_Position = p3d_ProjectionMatrix * v;
  uv = p3d_MultiTexCoord0; col = vec4(p3d_Color.rgb, 1.0);
}"""
MOTE_FS = """#version 150
uniform sampler2D p3d_Texture0; in vec2 uv; in vec4 col; out vec4 o;
void main(){ vec4 t = texture(p3d_Texture0, uv); o = vec4(col.rgb * t.rgb, t.a); }"""


def mote_cloud(points, col, tex, name='motes'):
    """many drifting glow motes drawn as ONE mesh: each mote is a little quad that a shader turns to face the
    camera and moves gently, so 70 fireflies cost one draw call and no Python work per frame"""
    from panda3d.core import GeomVertexFormat, GeomVertexData, GeomVertexWriter, GeomTriangles, Geom, GeomNode
    vd = GeomVertexData(name, GeomVertexFormat.getV3c4t2(), Geom.UH_static)
    vw, cw, tw = GeomVertexWriter(vd, 'vertex'), GeomVertexWriter(vd, 'color'), GeomVertexWriter(vd, 'texcoord')
    tris = GeomTriangles(Geom.UH_static)
    for k, p in enumerate(points):
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            vw.addData3(p[0], p[1], p[2]); cw.addData4(col[0], col[1], col[2], (k % 255) / 255.0); tw.addData2(u, v)
        b = k * 4
        tris.addVertices(b, b + 1, b + 2); tris.addVertices(b, b + 2, b + 3)
    g = Geom(vd); g.addPrimitive(tris)
    gn = GeomNode(name); gn.addGeom(g)
    n = NodePath(gn)
    n.setTexture(tex)
    additive(n)
    n.setShader(Shader.make(Shader.SL_GLSL, MOTE_VS, MOTE_FS), 200)
    # the shader moves the quads, so give the cull box room for the drift and the size
    from panda3d.core import OmniBoundingVolume
    gn.setBounds(OmniBoundingVolume()); gn.setFinal(True)
    return n


HALO_VS = """#version 150
// p3d_Vertex is the middle of a glow, p3d_Normal.x its half width in metres
uniform mat4 p3d_ModelViewMatrix, p3d_ProjectionMatrix; in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec2 p3d_MultiTexCoord0; in vec4 p3d_Color; out vec2 uv; out vec4 col;
void main(){ vec4 v = p3d_ModelViewMatrix * vec4(p3d_Vertex.xyz, 1.0); v.xy += (p3d_MultiTexCoord0 * 2.0 - 1.0) * p3d_Normal.x; gl_Position = p3d_ProjectionMatrix * v; uv = p3d_MultiTexCoord0; col = p3d_Color; }"""
HALO_FS = """#version 150
uniform sampler2D p3d_Texture0; in vec2 uv; in vec4 col; out vec4 o;
void main(){ o = texture(p3d_Texture0, uv) * col; }"""


def halos(items, tex, name='lampglow'):
    """soft glows that face the camera, all in ONE mesh; items are (place, half width, (r, g, b, a))"""
    from panda3d.core import GeomVertexFormat, GeomVertexData, GeomVertexWriter, GeomTriangles, Geom, GeomNode, BoundingBox, Point3
    vd = GeomVertexData(name, GeomVertexFormat.getV3n3c4t2(), Geom.UH_static); vw, nw, cw, tw = [GeomVertexWriter(vd, k) for k in ('vertex', 'normal', 'color', 'texcoord')]; tr = GeomTriangles(Geom.UH_static)
    for k, (p, r, c) in enumerate(items):
        for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
            vw.addData3(p[0], p[1], p[2]); nw.addData3(r, 0, 0); cw.addData4(*c); tw.addData2(u, v)
        tr.addVertices(k * 4, k * 4 + 1, k * 4 + 2); tr.addVertices(k * 4, k * 4 + 2, k * 4 + 3)
    g = Geom(vd); g.addPrimitive(tr); gn = GeomNode(name); gn.addGeom(g); n = NodePath(gn); n.setTexture(tex); additive(n); n.setShader(Shader.make(Shader.SL_GLSL, HALO_VS, HALO_FS), 200)
    big = max(r for _, r, _ in items) * 1.5; lo = [min(p[i] for p, _, _ in items) - big for i in range(3)]; hi = [max(p[i] for p, _, _ in items) + big for i in range(3)]
    gn.setBounds(BoundingBox(Point3(*lo), Point3(*hi))); gn.setFinal(True); return n


_DUST = {}


def dust_texture(k):
    """one of four soft, lumpy puffs of dust"""
    if k not in _DUST:
        from panda3d.core import Texture
        size = 64; rng = np.random.default_rng(k + 5); yy, xx = (np.mgrid[0:size, 0:size].astype(np.float32) - size / 2 + 0.5) / (size / 2); a = np.zeros((size, size), np.float32)
        for i in range(9):
            q, d, r = rng.uniform(0, 6.283), rng.uniform(0, 0.45), rng.uniform(0.28, 0.5); f = np.clip(1 - np.hypot(xx - np.cos(q) * d, yy - np.sin(q) * d) / r, 0, 1); a = 1 - (1 - a) * (1 - 0.6 * f * f * (3 - 2 * f))
        img = np.full((size, size, 4), 255, np.uint8); img[..., 3] = a * 255; t = Texture(f'dust{k}'); t.setup2dTexture(size, size, Texture.T_unsigned_byte, Texture.F_rgba); t.setRamImage(img.tobytes()); _DUST[k] = t
    return _DUST[k]


class Particles:
    """Glowing sparks: bursts, trails and drifting motes."""

    def __init__(self, base, tex):
        self.base, self.tex = base, tex
        self.live = []
        cm = CardMaker('spark'); cm.setFrame(-0.5, 0.5, -0.5, 0.5)
        self.proto = NodePath(cm.generate())
        base.taskMgr.add(self._tick, 'particles')

    def spark(self, parent, pos, vel, col, life=1.0, size=0.25, grav=0.0, drag=1.2, grow=0.0, dust=0.0):
        """one spark; dust > 0: a soft puff that covers what is behind it instead of shining, dust says how much"""
        n = self.proto.copyTo(parent)
        n.setPos(pos); n.setScale(size); n.setBillboardPointEye(); n.setTexture(self.tex)
        n.setColorScale(col[0], col[1], col[2], dust or 1)
        additive(n)
        if dust:
            n.clearAttrib(ColorBlendAttrib); n.setBin('fixed', 19); n.setTexture(dust_texture(random.randrange(4)), 1)
        self.live.append([n, Vec3(vel), life, life, Vec3(*col), size, grav, drag, grow, dust])
        return n

    def burst(self, parent, pos, col, n=40, speed=6.0, life=0.9, size=0.28, grav=-4.0, spread=None):
        for _ in range(n):
            d = Vec3(random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1)); d.normalize()
            if spread is not None:
                d = (d * 0.6 + spread); d.normalize()
            c = [min(1.0, x * random.uniform(0.8, 1.3)) for x in col]
            self.spark(parent, pos, d * speed * random.uniform(0.4, 1.0), c, life * random.uniform(0.6, 1.2), size * random.uniform(0.5, 1.4), grav)

    def _tick(self, task):
        dt = min(ClockObject.getGlobalClock().getDt(), 0.05)
        keep = []
        for p in self.live:
            n, v, life, total, col, size, grav, drag, grow, dust = p
            if n.isEmpty():
                continue
            life -= dt
            if life <= 0:
                n.removeNode(); continue
            v = v * math.exp(-drag * dt); v.z += grav * dt
            n.setPos(n.getPos() + v * dt)
            k = life / total
            n.setColorScale(col.x, col.y, col.z, dust * k * min(1.0, (1 - k) * 8) if dust else min(1.0, k * 1.6))
            n.setScale(size * (k * 0.6 + 0.4) + grow * (1 - k))
            p[1], p[2] = v, life
            keep.append(p)
        self.live = keep
        return task.cont
