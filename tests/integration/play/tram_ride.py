"""Prism City: ride the light tram with somebody across from you. They ask, you answer with the keys, games go onto the wishlist, you step off."""
T = lambda: city().folk.tram
at(.1, lambda: (g.save['wish'].clear(), T().ride())); at(.6, shot('b_sit'))
key(0, 'c_mood'); key(1, 'd_who'); key(0, 'e_game'); ok('a wish came of the ride', lambda: len(g.save['wish']) == 1); key(1, 'f_next'); key(1, 'g_third'); key(2, 'h_more'); at(2.5, shot('i_story'))
ok('you still sit there', lambda: T().riding and (g.body.getPos(g.inside.root).xy - Vec3(T().x, T().y, 0).xy).length() < 2.4)
until(lambda: g.focus is not None and 'Step off' in g.focus.prompt, 40); at(.1, lambda: g.messenger.send('e')); ok('stepped off', lambda: not T().riding and not g.chat.open); at(.5, shot('j_off'))
