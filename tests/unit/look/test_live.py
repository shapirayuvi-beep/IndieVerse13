"""look.live: a shader value that is written in place must reach the picture and must not change the state of the node."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'game'))
from panda3d.core import CardMaker, NodePath, Shader, Vec3, Vec4, loadPrcFileData          # noqa: E402

loadPrcFileData('', 'window-type offscreen\naudio-library-name null\nwin-size 64 64\nsync-video 0')
from direct.showbase.ShowBase import ShowBase          # noqa: E402
from cozy import look          # noqa: E402

VS = '#version 150\nuniform mat4 p3d_ModelViewProjectionMatrix; in vec4 p3d_Vertex; void main(){ gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex; }'
FS = '#version 150\nuniform vec4 a; uniform vec3 b; uniform float c; out vec4 o; void main(){ o = vec4(a.r, b.g, c, 1.0); }'
BASE = ShowBase()


class TestLive(unittest.TestCase):
    def setUp(self):
        self.root = BASE.render.attachNewNode('r'); self.root.setShader(Shader.make(Shader.SL_GLSL, VS, FS))
        cm = CardMaker('card'); cm.setFrame(-9, 9, -9, 9); self.root.attachNewNode(cm.generate()).setPos(0, 5, 0)

    def tearDown(self): self.root.removeNode()

    def put(self, r, g, b): look.live(self.root, 'a', Vec4(r, 0, 0, 1)); look.live(self.root, 'b', Vec3(0, g, 0)); look.live(self.root, 'c', b)

    def seen(self):
        from panda3d.core import PNMImage
        BASE.graphicsEngine.renderFrame(); BASE.graphicsEngine.renderFrame(); p = PNMImage(); BASE.win.getScreenshot(p); return tuple(round(v, 1) for v in p.getXel(32, 32))

    def test_every_new_value_reaches_the_picture(self):
        for v in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.2, 0.4, 0.8)):
            self.put(*v); self.assertEqual(self.seen(), v)

    def test_the_state_stays_the_same(self):
        self.put(1, 0, 0); s = self.root.getState(); self.put(0, 1, 0.5); self.assertEqual(s.this, self.root.getState().this)

    def test_a_fixed_value_in_between_is_noticed(self):
        self.put(1.0, 0.0, 0.0); self.root.setShaderInput('c', 1.0); self.assertEqual(self.seen(), (1.0, 0.0, 1.0)); self.put(0.0, 0.0, 0.4); self.assertEqual(self.seen(), (0.0, 0.0, 0.4))

    def test_two_nodes_do_not_share(self):
        q = NodePath('q'); look.live(q, 'c', 0.9); self.put(0.0, 0.0, 0.2); look.live(q, 'c', 0.6); self.assertEqual(self.seen(), (0.0, 0.0, 0.2))


if __name__ == '__main__':
    unittest.main()
