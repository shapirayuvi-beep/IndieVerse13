"""People and animals made in Blender (art/folk), moved by the graphics card.

    f = folk.figure(parent, 'critter', dye=((.3, .4, .5), (.6, .3, .2)), seed=4)      # None when the files are missing: draw the old shape then
    f.play('walk', 1.2); f.play('idle'); f.look(yaw, pitch); f.hold('hammer'); f.node.setPos(...)

Every movement is a few rows of one small image (art/lib/moves.py): for each picture and each bone a turn and a shift. The shader reads them, so a street
full of people costs the processor nothing between two changes of movement. In the simple look there are no shaders: the figures stand still in a relaxed
pose and the game bobs them as it always did. Figures look toward -Y.
"""
import json
import math
import zlib
from panda3d.core import BoundingSphere, ClockObject, ColorWriteAttrib, DepthTestAttrib, Geom, GeomNode, GeomTriangles, GeomVertexData, GeomVertexFormat, GeomVertexReader, GeomVertexWriter, LODNode, NodePath, RenderAttrib, SamplerState, Point3, Shader, TransparencyAttrib, Vec2, Vec4
from . import assets3d, look

# which models make up a kind; a figure takes one of them by its seed
KINDS = {k: [f'{a}_{m}' for m in b.split()] for k, a, b in (
    ('critter', 'folk_critter', 'bear rabbit fox mouse'), ('maker', 'folk_kettle', 'hog cat goose squirrel mole pig tortoise frog'), ('traveller', 'folk_traveller', 'badger otter ram owl'), ('cloak', 'folk_cloak', 'keeper patches hat shawl'),
    ('knight', 'folk_knight', 'great sallet beaked winged'), ('squire', 'folk_knight', 'sfox sbear sotter smouse'), ('robot', 'folk_robot', 'round lamp bell square'),
    ('ghost', 'folk_ghost', 'round bonnet small scarf'), ('jelly', 'folk_jelly', 'star fish sweets leaf'), ('astra', 'folk_astra', 'astra'),
    ('cat', 'folk_cat', 'smooth tabby long'), ('deer', 'folk_deer', 'stag doe young'), ('rabbit', 'folk_rabbit', 'up lop'), ('bunny', 'folk_rabbit', 'up lop'),
    ('sheep', 'folk_sheep', 'ewe bell brown'), ('horse', 'folk_horse', 'saddled grey bay'), ('beast', 'folk_beast', 'wolf fox boar bear'), ('pigeon', 'folk_pigeon', 'grey pale'), ('flock', 'folk_flock', 'ring'), ('cube', 'folk_cube', 'puzzle'))}
SWITCH = (7.0, 19.0, 120.0)
FADE = .35
_models, _moves = {}, None

