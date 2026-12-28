"""What makes the galaxy read from the ship: the air round each world, the rock belt, the tilt of the rings, and the way
the autopilot comes in so the big landmark stands up in front of you. Looks and paths only; the flight physics is in flight.py."""
import math
import numpy as np
from panda3d.core import ColorBlendAttrib, CullFaceAttrib, Quat, Mat3, Shader, Vec3
from . import geo, look
from .geo import Builder

ATMO_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex; out vec3 wpos;
void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; wpos = (p3d_ModelMatrix * p3d_Vertex).xyz; }"""
# The air is worked out from how close the line of sight passes to the planet: thick and pale at the ground, thinning to
# nothing at the top. So there is no edge like a glass ball, and a tall landmark stands clear of it.
ATMO_FS = """#version 150
uniform sampler2D noise; uniform float osg_FrameTime; uniform vec4 bank;   // the way to the great landmark, how cloudy the world is
uniform vec3 camPos; uniform vec3 center; uniform vec3 atmoColor; uniform vec4 air;   // ground radius, top radius, strength, 0 on the ground to 1 above the air
in vec3 wpos; out vec4 o;
float bankAt(vec3 q, vec3 w, float s){ return texture(noise, q.yz * s).r * w.x + texture(noise, q.zx * s + 0.3).r * w.y + texture(noise, q.xy * s + 0.6).r * w.z; }
void main(){
  vec3 rd = normalize(wpos - camPos); vec3 oc = camPos - center;
  float tca = -dot(oc, rd);
  float b = sqrt(max(dot(oc, oc) - tca * tca, 0.0));
  float past = smoothstep(0.96, 1.03, b / air.x);                       // 0 in front of the planet, 1 beside it
  float x = clamp((b - air.x) / (air.y - air.x), 0.0, 1.0);
  float halo = pow(1.0 - x, 3.0) * 0.48;
  float haze = pow(min(b / air.x, 1.0), 6.0) * 0.10 + 0.012;              // the disc itself gets a thin veil toward its rim
  float dens = mix(haze, halo, past) * step(0.0, tca);
  vec3 s = normalize(-center);
  float hit = tca - sqrt(max(air.x * air.x - b * b, 0.0));
  float sd = dot(normalize(oc + rd * hit), s);
  float lit = clamp(sd * 0.85 + 0.42, 0.10, 1.0);
  float term = exp(-sd * sd * 10.24);                                       // where day turns to night the air glows warm
  vec3 col = mix(mix(atmoColor, vec3(1.0), 0.18 * (1.0 - x)), atmoColor * atmoColor, 0.5 * x);
  col = mix(col, vec3(1.0, 0.56, 0.34), term * 0.4);
  float back = pow(max(dot(rd, s), 0.0), 6.0) * halo * past;            // sunlight shining through the air from behind
  vec3 glow = (col * dens * lit + vec3(1.0, 0.8, 0.6) * back * 0.6) * air.z * air.w; float cover = 0.0; vec3 cl = vec3(0.0);
  // sheets of cloud that drift over the ground, seen from the ship only; they thin out on the way down, where the real heaps of cloud take over, and leave the landmark free
  float rc = air.x * 1.10, hc = rc * rc - b * b;
  if (hc > 0.0 && tca > 0.0 && air.w > 0.6 && bank.w > 0.0) {
    vec3 q = normalize(oc + rd * (tca - sqrt(hc))); float t = osg_FrameTime * 0.004, away_ = smoothstep(2.3, 4.2, sqrt(dot(oc, oc)) / air.x);
    vec3 qs = vec3(q.x * cos(t) - q.y * sin(t), q.x * sin(t) + q.y * cos(t), q.z), w = abs(qs); w = w * w; w /= w.x + w.y + w.z;
    vec3 warp = vec3(bankAt(qs + 0.37, w, 0.045)) - 0.5; float n = bankAt(qs + warp * vec3(0.9, 0.7, 0.3), w, 0.085), ns = bankAt(qs + warp * vec3(0.9, 0.7, 0.3) + s * 0.10, w, 0.085);
    float day = smoothstep(-0.12, 0.40, dot(q, s)), edge = smoothstep(0.0, 0.30, sqrt(hc) / rc);
    cover = smoothstep(0.60 - 0.2 * bank.w, 0.74 - 0.2 * bank.w, n) * away_ * edge * 0.86 * (1.0 - smoothstep(0.62, 0.86, dot(q, bank.xyz)));
    cl = mix(vec3(0.05, 0.06, 0.11), mix(vec3(0.60, 0.60, 0.70), vec3(1.0, 0.96, 0.90), clamp(0.55 + (n - ns) * 4.0, 0.0, 1.0)), day); cl = mix(cl, vec3(1.0, 0.62, 0.42), term * 0.35 * day);
  }
  o = vec4(glow + cl * cover, cover);
}"""

BELT_VS = """#version 150
uniform mat4 p3d_ModelViewProjectionMatrix; uniform mat4 p3d_ModelMatrix;
uniform vec3 camPos; uniform vec3 fogCol; uniform float fogDens;
in vec4 p3d_Vertex; in vec3 p3d_Normal; in vec4 p3d_Color; out vec3 col;
void main(){
  gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
  vec3 w = (p3d_ModelMatrix * p3d_Vertex).xyz; vec3 n = normalize(mat3(p3d_ModelMatrix) * p3d_Normal); vec3 L = normalize(-w);
  col = p3d_Color.rgb * (vec3(0.13, 0.13, 0.22) + vec3(1.15, 0.92, 0.66) * smoothstep(-0.15, 0.8, dot(n, L)));
  col = mix(col, fogCol, clamp(1.0 - exp(-length(camPos - w) * fogDens * 1.6), 0.0, 1.0));     // by day the haze of a world hides them
}"""
BELT_FS = """#version 150
in vec3 col; out vec4 o;
void main(){ o = vec4(col, 1.0); }"""

AIR = {'hollowmoon': 1.5, 'lumen': 1.15, 'skyhop': 0.85, 'hearth': 0.9, 'bloomfall': 0.8, 'tessera': 0.85, 'kettle': 0.85}    # how strongly each world's air glows


CLOUDY = {'hearth': 0.62, 'bloomfall': 0.70, 'skyhop': 0.80, 'kettle': 0.62, 'tessera': 0.35, 'lumen': 0.35, 'bazaar': 0.30, 'ironpeak': 0.35, 'hollowmoon': 0.85}


def atmosphere(p, color, simple=False, clear=None):
    """the shell that carries one planet's air"""
    V, F = geo.ico(4)
    pos = V[F].reshape(-1, 3)
    a = p.node.attachNewNode(geo.make_geom(*(w := geo.weld(pos * p.atmo_top, pos, np.ones((len(pos), 4))))[:3], 'atmo', w[3]))
    a.setDepthWrite(False); a.setLightOff(1); a.setFogOff(1); a.setBin('fixed', 10); a.hide(look.SHADOW_MASK)
    a.setAttrib(ColorBlendAttrib.make(ColorBlendAttrib.M_add, ColorBlendAttrib.O_one, ColorBlendAttrib.O_one_minus_incoming_alpha))
    if simple:
        a.hide()
    a.setShader(Shader.make(Shader.SL_GLSL, ATMO_VS, ATMO_FS), 10)
    a.setShaderInput('camPos', Vec3(0)); a.setShaderInput('center', Vec3(p.center)); a.setShaderInput('atmoColor', Vec3(*color))
    from . import heavens
    k = np.zeros(3) if clear is None else np.asarray(clear, float); a.setShaderInput('noise', heavens.noise_texture()); a.setShaderInput('bank', (float(k[0]), float(k[1]), float(k[2]), CLOUDY.get(p.id, 0.0)))
    p.atmo = a; p.atmo_side = None
    see_air(p, Vec3(p.center) + Vec3(0, 0, p.R * 9))
    return a


