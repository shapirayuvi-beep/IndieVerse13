"""The cabin: the rack by the door holds the letters sent home from Kettleton; E reads them, and a game in them can still be wished for"""
at(.5, lambda: (g.save.d.__setitem__('letters', ['teacup', 'moths', 'pipmoon', 'lantern', 'ring9']), g.save['wish'].clear())); at(.1, lambda: g.enter_home()); until(lambda: g.mode == 'home' and g.inside is g.home, 60); at(1.0, lambda: None)
I = lambda: next(i for i in g.inside.items if i[2] == ('letters',))
def go(d):
    def f(): p = I()[0]; g.body.setPos(g.inside.root, p.x, p.y + d, 1.7); g.body.setH(g.inside.root, 180); g.pitch = -4; g.head.setP(-4); g.vel = Vec3(0)
    return f
at(.1, go(2.6)); at(.6, shot('a_rack')); at(.1, go(.7)); at(.5, shot('b_near')); at(.1, lambda: print('FOCUS', g.focus and g.focus.prompt)); at(.1, lambda: g._on_e()); at(1.2, shot('c_letters')); at(.1, lambda: print('OK' if g.ui.open or g.chat.open else 'FAILED', 'the letters open'))