SKIN = '''
uniform sampler2D moves; uniform vec4 clipA; uniform vec4 clipB; uniform vec4 blend; uniform vec4 headJ;
in vec4 joint; in vec4 weight;
void bone(int b, vec4 c, out vec4 q, out vec3 s){             // c: first row, rounds a second, start, pictures
  float f = fract(c.y * osg_FrameTime + c.z) * c.w; int i = int(f); int k = i + 1; if (k >= int(c.w)) k = 0; f -= float(i); int r = int(c.x);
  q = mix(texelFetch(moves, ivec2(2 * b, r + i), 0), texelFetch(moves, ivec2(2 * b, r + k), 0), f);
  s = mix(texelFetch(moves, ivec2(2 * b + 1, r + i), 0).xyz, texelFetch(moves, ivec2(2 * b + 1, r + k), 0).xyz, f);
}
vec3 spin(vec4 q, vec3 v){ return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
vec4 both(vec4 a, vec4 b){ return vec4(a.w * b.xyz + b.w * a.xyz + cross(a.xyz, b.xyz), a.w * b.w - dot(a.xyz, b.xyz)); }
void posed(int b, vec3 p, out vec3 at, out vec4 q){
  vec3 s; bone(b, clipA, q, s);
  float m = clamp((osg_FrameTime - blend.x) * blend.y, 0.0, 1.0);
  if (m < 1.0) { vec4 q2; vec3 s2; bone(b, clipB, q2, s2); m = m * m * (3.0 - 2.0 * m); if (dot(q, q2) < 0.0) q2 = -q2; q = mix(q2, q, m); s = mix(s2, s, m); }
  q = normalize(q); at = spin(q, p) + s;
}
vec3 skinned(vec3 p, float head, out vec4 turn){
  vec3 sum = vec3(0.0); vec4 first = vec4(0.0); turn = vec4(0.0); float whole = dot(weight, vec4(1.0));
  for (int i = 0; i < 4; i++) {
    float w = weight[i] / whole; if (w < 0.01) continue;
    vec3 at; vec4 q; posed(int(joint[i] + 0.5), p, at, q); sum += at * w; if (i == 0) first = q; turn += (dot(q, first) < 0.0 ? -q : q) * w;
  }
  turn = normalize(turn);
  if (head > 0.0 && (blend.z != 0.0 || blend.w != 0.0)) {     // the head turns to what it looks at, on top of the movement
    vec3 hp; vec4 hq; posed(int(headJ.w), headJ.xyz, hp, hq); vec2 a = blend.zw * head * 0.5;
    vec4 t = both(vec4(0.0, 0.0, sin(a.x), cos(a.x)), vec4(sin(a.y), 0.0, 0.0, cos(a.y))); sum = hp + spin(t, sum - hp); turn = both(t, turn);
  }
  if (turn.w < 0.0) turn = -turn;
  return sum;
}
'''


def _swap(src, *pairs):
    for a, b in pairs:
        assert src.count(a) == 1, a
        src = src.replace(a, b)
    return src


def _vs():
    """the world's vertex shader with the skin moved by its bones, handing on the turn for the directions in the image"""
    s = _swap(look.WORLD_VS, ('out vec3 wpos;', SKIN + 'out vec4 vturn; out vec3 dye; out vec3 wpos;'), ('void main(){\n  vec4 v = p3d_Vertex;', 'void main(){\n  vec4 v = p3d_Vertex; vec4 tq; v.xyz = skinned(v.xyz, p3d_Color.b, tq); vec3 nrm = spin(tq, p3d_Normal); vturn = tq; dye = p3d_Color.rga;'),
              ('mat3(p3d_ModelMatrix) * p3d_Normal', 'mat3(p3d_ModelMatrix) * nrm'), ('vcol = p3d_Color;', 'vcol = vec4(1.0);'), ('v.xyz + p3d_Normal * 0.16, 1.0);', 'v.xyz + nrm * 0.05, 1.0); spos.z -= 0.0044 * spos.w;'))
    a, b = s.index('  if (swayAmt > 0.0) {'), s.index('  gl_Position'); return s[:a] + s[b:]


def _fs():
    s = look._textured_fs()
    return _swap(s, ('flat in vec4 vturn;', 'in vec4 vturn; in vec3 dye; uniform vec4 dyeA; uniform vec4 dyeB; uniform float veil;'), ('cross(vturn.xyz, cross(vturn.xyz, n) + vturn.w * n)', 'cross(turn.xyz, cross(turn.xyz, n) + turn.w * n)'),
                 ('  vec4 orm = texture(ormTex, uv);', '  vec4 turn = normalize(vturn); vec4 orm = texture(ormTex, uv);'),
                 ('  o = vec4(col, base.a);', '  if (veil > 0.0) { float rim = 1.0 - abs(dot(n, V)); col = mix(col, base.rgb * 1.15, 0.35); o = vec4(col, clamp(veil + (1.0 - veil) * pow(rim, 1.5), 0.0, 1.0)); return; }\n  o = vec4(col, base.a);'),
                 ('  if (repaint.a > 0.0)', '  float lum = dot(base.rgb, vec3(0.3, 0.5, 0.2)) / 0.53; float hue = max(base.r, max(base.g, base.b)); hue = 1.0 - smoothstep(0.22, 0.45, (hue - min(base.r, min(base.g, base.b))) / max(hue, 0.02));      // rust and stains keep their own colour\n  base.rgb = mix(mix(base.rgb, dyeA.rgb * lum, dye.x * hue), dyeB.rgb * lum, dye.y * hue);\n  if (dye.z < 0.6) { o = vec4(base.rgb * 1.35, 1.0); return; }        // eyes and lamps that shine by themselves\n  if (repaint.a > 0.0)'))