def see_air(p, cam):
    """every frame: only the half of the shell that can be seen is drawn, the near half from outside and the far half from inside"""
    a = p.atmo
    dist = (cam - p.center).length()
    side = dist > p.atmo_top * 1.01
    if side != p.atmo_side:
        p.atmo_side = side
        a.setAttrib(CullFaceAttrib.make(CullFaceAttrib.M_cull_clockwise if side else CullFaceAttrib.M_cull_counter_clockwise))
    k = max(0.0, min(1.0, (dist / p.R - 1.08) / (p.atmo_top / p.R - 1.08)))
    a.setShaderInput('camPos', cam)
    a.setShaderInput('air', (float(p.R) * 0.99, float(p.atmo_top), AIR.get(p.id, 1.0), k * k * (3 - 2 * k)))


def belt(root):
    """the ring of rocks at the edge of the system, lit by the sun"""
    rng = np.random.default_rng(99); b = Builder()
    for i in range(520):
        a = rng.uniform(0, math.tau); r = 760 + rng.normal(0, 28)
        o = np.array([math.cos(a) * r, math.sin(a) * r, rng.normal(0, 8)])
        v, f = geo.blob(rng.uniform(1.5, 6.0) * (1 if rng.random() > 0.05 else 2.5), 1, seed=i, squash=rng.uniform(0.5, 1))
        b.add(v, f, np.array([0.42, 0.38, 0.4]) * rng.uniform(0.8, 1.3), M=geo.rot_z(rng.uniform(0, 6)) @ geo.rot_x(rng.uniform(0, 6)), o=o)
    n = root.attachNewNode(b.node('belt')); n.hide(look.SHADOW_MASK)
    n.setShader(Shader.make(Shader.SL_GLSL, BELT_VS, BELT_FS), 10)
    return n


