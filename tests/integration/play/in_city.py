"""Play some of the activities of a city, one after the other, in one game: GENRE=puzzle THEN=tram_ride,glass_books. Each file named there uses the helpers below."""
from cozy import halls
from cozy.game import EYE
city = lambda: getattr(g.inside, 'city', None) if g.inside is not None else None
def key(i, name=None, wait=1.6):
    """wait for a talk card, take a picture of it, answer with a number key"""
    until(lambda: g.chat.open and len(g.chat.options) > i, 60); at(wait, shot(name) if name else lambda: None); at(.1, lambda: g.messenger.send(str(i + 1)))
def ok(what, cond): at(.1, lambda: print('OK' if cond() else 'FAILED', what))
def stand(x, y, h, p=0):
    """stand in a room, or in the open with v counted from the gate"""
    def f():
        g.vel = Vec3(0)
        if city() is not None:
            g.inside.travel_to(x, city().y0 + y, h)
        else:
            g.body.setPos(halls.HALL_POS + Vec3(x, y, EYE)); g.body.setH(h)
        g.pitch = p; g.head.setP(p)
    return f
def press(what):
    """E on the thing whose words hold this"""
    until(lambda: g.focus is not None and what in g.focus.prompt, 20); at(.1, lambda: g.messenger.send('e'))
def enter(k):
    until(lambda: g.mode == 'home' and city() is not None, 60); at(.1, lambda: g.act(('place', k))); until(lambda: getattr(g.inside, 'key', None) == k, 90); at(1.0, lambda: None)
def leave():
    at(.1, lambda: (g.ui.close(), g.act(('leave_hall',)))); until(lambda: city() is not None, 60); at(.8, lambda: None)
at(0.5, lambda: g.enter_hall(os.environ['GENRE'])); until(lambda: city() is not None and getattr(city(), 'life', None) is not None, 200); at(1.0, lambda: None)
for name in os.environ['THEN'].split(','):
    exec(compile(open(os.path.join(os.path.dirname(os.environ['COZY_SCRIPT']), name + '.py'), encoding='utf8').read(), name, 'exec'))