def _depth_vs():
    # the map is made for buildings and lets the first metre of a shadow go; people are pulled a little toward the sun, so their shadow starts at their feet
    return _swap(look.DEPTH_VS, ('out vec2 uv;', 'out vec2 uv; uniform float osg_FrameTime; in vec4 p3d_Color;' + SKIN), ('void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;', 'void main(){ vec4 tq; gl_Position = p3d_ModelViewProjectionMatrix * vec4(skinned(p3d_Vertex.xyz, p3d_Color.b, tq), 1.0); gl_Position.z -= 0.0044;'))


def moves():
    """(the image, rows and speeds of every movement by rig) or None"""
    global _moves
    if _moves is None:
        f = assets3d.ROOT / 'models' / 'folk_moves.json'; t = assets3d._get(assets3d.ROOT / 'textures' / 'folk_moves.txo.pz'); found = False
        if t is not None and f.exists():
            t.setMinfilter(SamplerState.FT_nearest); t.setMagfilter(SamplerState.FT_nearest); found = (t, json.loads(f.read_text(encoding='utf8')))
        _moves = _moves or found
    return _moves or None


def shade_rule(rig):
    """figures need their own way into the sun's shadow map: the plain one would draw them stiff"""
    tmp = NodePath('folk-depth'); tmp.setShader(Shader.make(Shader.SL_GLSL, _depth_vs(), look.DEPTH_FS), 4000); tmp.setTwoSided(True, 4000)
    cam = rig.cam.node(); cam.setTagStateKey('shade'); cam.setTagState('folk', tmp.getState())


FEET = dict(cat=.2, rabbit=.17, pigeon=.1, deer=.4, sheep=.34, horse=.55, beast=.34, ghost=.3, jelly=.5, flock=0)          # how wide that patch is; .36 for the rest
SHADE = 45.0          # metres up to which people cast a sun shadow and have a dark patch at their feet


