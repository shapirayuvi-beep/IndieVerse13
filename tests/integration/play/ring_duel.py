"""Ironhold: a duel in the ring (a blow caught on the shield, blows struck, won), then lost; whoever you met shows a game"""
D = lambda: city().games['duel']; import random as rnd
at(.1, stand(-5, 91, 0, -2)); at(.6, shot('a_champions')); at(.1, lambda: g.act(('mg', 'city', 'duel', 'start', 0))); at(.5, shot('b_greet')); until(lambda: D().state == 'wait', 20)
def face():
    p = g.inside.player(); d = D(); g.body.setH(g.inside.root, math.degrees(math.atan2(-(d.x - p.x), d.y - p.y)))
for k, s in enumerate('rlo'):
    until(lambda: D().state in ('wait', 'step') and math.hypot(D().x - g.inside.player().x, D().y - g.inside.player().y) < 3.1 and D().left > 0, 30)
    at(.05, lambda s=s: (setattr(rnd, 'choice', lambda q, s=s: s if q == 'rlo' else q[0]), setattr(D(), 'left', 0.0), setattr(D(), 'open', 0.0))); until(lambda: D().state == 'wind', 10); at(.02, lambda: (face(), g.keys.__setitem__('mouse3', True))); at(.4, shot('c_wind_' + s)); until(lambda: D().state in ('open', 'wait'), 10); at(.02, shot('d_caught_' + s)); at(.1, lambda: g.keys.__setitem__('mouse3', False))
    at(.05, lambda: (face(), g.messenger.send('mouse1'))); at(.12, shot('e_cut_' + s)); at(.5, lambda: None)
ok('caught three', lambda: D().mine == 5); at(.1, lambda: print('hearts', D().mine, D().theirs)); ok('the blows count', lambda: D().theirs < 4 or not D().active)
def finish(): (setattr(D(), 'theirs', 1), setattr(D(), 'open', 1.0), face(), g.messenger.send('mouse1')) if D().active and D().swing >= 1 else None
for i in range(8): at(.6, finish)
until(lambda: not D().active and g.chat.open, 20); at(1.4, shot('f_prize')); ok('beaten', lambda: 'Squire Fennel' in g.save.d.get('duels', [])); key(3, wait=.2); until(lambda: D().active, 10); ok('once more', lambda: D().active)
until(lambda: D().mine < 5, 40); at(.05, shot('g_hit')); at(.1, lambda: setattr(D(), 'mine', 0)); until(lambda: g.chat.open and len(g.chat.options) > 1, 20); ok('beaten and still a game', lambda: not D().active); key(0, wait=.3); ok('on the wishlist', lambda: len(g.save['wish']) > 0)
