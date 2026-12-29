"""Ironhold: three rides with the lance, and the siege yard"""
J = lambda: city().games['joust']; Z = lambda: city().games['siege']
at(.1, stand(-33, 134, -60, -4)); at(.5, shot('h_tilt')); at(.1, lambda: g.act(('mg', 'city', 'joust', 'start'))); at(.6, shot('i_ready')); at(.1, lambda: g.keys.__setitem__('w', True))
def point():
    j = J(); o = g.camera.getPos(g.inside.root); t = j._target() - o; g.body.setH(g.inside.root, math.degrees(math.atan2(-t.x, t.y))); g.pitch = math.degrees(math.atan2(t.z, math.hypot(t.x, t.y))); g.head.setP(g.pitch)
for r in range(3):
    until(lambda r=r: not J().active or J().run == r + 1 and J().fx - J().x < 22, 30); at(.01, point); at(.1, shot('j_near') if r == 0 else point); until(lambda: J().fx - J().x < 9 or point(), 20); at(.01, shot('k_meet') if r == 0 else point); until(lambda: J().met or point(), 10); at(.05, shot('l_crash') if r == 0 else lambda: None)
until(lambda: not J().active, 40); at(.1, lambda: (g.keys.__setitem__('w', False), print('score', J().score))); ok('three rides', lambda: J().run == 3 and J().score[0] >= 4); at(1.2, shot('m_after')); key(1, wait=.2)
at(.1, stand(10, 93, -30, 0)); at(.6, shot('n_yard')); at(.1, lambda: g.act(('mg', 'city', 'siege', 'start'))); at(.8, shot('o_ready'))
def throw(h, w):
    until(lambda: not Z().active or Z().shot is None and Z().kick <= 0, 20); at(.1, lambda: (g.body.setH(g.inside.root, h), g.messenger.send('mouse1'))); until(lambda: Z().wind >= w or not Z().active, 10); at(.01, lambda: g.messenger.send('mouse1-up'))
throw(2, .55); at(.8, shot('p_flight')); at(.6, shot('q_hit')); throw(-3, .58); throw(6, .58); at(1.4, shot('r_wall')); throw(2, .62); throw(-1, .52); throw(5, .5)
until(lambda: not Z().active, 30); at(.1, lambda: print('down', Z().down)); at(1.0, shot('s_done')); ok('the wall came down', lambda: Z().down >= 8); ok('and a game', lambda: g.chat.open)
