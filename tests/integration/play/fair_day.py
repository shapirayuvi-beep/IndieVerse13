"""Bounce Town's fair: over the roofs through a bubble, bop a mood, up in the balloon and out of it"""
A = lambda k: city().games[k]
at(.1, stand(-20, 72, 95, 0)); at(.5, shot('a_cannon')); at(.1, stand(3, 70, -40, 0)); at(.4, shot('b_square')); at(.1, lambda: g.act(('mg', 'city', 'cannon', 'start'))); at(.6, shot('c_view'))
at(.1, lambda: (g.body.setH(g.inside.root, -90), setattr(g, 'pitch', 47), g.head.setP(47))); at(.4, shot('d_aim')); at(.1, lambda: g.messenger.send('mouse1')); until(lambda: A('cannon').state == 'fly', 5); at(.9, shot('e_fly')); at(.6, shot('f_bubble')); until(lambda: A('cannon').v.z < -9, 8); at(.1, lambda: (setattr(g, 'pitch', -35), g.head.setP(-35))); at(.3, shot('g_down')); until(lambda: g.chat.open, 20); at(1.5, shot('h_caught'))
at(.1, lambda: print('cannon', A('cannon').stars_got, A('cannon').caught, A('cannon').pad)); ok('caught a game in the air', lambda: len(A('cannon').caught) >= 1); ok('stars', lambda: A('cannon').stars_got >= 1); ok('on a cushion', lambda: A('cannon').pad > 0); key(0, wait=.2); key(1, wait=.4)
at(.1, stand(15, 77, 0, -10)); at(.5, shot('i_booth')); at(.1, lambda: g.act(('mg', 'city', 'bop', 'start')))
def bop():
    b = A('bop'); o = g.camera.getPos(g.inside.root)
    for q in b.pops:
        if b.active and q['tub'] is not None and q['hit'] <= 0 and q.get('up', 0) > .8 and q['tag'] in ('fast', 'clever'):
            x, y, z = b.tubs[q['tub']]; t = Vec3(x, y, z + .75) - o; g.body.setH(g.inside.root, math.degrees(math.atan2(-t.x, t.y))); g.pitch = math.degrees(math.atan2(t.z, math.hypot(t.x, t.y))); g.head.setP(g.pitch); b.click(); return
at(1.6, shot('j_bop'))
for i in range(60): at(.25, bop); at(.13, shot('k_hit')) if i in (6,) else None
at(.1, shot('l_bop')); at(.1, lambda: setattr(A('bop'), 'clock', 39.5)); until(lambda: g.chat.open, 20); at(1.5, shot('m_mood')); at(.1, lambda: print('bops', A('bop').n, A('bop').count)); ok('bopped some', lambda: A('bop').n > 5); key(1, wait=.2)
at(.1, stand(20, 104, -65, 8)); at(.5, shot('n_balloon')); at(.1, lambda: g.act(('mg', 'city', 'balloon', 'start'))); key(0, 'o_hello'); key(0, wait=.4); at(1.4, shot('p_game')); at(.1, lambda: setattr(A('balloon'), 't', 45)); at(.2, lambda: (g.body.setH(g.inside.root, 150), setattr(g, 'pitch', -18), g.head.setP(-18))); at(.4, shot('q_high')); ok('high up', lambda: g.inside.player().z > 20)
at(.1, lambda: g.keys.__setitem__('space', True)); at(.2, lambda: g.keys.__setitem__('space', False)); at(1.0, shot('r_jump')); until(lambda: not A('balloon').active, 30); at(.6, shot('s_landed')); ok('back on your feet', lambda: g.inside.player().z < 25 and not A('balloon').active); at(.3, lambda: None)
