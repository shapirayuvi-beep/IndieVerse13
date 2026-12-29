"""Prism City, the glass library: take a book, read it, wish for it; then the three lost books"""
enter("glasslib")
at(.1, stand(0, 4.5, 0, 3)); at(.6, shot('a_room')); at(.1, stand(-4.1, 4.6, 90, -4)); at(.8, shot('b_shelf'))
at(.1, lambda: g.save['wish'].clear()); press('Take out'); at(1.0, shot('c_fly')); until(lambda: g.chat.open, 10); at(2.8, shot('d_open')); at(3.4, shot('e_open'))
key(0, 'f_offer', .1); at(1.2, shot('g_back')); ok('wished from a book', lambda: len(g.save['wish']) == 1); ok('the book went back', lambda: g.inside.books.out is None)
B = lambda: g.inside.books
at(.1, lambda: g.act(('mg', 'lost'))); key(0, 'h_riddle')
def right():
    w = B().hunt; k = B().q.index(w['q'][w['i']]); q = B().q[k]; c = q['home'] + q['u'] * .22 + q['f'] * 1.1; stand(c.x, c.y, math.degrees(math.atan2(q['f'].x, -q['f'].y)), -4)(); B().take(k)
def wrong(): w = B().hunt; B().take(next(k for k, q in enumerate(B().q) if q is not w['q'][w['i']]))
at(.1, wrong); ok('a wrong book is no answer', lambda: B().hunt['miss'] == 1 and B().out is None); at(.5, shot('i_wrong'))
for i in range(3): at(.1, right); key(1, f'j_right{i}', .8)
ok('all three found', lambda: B().hunt is None and 'panebooks' in g.save.d['mg_won'])
leave()
