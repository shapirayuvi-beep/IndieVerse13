"""The finishing pass: the scene is drawn into a high-range image first, then a stack of full-screen
filters turns it into the final picture: soft contact shadows from the depth buffer (ambient occlusion),
a wide warm bloom, edge smoothing (FXAA), a filmic tone curve, a colour grade per place (split toning,
saturation, contrast), a vignette and a whisper of film grain. If any of it fails on a graphics card,
the game falls back to the plain bloom it had before."""
import math
from panda3d.core import Texture, FrameBufferProperties, Shader, Vec3, Vec4, SamplerState

VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix;
in vec4 p3d_Vertex; in vec2 p3d_MultiTexCoord0;
out vec2 uv;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; uv = p3d_MultiTexCoord0; }"""

BRIGHT_FS = """#version 150
uniform sampler2D src; uniform float thresh;
in vec2 uv; out vec4 o;
void main(){
  vec2 px = 1.0 / vec2(textureSize(src, 0));
  vec3 c = texture(src, uv).rgb * 0.4;
  c += texture(src, uv + px * vec2( 1.0,  1.0)).rgb * 0.15;
  c += texture(src, uv + px * vec2(-1.0,  1.0)).rgb * 0.15;
  c += texture(src, uv + px * vec2( 1.0, -1.0)).rgb * 0.15;
  c += texture(src, uv + px * vec2(-1.0, -1.0)).rgb * 0.15;
  float l = max(max(c.r, c.g), c.b);
  float k = clamp(l - thresh + 0.25, 0.0, 0.5); k = k * k / 0.5;   // soft knee
  float w = max(k, l - thresh) / max(l, 1e-4);
  o = vec4(c * w, 1.0);
}"""

BLUR_FS = """#version 150
uniform sampler2D src; uniform vec2 dir;
in vec2 uv; out vec4 o;
void main(){
  vec2 px = dir / vec2(textureSize(src, 0));
  vec3 c = texture(src, uv).rgb * 0.2270270;
  c += (texture(src, uv + px * 1.3846154).rgb + texture(src, uv - px * 1.3846154).rgb) * 0.3162162;
  c += (texture(src, uv + px * 3.2307692).rgb + texture(src, uv - px * 3.2307692).rgb) * 0.0702703;
  o = vec4(c, 1.0);
}"""

# ambient occlusion from depth alone: rebuild view-space points, estimate a normal from neighbours,
# then look around in a small spiral for geometry that hides the sky
AO_FS = """#version 150
uniform sampler2D dep; uniform vec4 proj;   // near, far, tan(fovx/2), tan(fovy/2)
uniform float aoRad;
in vec2 uv; out vec4 o;
float lin(float d){ return proj.x * proj.y / (proj.y - d * (proj.y - proj.x)); }
vec3 pos(vec2 t){ float z = lin(texture(dep, t).r); return vec3((t.x * 2.0 - 1.0) * proj.z * z, (t.y * 2.0 - 1.0) * proj.w * z, z); }
void main(){
  float d0 = texture(dep, uv).r;
  if (d0 > 0.99999) { o = vec4(1.0); return; }
  vec2 px = 1.0 / vec2(textureSize(dep, 0));
  vec3 P = pos(uv);
  if (P.z > 62.0) { o = vec4(1.0); return; }       // the final pass has faded it out by there (LOOKS: ao distance)
  vec3 dx = pos(uv + vec2(px.x, 0.0)) - P, dx2 = P - pos(uv - vec2(px.x, 0.0));
  vec3 dy = pos(uv + vec2(0.0, px.y)) - P, dy2 = P - pos(uv - vec2(0.0, px.y));
  if (abs(dx2.z) < abs(dx.z)) dx = dx2;
  if (abs(dy2.z) < abs(dy.z)) dy = dy2;
  vec3 N = normalize(cross(dy, dx));
  if (dot(N, -P) < 0.0) N = -N;
  float r = aoRad / P.z;                                  // radius on screen (in uv)
  r = min(r / (2.0 * proj.z), 0.12);
  float ang = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) * 6.2831853;
  float occ = 0.0;
  const int N_S = 12;
  for (int i = 0; i < N_S; i++){
    float f = (float(i) + 0.5) / float(N_S);
    float a = ang + float(i) * 2.3999632;
    vec2 t = uv + vec2(cos(a), sin(a) * proj.z / proj.w) * r * f;
    vec3 v = pos(t) - P;
    float vv = dot(v, v);
    float range = 1.0 - smoothstep(aoRad * aoRad * 1.5, aoRad * aoRad * 4.0, vv);
    occ += max(0.0, dot(v, N) - 0.02 * P.z) / (vv + 0.01) * range;
  }
  occ = clamp(occ / float(N_S) * aoRad * 1.4, 0.0, 1.0);
  o = vec4(vec3(1.0 - occ), 1.0);
}"""

# light shafts: the glow of the sun streaks out past planets and ships that stand in front of it. It is made from the soft
# bloom image, so a quarter of the size shows the same thing for a sixteenth of the work
RAYS_FS = """#version 150
uniform sampler2D bloom; uniform vec3 sunScr; in vec2 uv; out vec4 o;
void main(){
  vec2 dl = (uv - sunScr.xy) / 32.0; vec2 p = uv; float ill = 0.0; float dec = 1.0;
  if (sunScr.z > 0.001) for (int i = 0; i < 32; i++) { p -= dl; ill += dot(texture(bloom, p).rgb, vec3(0.333)) * dec; dec *= 0.93; }
  o = vec4(vec3(ill), 1.0);
}"""

FINAL_FS = """#version 150
uniform sampler2D scene; uniform sampler2D bloom; uniform sampler2D ao; uniform sampler2D dep; uniform sampler2D rays;
uniform vec4 proj;
uniform float osg_FrameTime;
uniform vec4 grade0;   // exposure, saturation, contrast, vignette
uniform vec4 grade1;   // bloom, ao strength, grain, ao fade distance
uniform vec3 shadowTint; uniform vec3 highTint; uniform vec3 gain;
uniform float aaOn; uniform float acesMix; uniform float fxOn; uniform float lowGrade;          // lowGrade: Low keeps this place's colours too, without the costly glows
 uniform float aoMul;