def model(name):
    """the shared original of a figure, ready to be copied"""
    if name in _models:
        return _models[name]
    mv = moves(); node = assets3d._get(assets3d.ROOT / 'models' / (name + '.bmz'))
    if node is None or mv is None:
        _models[name] = None; print('folk: no', name); return None
    src = NodePath(node); top = src if src.hasTag('set') else src.getChild(0); s = top.getTag('set'); tex = [assets3d.image(f'{s}_{k}') for k in ('col', 'nrm', 'orm')]
    if not all(tex) or top.getTag('rig') not in mv[1]:
        _models[name] = None; print('folk: images missing for', name); return None
    root = NodePath(name); root.setTag('rig', top.getTag('rig')); lod = LODNode('lod'); ln = root.attachNewNode(lod); near = 0.0
    k = float(top.getTag('size') or 1.0); solid = sorted(src.findAllMatches('**/lod*'), key=lambda c: c.getName())
    for i, c in enumerate(solid):
        far = SWITCH[2] * max(k, .55) if i == len(solid) - 1 else SWITCH[i] * k; c.setTexture(tex[0]); lod.addSwitch(far, near); start, near = near, far
        thin = src.find('**/veil' + c.getName()[3:]); g = ln.attachNewNode(c.getName())
        if not thin.isEmpty():
            # first only the depth, then the colour of what is nearest: one clean layer of cloth or jelly, however the triangles lie. Far away nobody sees the difference, so there it is drawn once
            thin.setTexture(tex[0]); thin.reparentTo(g); close = i < len(solid) - 1
            if close:
                deep = thin.copyTo(g); deep.setAttrib(ColorWriteAttrib.make(ColorWriteAttrib.C_off)); deep.setBin('fixed', 10, 5)
            thin.setTransparency(TransparencyAttrib.M_alpha); thin.setDepthWrite(not close); thin.setAttrib(DepthTestAttrib.make(RenderAttrib.MLessEqual)); thin.setBin('fixed', 11, 5); thin.setShaderInput('veil', float(top.getTag('veil') or .5))
        c.reparentTo(g)
        lo, hi = g.getTightBounds(); n = g; g = g.node(); g.setBounds(BoundingSphere(lo + (hi - lo) * .5, (hi - lo).length() * .5 + .8)); g.setFinal(True)      # room for raised arms and hops
        if i == len(solid) - 1 and far > SHADE > start:
            # beyond SHADE nobody casts a sun shadow: a full street of far, tiny shadows cost more than its people
            lod.setSwitch(i, SHADE, start); lod.addSwitch(far, SHADE); n.copyTo(ln).hide(look.SHADOW_MASK)
    if look.ACTIVE:
        look.draw_early(ln); ln.setShader(look._make('folk', _fs, _vs), 3); ln.setTag('shade', 'folk')
        for a, v in (('nrmTex', tex[1]), ('ormTex', tex[2]), ('repaint', Vec4(0)), ('moves', mv[0]), ('veil', 0.0)):
            ln.setShaderInput(a, v)
        h = mv[1][top.getTag('rig')]['head']; ln.setShaderInput('headJ', Vec4(*h[1:], h[0]) if h else Vec4(0))
    r = 0 if name.startswith('folk_things') else next((v for k2, v in FEET.items() if name.startswith('folk_' + k2)), .36)
    if r:
        for c in list(ln.getChildren())[:-1]:
            s2 = footing().copyTo(c); s2.setPos(0, 0, .025); s2.setScale(r, r * (1.5 if name.split('_')[1] in ('cat', 'deer', 'sheep', 'horse', 'beast') else 1), 1)
    _models[name] = root
    return root


FOOT_VS = '#version 150\nuniform mat4 p3d_ModelViewProjectionMatrix; in vec4 p3d_Vertex; in vec4 p3d_Color; out float a; void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; a = p3d_Color.a; }'
FOOT_FS = '#version 150\nin float a; out vec4 o; void main(){ o = vec4(0.02, 0.02, 0.04, a * a); }'
_foot = None


def footing():
    """the soft dark patch where somebody touches the ground: without it people float wherever there is no sun shadow"""
    global _foot
    if _foot is None:
        vd = GeomVertexData('foot', GeomVertexFormat.getV3c4(), Geom.UHStatic); v = GeomVertexWriter(vd, 'vertex'); c = GeomVertexWriter(vd, 'color'); t = GeomTriangles(Geom.UHStatic); v.addData3(0, 0, 0); c.addData4(0, 0, 0, .75)
        for i in range(16):
            v.addData3(math.cos(i * math.tau / 16), math.sin(i * math.tau / 16), 0); c.addData4(0, 0, 0, 0); t.addVertices(0, 1 + i, 1 + (i + 1) % 16)
        g = Geom(vd); g.addPrimitive(t); n = GeomNode('footing'); n.addGeom(g); _foot = NodePath('footing'); q = _foot.attachNewNode(n)
        q.setTransparency(TransparencyAttrib.M_alpha); q.setDepthWrite(False); q.setBin('fixed', 5); q.setDepthOffset(2); q.setLightOff(); q.hide(look.SHADOW_MASK)
        if look.ACTIVE:
            q.setShader(Shader.make(Shader.SL_GLSL, FOOT_VS, FOOT_FS), 5)
    return _foot


_dyed = {}


