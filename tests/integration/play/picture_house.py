"""Kettleton, The Little Moon: sit down, a trailer plays, you are asked about your wishlist, the next trailer starts"""
enter('cinema'); at(.1, lambda: g.save['wish'].clear()); P = lambda: g.inside.screen
at(.1, lambda: g.act(('mg', 'sit'))); at(1.6, shot('a_sit')); at(3, shot('b_trailer')); at(4, shot('c_trailer')); at(4, shot('d_trailer'))
key(0, 'e_ask', .8); ok('the game is on the wishlist', lambda: len(g.save['wish']) == 1); until(lambda: P().reel.playing, 20); ok('and another trailer runs', lambda: P().reel.playing and P().reel.gid not in g.save['wish']); at(2.5, shot('f_next')); leave()