uniform vec3 sunScr; uniform float raysOn;
in vec2 uv; out vec4 o;

float luma(vec3 c){ return dot(c / (1.0 + c), vec3(0.299, 0.587, 0.114)); }
vec3 fxaa(vec2 p){
  vec2 r = 1.0 / vec2(textureSize(scene, 0));
  vec3 nw = texture(scene, p + vec2(-1.0, -1.0) * r).rgb, ne = texture(scene, p + vec2(1.0, -1.0) * r).rgb;
  vec3 sw = texture(scene, p + vec2(-1.0, 1.0) * r).rgb, se = texture(scene, p + vec2(1.0, 1.0) * r).rgb;
  vec3 m = texture(scene, p).rgb;
  float lnw = luma(nw), lne = luma(ne), lsw = luma(sw), lse = luma(se), lm = luma(m);
  float mn = min(lm, min(min(lnw, lne), min(lsw, lse))), mx = max(lm, max(max(lnw, lne), max(lsw, lse)));
  if (mx - mn < max(0.03, mx * 0.12)) return m;
  vec2 d = vec2(-((lnw + lne) - (lsw + lse)), ((lnw + lsw) - (lne + lse)));
  float red = max((lnw + lne + lsw + lse) * 0.03125, 1.0 / 128.0);
  float rcp = 1.0 / (min(abs(d.x), abs(d.y)) + red);
  d = clamp(d * rcp, vec2(-8.0), vec2(8.0)) * r;
  vec3 a = 0.5 * (texture(scene, p + d * (1.0 / 3.0 - 0.5)).rgb + texture(scene, p + d * (2.0 / 3.0 - 0.5)).rgb);
  vec3 b = a * 0.5 + 0.25 * (texture(scene, p - d * 0.5).rgb + texture(scene, p + d * 0.5).rgb);
  float lb = luma(b);
  return (lb < mn || lb > mx) ? a : b;
}
vec3 aces(vec3 x){ return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0); }