def simple_colours(root, name, a, b):
    """in the simple look the corners' masks would show as paint: a copy of the model with the dyes themselves in its corners"""
    k = (name, a, b)
    if k not in _dyed:
        r = root.copyTo(NodePath('dyed')); grey = .55
        for gp in r.findAllMatches('**/+GeomNode'):
            gn = gp.node()
            if gn.getName() == 'footing':
                continue
            for i in range(gn.getNumGeoms()):
                vd = gn.modifyGeom(i).modifyVertexData(); rd = GeomVertexReader(vd, 'color'); cols = [tuple(rd.getData4()) for _ in range(vd.getNumRows())]; w = GeomVertexWriter(vd, 'color')
                for c in cols:
                    d = a if c[0] > .5 else b if c[1] > .5 else None; w.setData4(*((min(1.0, v / grey) for v in d) if d else (1, 1, 1)), 1)
        _dyed[k] = r
    return _dyed[k]


def now():
    return ClockObject.getGlobalClock().getFrameTime()


class Figure:
    """one person or animal. `node` is moved by the game; everything inside it by play(), look() and hold()"""

    def __init__(self, parent, name, seed=0, name_as=None):
        self.node = parent.attachNewNode(name_as or name); self.body = model(name).copyTo(self.node); self.name = name; self.rig = self.body.getTag('rig')
        self.info = moves()[1][self.rig]; self.seed = seed % 997; self.clip = None; self.gaze = [0.0, 0.0]; self.row = (0.0, 0.0, 0.0, 1.0); self.t0 = -10.0; self.fade = 1 / FADE; self.shown = [0.0, 0.0]
        self.colours = [(.5, .5, .5), (.5, .5, .5)]; self.dye(*self.colours); self.play('idle', start=(self.seed * .377) % 1, fade=0)

    def _set(self, k, v):
        if look.ACTIVE:
            self.node.setShaderInput(k, v)

    def play(self, clip, rate=1.0, start=None, fade=FADE):
        """go over to a movement; the same one again only changes its speed. start 0 begins it at its first picture"""
        c = self.info['clips']; clip = clip if clip in c else 'idle'; row, speed = c[clip]; rate = round(rate * speed, 3)
        if clip == self.clip and abs(rate - self.row[1]) < .12 * max(rate, .01) and start is None:
            return
        t = now(); same = clip == self.clip; ph = (self.row[1] * t + self.row[2] - rate * t) % 1.0 if same and start is None else ((start if start is not None else (self.seed * .618) % 1) - rate * t) % 1.0
        old = self.row; self.row = (float(row), rate, ph, float(self.info['frames'])); self.clip = clip
        if not same:
            self.t0 = t if fade else -10.0; self.fade = 1 / fade if fade else 1.0; self._set('clipB', Vec4(*old)); self._mix()
        self._set('clipA', Vec4(*self.row))

    STRIDE = dict(biped=.86, ghost=2.2, jelly=1.5, cat=.36, deer=1.0, rabbit=.5, sheep=.7, horse=2.6, beast=1.3, bird=.12, cube=.5)      # metres in one round of the walk

    def walk(self, speed, clip='walk'):
        """walk (or run) so fast that the feet do not slide"""
        clip = clip if clip in self.info['clips'] else 'walk'
        self.play(clip, speed / self.STRIDE.get(self.rig, 1.0) / self.info['clips'][clip][1] / (2.2 if clip == 'run' else 1.0))

    def rest(self, t):
        """stand about; now and then shift to the other leg and look round"""
        long = 1 / self.info['clips']['idle2'][1]; self.play('idle2' if (t + self.seed * 1.7) % (long * 3) < long else 'idle')

    def roam(self, pause, speed, petted, t):
        """an animal: walks, runs when it is in a hurry, eats or looks about, and sits down to be stroked"""
        if pause <= 0:
            self.walk(speed, 'run' if speed > 1.6 else 'walk')
        else:
            self.play('sit') if petted else self.rest(t)

    def _mix(self):
        self.shown = list(self.gaze); self._set('blend', Vec4(self.t0, self.fade, math.radians(self.gaze[0]), math.radians(self.gaze[1])))

    def look(self, yaw, pitch, dt):
        """turn the head toward (yaw, pitch) degrees, a little at a time"""
        k = min(1.0, dt * 5); self.gaze = [a + (b - a) * k if abs(b - a) > .3 else b for a, b in zip(self.gaze, (yaw, pitch))]
        if abs(self.gaze[0] - self.shown[0]) + abs(self.gaze[1] - self.shown[1]) > .4:
            self._mix()

    def look_at(self, x, y, z, dt, far=9.0, most=58):
        """look at a place in the parent's space while it is near and not behind the back; look ahead otherwise"""
        p = self.node.getPos(); dx, dy = x - p.x, y - p.y; d = math.hypot(dx, dy); yaw = (math.degrees(math.atan2(dx, -dy)) - self.node.getH() + 180) % 360 - 180
        if d < far and abs(yaw) < 105:
            self.look(max(-most, min(most, yaw)), max(-22, min(25, -math.degrees(math.atan2(z - p.z - 1.3, max(d, .5))))), dt); return True
        if self.gaze != [0.0, 0.0]:
            self.look(0.0, 0.0, dt)
        return False

    def dye(self, a=None, b=None):
        if not look.ACTIVE:
            self.colours = [tuple(round(float(v), 2) for v in c[:3]) if c is not None else o for c, o in zip((a, b), self.colours)]
            self.body.removeNode(); self.body = simple_colours(model(self.name), self.name, *self.colours).copyTo(self.node); return
        for k, c in (('dyeA', a), ('dyeB', b)):
            if c is not None:
                k2 = min(1.0, .8 / max(*c[:3], .01)); self._set(k, Vec4(*(v * k2 for v in c[:3]), 1))      # nothing in the sun is whiter than chalk

    def hold(self, name):
        """put a tool in the hands: a model of folk_things that follows the same bones"""
        m = model('folk_things_' + name)
        if m is not None and not look.ACTIVE:
            m = simple_colours(m, 'things_' + name, (.5, .5, .5), (.5, .5, .5))
        return m.copyTo(self.node) if m is not None else None


