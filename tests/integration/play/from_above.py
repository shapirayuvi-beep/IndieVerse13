"""Pictures of a city from above and what stands where, to plan new things in it"""
def show():
    c = city(); print('plaza', c.plaza, 'y0', c.y0, 'arena', c.arena, 'full', c.full)
    for p in c.parks: print('park', p)
    print('boards', c.boards); print('springs', c.springs); print('dummies', getattr(c.life, 'dummy_spots', None)); print('xs', c.xs, 'ys', c.ys); print('shrines', [(s['title'], round(s['x']), round(s['y'] - c.y0), round(s['z'])) for s in c.shrines]); print('items', len(c.items))
at(.1, show)
def up(x, v, h, p, z):
    def f(): stand(x, v, h, p)(); b = g.body.getPos(); g.body.setPos(b.x, b.y, b.z + z)
    return f
for n, a in enumerate(((0, 30, 0, -50, 70), (0, 75, 0, -89, 95), (0, 130, 0, -89, 95), (0, 60, 0, -12, 14), (0, 100, 180, -12, 14))): at(.2, up(*a)); at(.03, shot(f'v{n}')); 
