"""Pictures from given places in a city: GENRE=open VIEWS="u,v,heading,pitch[,lift];..." (v counts from the gate)"""
gen = os.environ['GENRE']; C = lambda: g.inside.city
def go(v):
    q = [float(k) for k in v.split(',')]
    def f(): g.ui.close(); g.inside.travel_to(q[0], C().y0 + q[1], q[2]); g.pitch = q[3]; g.head.setP(q[3]); g.body.setZ(g.body.getZ() + (q[4] if len(q) > 4 else 0))
    return f
at(0.5, lambda: g.enter_hall(gen)); until(lambda: g.inside is not None and getattr(g.inside, "city", None) is not None and not g.fading if hasattr(g, "fading") else g.inside is not None and getattr(g.inside, "city", None) is not None)
at(float(os.environ.get("WAIT", 11)), lambda: None)
for i, v in enumerate(os.environ['VIEWS'].split(';')):
    at(0.1, go(v)); at(0.15 if v.count(',') > 3 else 1.3, shot(f'{i:02d}'))