def figure(parent, kind, dye=None, seed=0, which=None, name=None):
    """a new figure of a kind, or None when the old shapes have to do"""
    if not assets3d.on() or kind not in KINDS:
        return None
    names = KINDS[kind]; n = next((m for m in names if which and m.endswith('_' + which)), None) or names[seed % len(names)]
    if model(n) is None:
        return None
    f = Figure(parent, n, seed, name); f.dye(*(dye or ()))
    return f


def seed_of(text):
    """the same number for the same name in every game"""
    return zlib.crc32(text.encode())


CLOTH = [((.30, .38, .36), (.60, .33, .22)), ((.55, .40, .24), (.27, .34, .42)), ((.42, .25, .24), (.66, .56, .38)), ((.35, .41, .28), (.63, .44, .22)), ((.28, .33, .45), (.62, .52, .38)), ((.60, .47, .30), (.38, .26, .30)),
         ((.47, .33, .40), (.50, .52, .40)), ((.58, .52, .42), (.33, .42, .40)), ((.33, .30, .36), (.66, .42, .28)), ((.62, .42, .32), (.32, .38, .30))]      # worn, earthy cloth and one livelier piece


METAL = [((.60, .42, .28), (.30, .40, .42)), ((.36, .47, .50), (.70, .52, .28)), ((.66, .60, .50), (.52, .27, .22)), ((.42, .48, .36), (.66, .50, .32)), ((.52, .38, .50), (.62, .60, .54)), ((.34, .40, .54), (.66, .42, .26))]       # painted sheet metal
HERALD = [((.52, .20, .18), (.70, .58, .32)), ((.22, .32, .46), (.68, .64, .54)), ((.30, .40, .28), (.70, .60, .34)), ((.42, .26, .40), (.68, .62, .50)), ((.62, .46, .20), (.24, .28, .34))]                                    # tabards
NIGHT = [((.24, .26, .32), (.42, .33, .24)), ((.31, .25, .30), (.36, .38, .34)), ((.26, .31, .29), (.46, .32, .22)), ((.35, .29, .23), (.28, .32, .40)), ((.29, .22, .24), (.44, .40, .30))]                                       # cloaks by lamplight
JELLY = [((.95, .52, .56), (1, 1, 1)), ((.48, .72, .92), (1, 1, 1)), ((.96, .80, .42), (1, 1, 1)), ((.60, .84, .54), (1, 1, 1)), ((.78, .60, .92), (1, 1, 1))]
PALETTES = dict(robot=METAL, knight=HERALD, squire=HERALD, cloak=NIGHT, jelly=JELLY)


