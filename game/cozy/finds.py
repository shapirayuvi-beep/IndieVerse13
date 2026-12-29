"""Finding a game for somebody: what each game feels like, which one suits a wish, and the wishlist without leaving what you are doing.

Every activity that ends in a game (the ride with a traveller, the glass books, the cinema, the letters, the bakery, the duels) asks here,
so that all of them learn from each other: what you wished for or turned down in one place counts in all the others."""
import random

from .data import GAME, GAMES

# how a game feels. Moods: calm, scary, fast, clever, wander, story, funny. Company: solo, friends. Time: short, long
TAGS = {
    'ironbloom': 'fast friends long', 'lowtide': 'fast friends short', 'shardball': 'fast funny friends short', 'rookruin': 'clever friends long calm',
    'lantern': 'scary story solo long', 'hollowpines': 'scary story funny solo long', 'whisper': 'scary clever story solo long', 'marrow': 'scary funny solo short',
    'wildroot': 'calm wander solo long', 'saltwind': 'wander friends long calm', 'paperskies': 'wander clever story solo long', 'moths': 'wander story solo long',
    'teacup': 'calm solo long', 'mossymail': 'calm funny story solo short', 'ring9': 'calm funny friends long', 'snowdrop': 'calm story solo long',
    'foldlight': 'clever calm solo short', 'tangram': 'clever calm funny friends short', 'clockgarden': 'clever calm solo long', 'mirrorlane': 'clever story friends short',
    'pipmoon': 'fast story solo long', 'hopcomet': 'fast funny friends short', 'skyline': 'fast solo short', 'rabbit': 'fast funny calm solo short',
}
BY_GENRE = dict(pvp='fast friends', horror='scary story', open='wander story', cozy='calm', puzzle='clever', platformer='fast funny')     # for games added by their makers
SAYS = dict(calm='it is gentle', scary='it gives you the shivers', fast='it moves fast', clever='it makes you think', wander='there is a whole world to wander in', story='it has a story to tell',
            funny='it is funny', solo='it is lovely to play alone', friends='you can play it with a friend', short='you can play it in short bites', long='it lasts for many evenings')


def tags(gid):
    return set((TAGS.get(gid) or BY_GENRE.get(GAME[gid]['genre'], '')).split())


def everything():
    """all games there are now: the ones added on this computer and the galaxy's own"""
    from . import devgames
    return [r[0] for r in devgames.MINE] + [q[0] for q in GAMES]


def _d(save): return getattr(save, 'd', save)


def rank(save, wants=(), genre=None, skip=(), dice=None):
    """all games, the one that suits best first. wants: tags that are asked for; genre: a kind that is liked a little better; dice: a random.Random that shakes up games that are nearly equal"""
    d = _d(save); wants = list(wants); taste = d.get('taste') or {}; heard, wish, owned, passed = (set(d.get(k) or ()) for k in ('heard', 'wish', 'owned', 'passed')); offered = d.get('offered') or []; dice = dice or random

    def score(gid):
        m = GAME[gid]; t = tags(gid); s = 3.0 * sum(w in t for w in wants) + 0.35 * max(-3, min(6, taste.get(m['genre'], 0))) + 0.25 * m.get('rating', 0) + (1.5 if m['genre'] == genre else 0)
        s -= 9.0 * (gid in owned) + 5.0 * (gid in wish) + 4.0 * (gid in passed) + 1.0 * (gid in heard) + (6.0 if gid in offered[-8:] else 2.0 if gid in offered[-16:] else 0.0); return s + dice.random() * 0.6
    return sorted((g for g in everything() if g not in skip), key=score, reverse=True)


def match(save, wants=(), genre=None, skip=(), dice=None):
    """the game that suits best, and marks it as offered so that the next place brings another one"""
    order = rank(save, wants, genre, skip, dice) or rank(save, wants, genre); gid = order[0]; offered(save, gid); return gid


def offered(save, gid):
    d = _d(save); q = d.setdefault('offered', []); q.append(gid); del q[:-24]


def why(gid, wants=()):
    """one honest sentence on why this one: only what is true of the game"""
    t = tags(gid); hit = [SAYS[w] for w in wants if w in t][:3] or [SAYS[w] for w in ('calm', 'scary', 'fast', 'clever', 'wander', 'story', 'funny') if w in t][:2]
    if not hit:
        return ''
    s = hit[0] if len(hit) == 1 else ', '.join(hit[:-1]) + ' and ' + hit[-1]; return s[0].upper() + s[1:] + '.'


def heard(g, gid):
    h = g.save.d.setdefault('heard', [])
    if gid not in h and not gid.startswith('my-'):
        h.append(gid)


def wish(g, gid, quiet=False):
    """onto the wishlist, without opening a page. True if it was not there yet"""
    w = g.save['wish']; new = gid not in w and gid not in g.save['owned']; heard(g, gid)
    if new:
        w.append(gid); like(g, gid, 0.5)
    g.save.write()
    if not quiet:
        g.sfx('chime3', 0.45); g.ui.toast(f"{GAME[gid]['title']} is on your wishlist." if new else f"{GAME[gid]['title']} is yours already." if gid in g.save['owned'] else f"{GAME[gid]['title']} was on your wishlist already.", 2.6)
    return new


def like(g, gid, by):
    """a wish or a no teaches the galaxy a little about your taste (Game Match does the same)"""
    k = GAME[gid]['genre']; t = g.save['taste']; t[k] = max(-3, min(6, t.get(k, 0) + by))


def no(g, gid):
    heard(g, gid); like(g, gid, -0.2); g.save.write()


def offer(g, gid, who, line, after=None, another=None, end=None, more='Not for me'):
    """somebody shows you a game while you go on with what you do: 1 wishes for it, 2 passes, 3 opens its page. after(wished) goes on from there"""
    m = GAME[gid]; heard(g, gid); after = after or (lambda yes: None)

    def yes(): wish(g, gid); after(True)

    def nope(): no(g, gid); after(False)
    from .data import GENRES
    from .devgames import price
    g.chat.say(who, line, [('Add to my wishlist', yes), (more, nope), ('Open its page', lambda: (g.game_panel(gid), after(None)))] + ([end] if end else []), gid=gid, sub=f"{GENRES[m['genre']][0]}  ·  {m['studio']}  ·  {price(m['price'])}")
