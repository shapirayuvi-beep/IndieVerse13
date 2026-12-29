"""Walk up to the cabin on Hearth from all round, as a player does, press E, and come out again."""
import numpy as np
P = g.world.by_id['hearth']; cab = next(i for i in P.interactables if i.action == ('room',))
def put(k):
    def f():
        g.mode = 'foot'; g.ui.close(); up = Vec3(cab.pos - P.center); up.normalize(); a = math.radians(45 * k)
        to = P.pad_point - cab.pos; to -= up * to.dot(up); to.normalize(); sd = up.cross(to); q = cab.pos + (to * math.cos(a) + sd * math.sin(a)) * 11 - P.center; q.normalize()
        g.body.setPos(P.surface(np.array([q.x, q.y, q.z])) + q * 1.7); g._orient(g.body, q, cab.pos); g.pitch = 0; g.head.setP(0); g.keys['w'] = True
    return f
def note(k, what):
    return lambda: (g.keys.__setitem__('w', False), print('CABIN', 45 * k, what, 'mode', g.mode, 'home', g.inside is not None and g.inside is g.home, 'focus', g.focus and g.focus.prompt, 'dist', round((cab.pos - g.body.getPos()).length(), 2), 'open', g.ui.open))
at(0.5, lambda: g.teleport('hearth')); at(3.0, lambda: None)
for k in range(8):
    at(0.2, put(k)); at(2.6, note(k, 'near')); at(0.1, shot(f'c{k}')); at(0.1, lambda: g._on_e()); at(2.5, note(k, 'after E')); at(0.1, shot(f'c{k}_in')); at(0.1, lambda: g.leave_home() if g.mode == 'home' else None); at(1.6, note(k, 'out'))
