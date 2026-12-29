"""Kettleton, the post halt: a letter with a game, sent home; then Marjoram's next one is refused"""
enter('post'); at(.1, lambda: g.save.d.pop('letters', None)); at(.1, stand(1.3, 5.0, 0, 0)); press('letter'); at(.7, shot('a_flies')); key(0, 'b_letter', 4); at(.5, shot('c_sent')); ok('one letter at home', lambda: len(g.save.d['letters']) == 1)
key(1, 'd_second', 2); key(0, 'e_third', 1); key(3, 'f_fourth', 1); ok('two letters at home', lambda: len(g.save.d['letters']) == 2); at(1.5, lambda: None); ok('no more post', lambda: g.inside.mg.way is None and not g.chat.open); leave()
