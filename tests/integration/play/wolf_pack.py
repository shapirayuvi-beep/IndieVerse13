"""The Wildlands: a pack that hunts comes close, circles and bites; the wolves never stand still against something"""
R = lambda: city().range
def by():
    r = R(); b = next(q for q in r.beasts if q['kind'] == 'wolf'); r.auto = None; r.packs[b['herd']['n']].update(calm=0); g.inside.travel_to(b['pos'][0], b['pos'][1] - 24, 0); r.speed = 0
W = lambda: [q for q in R().beasts if q['kind'] == 'wolf' and q['herd'] is next(b for b in R().beasts if b['kind'] == 'wolf')['herd']]
PATH, HEARTS = [[] for _ in range(4)], []
def tell():
    HEARTS.append((R().t, R().hearts)); [PATH[k].append(tuple(q['pos'])) for k, q in enumerate(W()[:4])]; p = g.inside.player(); [print('  held', k, round(city().gz(*q['pos']), 2), 'round', round(q.get('round', 0), 2), 'held', round(q.get('held', 0), 2), 'way', q.get('way'), 'safe', R()._safe(*q['pos']), 'home', [round(q['herd']['home'][0]), round(q['herd']['home'][1] - city().y0)], 'near', [(round(cx - q['pos'][0], 1), round(cy - q['pos'][1], 1), round(r, 1)) for cx, cy, r in g.inside._gc.get(g.inside._cell(*q['pos']), ()) if math.hypot(cx - q['pos'][0], cy - q['pos'][1]) < r + 2]) for k, q in enumerate(W()[:4]) if len(PATH[k]) > 1 and math.dist(PATH[k][-1], PATH[k][-2]) < .3]; print('t', round(R().t, 1), 'me', round(p.x), round(p.y - city().y0), [(q['state'], round(q['pos'][0], 1), round(q['pos'][1] - city().y0, 1), round(q['h'] % 360), round(q['v'], 1), round(q['t'], 1)) for q in W()], 'hearts', R().hearts)
at(.1, by)
for i in range(16): at(.5, tell)
ok('no wolf stands still', lambda: all(sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(t, t[1:])) > 6 for t in PATH))
until(lambda: R().hearts < 5, 40); at(.1, tell); at(.1, shot('wolves')); ok('they bite', lambda: R().hearts < 5)
for i in range(16): at(.5, tell)
ok('a breath between two bites', lambda: all(a[1] - b[1] < 2 for a in HEARTS for b in HEARTS if 0 < b[0] - a[0] < 1.5))
