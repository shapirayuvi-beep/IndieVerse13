"""Kettleton, The Golden Crust: bake your own game, from the dough to the picture on the pie"""
enter('bakery'); B = lambda: g.inside.mg.game; at(.1, stand(4.1, 7.0, 0, -14)); press('Bake your own game')
key(1, 'a_dough'); key(1, 'b_filling'); key(1, 'c_spice'); key(0, 'd_who')
for i in range(3): until(lambda i=i: B().phase == 'knead' and B().turns == i and abs(B().v - B().zone) < B().wide * .7, 40); at(.02, shot(f'e_knead{i}') if i == 0 else lambda: None); at(.02, lambda: g.messenger.send('e'))
until(lambda: B().phase == 'oven' and abs(B().v - B().zone) < B().wide * .6, 40); at(.02, shot('f_oven')); at(.02, lambda: g.messenger.send('e')); at(1.0, shot('g_out')); until(lambda: g.chat.open, 20)
ok('it suits what went in', lambda: len({'scary', 'story', 'solo', 'long'} & __import__('cozy.finds', fromlist=['x']).tags(B().order[0])) >= 3); key(1, 'h_game', 3); key(0, 'i_slice', 2); ok('baking is over', lambda: not g.inside.mg.active); leave()