RING_TILT = 0.55      # how far a ring leans from lying level under the landmark


def ring_quat(landmark, center, lean, open_=0.0):
    """rings lie round the planet's waist as seen with its landmark on top, leaning sideways, so they never cross the
    landmark; open_ tips them a little toward the sun, so they do not shrink to a line from the usual side"""
    d = np.asarray(landmark, float); ts = -np.asarray(center, float); ts /= np.linalg.norm(ts)
    a = ts - d * (ts @ d); a /= np.linalg.norm(a); side = np.cross(d, a)
    n = d * math.cos(RING_TILT) + side * math.sin(RING_TILT) * lean + a * open_
    n /= np.linalg.norm(n)
    B = geo.basis_from_up(n)
    m = Mat3(*[float(B[i, j]) for j in range(3) for i in range(3)])
    q = Quat(); q.setFromMatrix(m); q.normalize()
    return q


# ------------------------------------------------------------------ the autopilot's way
def bezier(P, t):
    """a point of the curve through the four points P"""
    u = 1 - t
    return P[0] * (u ** 3) + P[1] * (3 * u * u * t) + P[2] * (3 * u * t * t) + P[3] * (t ** 3)


def clearance(P, bodies, n=60):
    """the smallest gap between the curve and any body, as (centre, radius, first t, last t that counts)"""
    best = 1e9
    for i in range(n + 1):
        t = i / n; q = bezier(P, t)
        for c, r, t0, t1 in bodies:
            if t0 <= t <= t1:
                best = min(best, (q - c).length() - r)
    return best


def cruise_path(p0, up0, end, up1, front, bodies, need=12.0):
    """the four points of a trip that ends in front of the pad, low, with the landmark ahead (front points from the landmark
    to the pad). Tries a few sweeps and takes the first that stays clear of every other world and the sun."""
    b = end + up1 * 20 + front * 24
    side = up1.cross(front)
    best = None
    for out in (120, 220):
        for h, f, s in ((70, 130, 0), (110, 100, 0), (80, 110, 90), (80, 110, -90), (170, 40, 0), (130, 60, 170), (130, 60, -170), (60, 260, 0)):
            for k in (0, 1, -1):
                P = (p0, p0 + up0 * out + side * (150 * k), b + up1 * h + front * f + side * s, b)
                c = clearance(P, bodies)
                if best is None or c > best[0]:
                    best = (c, P)
                if c >= need:
                    return P
    return best[1]
