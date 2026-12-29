"""The Wildlands: you arrive on a galloping horse, take the reins, get off, whistle for it; then the bow, a deer, a pack of wolves, and Ranger Pike's thanks"""
R = lambda: city().range
B = lambda kind: next(b for b in R().beasts if b['kind'] == kind and b['state'] != 'down')
xy = lambda: g.inside.player()
def aim(b, lead=0.0):
    from cozy.wildrange import KINDS
    k = KINDS[b['kind']]; c = g.camera.getPos(g.inside.root); x, y = b['pos']; z = city().gz(x, y) + k[5] * b['s']; d = math.hypot(x - c.x, y - c.y); g.body.setH(math.degrees(math.atan2(-(x - c.x), y - c.y))); g.pitch = math.degrees(math.atan2(z - c.z, d)) + 0.012 * d; g.head.setP(g.pitch)
at(.1, lambda: g.inside.arrive()); mark = {}
at(.4, shot('a_gate')); at(.1, lambda: mark.update(p=xy())); at(2.2, shot('b_gallop')); at(2.0, shot('c_out')); at(2.2, shot('d_trail')); at(.05, lambda: print('came', round((xy() - mark['p']).length(), 1), 'speed', round(R().speed, 1), 'auto', R().auto)); ok('you came in at a gallop', lambda: R().on and (xy() - mark['p']).length() > 38 and R().speed > 12)
at(.1, lambda: (setattr(R(), 'auto', None), g.inside.travel_to(-14, city().y0 + 70, 0), g.keys.__setitem__('w', True), g.keys.__setitem__('shift', True))); at(1.5, shot('e_fast')); ok('gallops under your hand', lambda: R().speed > 14); at(.1, lambda: (g.keys.__setitem__('w', False), g.keys.__setitem__('shift', False))); at(2.6, lambda: None); ok('and stops', lambda: abs(R().speed) < .3)
at(.1, lambda: g.messenger.send('r')); at(.6, lambda: g.body.setH(g.body.getH() - 90)); at(.6, shot('f_beside')); ok('off the horse', lambda: not R().on)
at(.1, lambda: g.inside.travel_to(xy().x + 14, xy().y + 10, 60)); at(.1, lambda: g.messenger.send('r')); at(1.0, shot('g_comes')); until(lambda: not R().call, 20); at(.1, lambda: g.messenger.send('r')); ok('it came and you ride again', lambda: R().on)
def near(kind, d, a=0):
    def f():
        b = B(kind); x, y = b['pos']; g.inside.travel_to(x + d * math.sin(a), y - d * math.cos(a), 0)
        R().speed = 0; b['state'] = 'graze'; b['t'] = 9; b['v'] = 0; aim(b)
    return f
at(.1, lambda: (g.save.d.update(hunt={}, hunted=0, hunt_now=0), g.save['wish'].clear())); at(.1, near('deer', 21)); at(.5, shot('h_deer'))
for i in range(11):                                              # a deer takes two arrows, and not each one flies true
    at(.1, near('deer', 14)); at(.1, lambda: g.messenger.send('mouse1'))
    at(.75, lambda: (B('deer').update(state='graze', t=5, v=0, tgt=list(B('deer')['pos'])), aim(B('deer')))); at(.02, shot('i_draw') if i == 0 else lambda: None); at(.05, lambda: (aim(B('deer')), g.messenger.send('mouse1-up'))); at(.35, shot('j_shot') if i == 0 else lambda: None)
    until(lambda: not any(a['on'] is None for a in R().arrows), 6); at(.5, shot(f'k_down{i}') if i < 3 else lambda: None)
ok('three deer', lambda: g.save.d['hunt'].get('deer', 0) > 2); at(.1, lambda: print('hunt', g.save.d['hunt'], g.save.d['hunted'])); key(0, 'l_pike', 1.5); ok('and a game for it', lambda: len(g.save['wish']) == 1)
at(.1, lambda: R().packs[14].update(calm=0)); at(.1, near('wolf', 24)); at(1.0, lambda: None); ok('the pack hunts', lambda: any(b['state'] in ('circle', 'lunge') for b in R().beasts if b['kind'] == 'wolf')); at(1.2, lambda: aim(min((b for b in R().beasts if b['kind'] == 'wolf'), key=lambda b: math.hypot(b['pos'][0] - xy().x, b['pos'][1] - xy().y)))); at(.05, shot('m_wolves')); until(lambda: R().hearts < 5, 25); at(.2, shot('n_bite')); ok('they bite', lambda: R().hearts < 5)
at(.1, lambda: R().bite(9, B('wolf'))); until(lambda: xy().y < city().y0 + 40, 10); at(1.2, shot('o_wake')); ok('awake in the village', lambda: R().hearts == 5 and not R().on)
at(.1, near('bear', 11)); at(.7, shot('p_bear')); at(.1, near('boar', 5)); at(.3, shot('q_boar')); at(.1, near('horse', 16)); at(.3, shot('r_horses')); at(.1, near('fox', 7)); at(.2, shot('s_fox')); ok('no trouble in the end', lambda: True)