void main(){
  if (fxOn < 0.5 && lowGrade < 0.5) { o = vec4(clamp(aaOn > 0.5 ? fxaa(uv) : texture(scene, uv).rgb, 0.0, 1.0), 1.0); return; }
  vec3 c = aaOn > 0.5 ? fxaa(uv) : texture(scene, uv).rgb;
  // contact shadows, faded out with distance so far hills don't get dirty
  if (fxOn > 0.5) {
  float d = texture(dep, uv).r;
  float z = proj.x * proj.y / (proj.y - d * (proj.y - proj.x));
  vec2 ap = 1.0 / vec2(textureSize(ao, 0));
  float a = texture(ao, uv).r * 0.4 + (texture(ao, uv + vec2(ap.x, 0.0)).r + texture(ao, uv - vec2(ap.x, 0.0)).r
            + texture(ao, uv + vec2(0.0, ap.y)).r + texture(ao, uv - vec2(0.0, ap.y)).r) * 0.15;
  float fade = 1.0 - smoothstep(grade1.w * 0.5, grade1.w, z);
  c *= mix(1.0, a, grade1.y * fade * aoMul);
  c += texture(bloom, uv).rgb * grade1.x;
  if (raysOn > 0.5 && sunScr.z > 0.001) {
    c += vec3(1.0, 0.86, 0.64) * texture(rays, uv).r * 0.055 * sunScr.z;      // light shafts, from RAYS_FS
  }
  }
  c *= grade0.x;
  // filmic curve, blended with the straight image so colours keep their character
  vec3 t = aces(c * 1.08);
  c = mix(clamp(c, 0.0, 1.0), t, acesMix);
  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
  c = mix(vec3(l), c, grade0.y);                       // saturation
  c = (c - 0.5) * grade0.z + 0.5;                      // contrast
  c *= mix(shadowTint, highTint, smoothstep(0.05, 0.85, l)) * gain;   // split toning
  vec2 q = uv - 0.5; q.x *= 1.25;
  c *= 1.0 - grade0.w * smoothstep(0.25, 0.85, length(q));            // vignette
  float g = fract(sin(dot(gl_FragCoord.xy + osg_FrameTime * 61.0, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
  c += g * grade1.z;                                                   // film grain
  o = vec4(clamp(c, 0.0, 1.0), 1.0);
}"""

# per-place looks: exposure, saturation, contrast, vignette | bloom, ao, grain, ao distance | shadow tint, high tint, gain
LOOKS = {
    'space':      ((1.00, 1.02, 1.06, 0.30), (0.55, 0.55, 0.000, 60), (0.96, 0.98, 1.06), (1.04, 1.01, 0.96), (1.0, 1.0, 1.0)),
    'planet':     ((1.00, 1.0, 1.10, 0.24), (0.25, 0.60, 0.000, 60), (0.96, 0.98, 1.05), (1.03, 1.01, 0.97), (1.0, 1.0, 1.0)),
    'cabin':      ((1.02, 1.06, 1.05, 0.36), (0.60, 0.80, 0.010, 30), (0.96, 0.97, 1.05), (1.06, 1.00, 0.92), (1.0, 1.0, 1.0)),
    'shop':       ((1.02, 1.02, 1.06, 0.32), (0.65, 0.70, 0.008, 40), (0.95, 0.97, 1.07), (1.05, 1.01, 0.94), (1.0, 1.0, 1.0)),
    'stage':      ((1.00, 1.04, 1.06, 0.30), (0.65, 0.50, 0.000, 60), (0.96, 0.98, 1.06), (1.04, 1.01, 0.96), (1.0, 1.0, 1.0)),
    'horror':     ((1.14, 0.9, 1.08, 0.44), (0.55, 0.90, 0.022, 28), (0.93, 1.02, 1.03), (1.03, 1.01, 0.92), (1.0, 1.0, 1.0)),
    'pvp':        ((1.00, 1.0, 1.08, 0.34), (0.55, 0.80, 0.010, 45), (0.94, 0.97, 1.08), (1.07, 1.00, 0.90), (1.0, 1.0, 1.0)),
    'open':       ((0.98, 1.04, 1.10, 0.26), (0.30, 0.75, 0.004, 55), (0.95, 0.99, 1.05), (1.04, 1.02, 0.94), (1.0, 1.0, 1.0)),
    'cozy':       ((1.00, 1.02, 1.07, 0.32), (0.42, 0.80, 0.008, 45), (0.96, 0.96, 1.04), (1.06, 1.01, 0.91), (1.0, 1.0, 1.0)),
    'puzzle':     ((1.00, 1.06, 1.08, 0.38), (0.95, 0.70, 0.012, 40), (0.94, 0.97, 1.08), (1.02, 1.00, 1.02), (1.0, 1.0, 1.0)),
    'puzzle_city': ((1.32, 0.94, 1.06, 0.40), (0.85, 0.70, 0.010, 40), (1.00, 0.98, 1.05), (1.10, 1.00, 0.90), (1.0, 1.0, 1.0)),          # the night outside; 'puzzle' is the hall before it
    'horror_city': ((1.12, 0.98, 1.09, 0.44), (0.60, 0.90, 0.016, 28), (0.92, 1.02, 1.05), (1.10, 1.01, 0.88), (1.0, 1.0, 1.0)),
    'cozy_city':   ((1.04, 1.06, 1.08, 0.34), (0.46, 0.80, 0.008, 45), (0.96, 0.95, 1.07), (1.09, 1.01, 0.88), (1.0, 1.0, 1.0)),
    'platformer': ((1.00, 1.04, 1.08, 0.26), (0.35, 0.75, 0.004, 50), (0.96, 0.98, 1.05), (1.04, 1.02, 0.95), (1.0, 1.0, 1.0)),
}


# each planet gets its own colour grade on top of the general daylight one
_P = LOOKS['planet']
def _pl(exp=1.0, sat=1.12, con=1.10, vig=0.24, st=(0.96, 0.98, 1.05), ht=(1.03, 1.01, 0.97), bloom=0.25):
    return ((exp, sat, con, vig), (bloom, _P[1][1], _P[1][2], _P[1][3]), st, ht, (1.0, 1.0, 1.0))
LOOKS.update({
    # calm saturation, warm light and cool, slightly violet shade on every world (the handcrafted look)
    'planet_hearth':     _pl(1.0, 1.0, 1.07, 0.26, (0.93, 0.97, 1.08), (1.06, 1.02, 0.93)),
    'planet_lumen':      _pl(1.0, 1.0, 1.08, 0.30, (0.96, 0.94, 1.10), (1.04, 1.00, 1.02), 0.35),
    'planet_bazaar':     _pl(0.97, 0.98, 1.08, 0.30, (0.93, 0.95, 1.08), (1.07, 1.02, 0.91)),
    'planet_ironpeak':   _pl(1.0, 0.96, 1.08, 0.34, (0.92, 0.95, 1.10), (1.08, 1.0, 0.9)),
    'planet_hollowmoon': _pl(1.05, 0.94, 1.08, 0.38, (0.92, 1.02, 1.08), (1.03, 1.03, 0.94), 0.45),
    'planet_bloomfall':  _pl(0.95, 1.04, 1.09, 0.24, (0.95, 0.95, 1.08), (1.05, 1.01, 0.98)),
    'planet_kettle':     _pl(1.0, 0.98, 1.06, 0.30, (0.93, 0.95, 1.08), (1.07, 1.02, 0.92)),
    'planet_tessera':    _pl(0.98, 0.99, 1.06, 0.28, (0.95, 1.0, 1.07), (1.03, 1.02, 1.0), 0.32),
    'planet_skyhop':     _pl(0.98, 1.0, 1.05, 0.22, (0.94, 0.98, 1.07), (1.04, 1.02, 0.97)),
})


# how bright something must be before it glows: higher in bright daylight so the sky doesn't turn to milk
THRESH = {'planet': 1.0, 'open': 1.0, 'platformer': 0.98, 'cozy': 0.9, 'pvp': 0.88, 'space': 0.92, 'stage': 0.75, 'cabin': 0.82, 'shop': 0.82,
          'horror': 0.72, 'puzzle': 0.7}


LOW_GRADE = ('puzzle_city', 'horror_city', 'cozy_city')          # the places whose colour grade shows on Low as well


# how much of the filmic curve to use: more in dark, glowing places, less in bright daylight where it greys the sky
ACES = {'space': 0.55, 'planet': 0.3, 'planet_hollowmoon': 0.5, 'planet_lumen': 0.4, 'planet_tessera': 0.4, 'planet_ironpeak': 0.38, 'stage': 0.5, 'cabin': 0.5, 'shop': 0.5, 'horror': 0.6, 'puzzle': 0.55,
        'pvp': 0.4, 'open': 0.3, 'cozy': 0.38, 'platformer': 0.3}


class Post:
    """Owns the filter chain. ok is False when the card could not build it."""

    def __init__(self, base):
        self.base, self.ok, self.look = base, False, None
        from direct.filter.FilterManager import FilterManager
        self.m = FilterManager(base.win, base.cam)
        fb = FrameBufferProperties()
        # 32 bits for each pixel instead of 64: the same bright range, half the traffic (nothing reads the scene's alpha)
        fb.setFloatColor(True); fb.setRgbaBits(11, 11, 10, 0); fb.setDepthBits(24)
        self.scene, self.dep = Texture('scene'), Texture('depth')
        quad = self.m.renderSceneInto(colortex=self.scene, depthtex=self.dep, fbprops=fb)
        if quad is None:  # no float buffer: try plain 8-bit
            self.m.cleanup()
            self.m = FilterManager(base.win, base.cam)
            quad = self.m.renderSceneInto(colortex=self.scene, depthtex=self.dep)
            if quad is None:
                raise RuntimeError('no offscreen buffer')
        self.final = quad
        for t in (self.scene,):
            t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp)
        fq = FrameBufferProperties(); fq.setFloatColor(True); fq.setRgbaBits(11, 11, 10, 0)

        def stage(name, div, fs, **inputs):
            t = Texture(name)
            q = self.m.renderQuadInto(name, div=div, colortex=t, fbprops=fq)
            if q is None:
                q = self.m.renderQuadInto(name, div=div, colortex=t)
            if q is None:
                raise RuntimeError('filter stage ' + name)
            t.setWrapU(SamplerState.WM_clamp); t.setWrapV(SamplerState.WM_clamp)
            q.setShader(Shader.make(Shader.SL_GLSL, VS, fs))
            for k, v in inputs.items():
                q.setShaderInput(k, v)
            return q, t

        self.ao_q, self.ao_t = stage('ao', 2, AO_FS, dep=self.dep, aoRad=0.9, proj=Vec4(0.3, 14000, 1, 1))
        self.ao_buf = self.m.buffers[-1]
        self.ao_on = True
        self.br_q, self.br_t = stage('bright', 2, BRIGHT_FS, src=self.scene, thresh=0.78)
        self.b1_q, self.b1_t = stage('blur1', 4, BLUR_FS, src=self.br_t, dir=(1.0, 0.0))
        self.b2_q, self.b2_t = stage('blur2', 4, BLUR_FS, src=self.b1_t, dir=(0.0, 1.0))
        self.b3_q, self.b3_t = stage('blur3', 8, BLUR_FS, src=self.b2_t, dir=(1.6, 0.0))
        self.b4_q, self.b4_t = stage('blur4', 8, BLUR_FS, src=self.b3_t, dir=(0.0, 1.6))
        # mix the near and the wide blur into one texture for the final pass
        self.bm_q, self.bm_t = stage('bloommix', 4, """#version 150
uniform sampler2D a; uniform sampler2D b; in vec2 uv; out vec4 o;
void main(){ o = vec4(texture(a, uv).rgb * 0.55 + texture(b, uv).rgb * 0.75, 1.0); }""", a=self.b2_t, b=self.b4_t)
        self.ray_q, self.ray_t = stage('rays', 4, RAYS_FS, bloom=self.bm_t, sunScr=Vec3(0.5, 0.5, 0.0)); self.ray_buf = self.m.buffers[-1]
        self.rays_on = True; self.final.setShaderInput('rays', self.ray_t)
        self.final.setShader(Shader.make(Shader.SL_GLSL, VS, FINAL_FS))
        self.final.setShaderInput('scene', self.scene); self.final.setShaderInput('bloom', self.bm_t)
        self.final.setShaderInput('ao', self.ao_t); self.final.setShaderInput('dep', self.dep)
        self.final.setShaderInput('aaOn', 1.0); self.final.setShaderInput('fxOn', 1.0); self.final.setShaderInput('aoMul', 1.0)
        self.final.setShaderInput('sunScr', Vec3(0.5, 0.5, 0.0)); self.final.setShaderInput('raysOn', 1.0)
        self.on = True
        self.final.setShaderInput('proj', Vec4(0.3, 14000, 1, 1))
        self.set_look('space')
        self.sync_lens()
        self.ok = True

    def sync_lens(self):
        lens = self.base.camLens
        nf = lens.getNear(), lens.getFar()
        fx, fy = lens.getFov()
        p = Vec4(nf[0], nf[1], math.tan(math.radians(fx) / 2), math.tan(math.radians(fy) / 2))
        self.final.setShaderInput('proj', p); self.ao_q.setShaderInput('proj', p)

    def set_look(self, name):
        if name == self.look or name not in LOOKS:
            return
        self.look = name
        g0, g1, st, ht, gn = LOOKS[name]
        f = self.final
        f.setShaderInput('grade0', Vec4(*g0)); f.setShaderInput('grade1', Vec4(*g1))
        f.setShaderInput('shadowTint', Vec3(*st)); f.setShaderInput('highTint', Vec3(*ht)); f.setShaderInput('gain', Vec3(*gn))
        f.setShaderInput('lowGrade', 1.0 if name in LOW_GRADE else 0.0)
        self.ao_q.setShaderInput('aoRad', 0.9 if name not in ('space', 'stage') else 2.0)
        base = 'planet' if name.startswith('planet_') else name.removesuffix('_city')
        self.br_q.setShaderInput('thresh', THRESH.get(name, THRESH.get(base, 0.8)))
        f.setShaderInput('acesMix', ACES.get(name, ACES.get(base, 0.45)))

    def set_enabled(self, on):
        """the quick look for slower computers: the scene goes straight to the screen"""
        self.on = on
        self.final.setShaderInput('fxOn', 1.0 if on else 0.0)
        for buf in self.m.buffers[1:]:     # [0] draws the scene itself; the rest are the filter stages
            buf.setActive(on)
        self.ao_buf.setActive(on and self.ao_on); self.ray_buf.setActive(on and self.rays_on)

    def set_scale(self, k):
        """draw the 3D scene at k times the window's size and stretch it; text and buttons stay sharp"""
        mul, div, align = self.m.sizes[0]
        if mul != k:
            self.m.sizes[0] = (k, div, align); self.m.resizeBuffers()

    def set_rays(self, on):
        self.rays_on = on; self.ray_buf.setActive(on and self.on)
        self.final.setShaderInput('raysOn', 1.0 if on else 0.0)

    def set_sun(self, x, y, k):
        self.final.setShaderInput('sunScr', Vec3(x, y, k)); self.ray_q.setShaderInput('sunScr', Vec3(x, y, k))

    def set_ao(self, on):
        """the soft contact shadows in corners (the most expensive effect); off on Medium"""
        self.ao_on = on
        self.ao_buf.setActive(on and self.on)
        self.final.setShaderInput('aoMul', 1.0 if on else 0.0)

    def set_clear(self, col):
        for buf in getattr(self.m, 'buffers', []):
            buf.setClearColor(col)