def dyes(kind, col, acc, name):
    """the two cloth colours of somebody: always the same for the same name"""
    p = PALETTES.get(kind, CLOTH); return p[seed_of(kind + name) % len(p)]


# the people with a name: which figure of their kind they are, what they hold, and what they do until you come
ROLES = {
    'Mabel': ('bear', 'spoon bowl', 'stir'), 'Pip': ('mouse', 'basket', 'polish'), 'Grandpa Oak': ('rabbit', 'book', 'read'), 'Clementine': ('fox', 'cup', 'polish'),
    'Barnaby': ('bear', None, 'idle'), 'Hazel': ('mouse', 'knitting', 'polish'), 'Tumble': ('fox', 'lute', 'play'), 'Fig': ('rabbit', None, 'idle'),
    'Old Tobias': ('keeper', None, 'idle'), 'Wren': ('patches', 'broom', 'sweep'), 'Madame Wisp': ('shawl', 'crystal', 'polish'), 'Brother Ash': ('patches', 'book', 'read'),
    'Nell': ('shawl', 'spoon bowl', 'stir'), 'Mister Hollis': ('hat', 'cup', 'polish'), 'Pale Agnes': ('bonnet', None, 'idle'), 'Crispin': ('keeper', None, 'wave'),
    'Sir Bram': ('winged', 'sword', 'salute'), 'Kestrel': ('sfox', 'bow', 'hold'), 'Old Mags': ('sbear', 'hammer', 'hammer'), 'Tamsin': ('smouse', 'sword', 'salute'),
    'The Herald': ('sallet', 'horn', 'hold'), 'Ivo': ('sotter', 'brush shield', 'stir'), 'Captain Rook': ('great', None, 'salute'), 'Dame Lysa': ('beaked', 'book', 'read'),
    'Juniper': ('otter', 'basket', 'polish'), 'Old Fen': ('badger', 'rod', 'hold'), 'Marlow': ('owl', 'brush palette', 'stir'), 'Ada': ('ram', 'crook', 'hold'),
    'Sola': ('owl', 'book', 'read'), 'Ranger Pike': ('badger', 'crook', 'hold'), 'Teo': ('otter', 'cup', 'polish'), 'Wick': ('ram', 'broom', 'sweep'),
    'Unit Seven': ('round', None, 'idle'), 'Professor Quill': ('lamp', 'book', 'read'), 'Lumi': ('lamp', 'crystal', 'polish'), 'Gearwin': ('bell', 'hammer', 'hammer'),
    'Vela': ('square', 'brush palette', 'stir'), 'Bit': ('square', None, 'wave'), 'Archivist Mox': ('bell', 'book', 'read'), 'Echo': ('round', None, 'talk'),
    'Bounce': ('star', None, 'job'), 'Captain Spring': ('fish', None, 'job'), 'Lolli': ('sweets', None, 'idle'), 'Zip': ('star', None, 'walk'),
    'Grandma Gum': ('sweets', None, 'job'), 'Coach Hop': ('fish', None, 'talk'), 'Twirl': ('leaf', None, 'wave'), 'Nimbus': ('leaf', None, 'idle'),
}
SMALL = {'Bit': .72, 'Zip': .85, 'Pip': .9}                         # a few are described as small


def role(name):
    """(figure, tools, what they do until you come) of somebody with a name"""
    fig, tools, job = ROLES.get(name, (None, None, 'idle')); return fig, (tools or '').split(), job


def kind_of(name, kinds, usual):
    """which of a city's kinds somebody with a name belongs to: the one that has their figure"""
    fig = role(name)[0]; return next((k for k in kinds if fig and any(m.endswith('_' + fig) for m in KINDS.get(k, ()))), usual)
