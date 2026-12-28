"""The Journal: everything you have found and done in one place, and achievements that give points.

Achievements are worked out from the save (planets visited, films watched, Starlights, hidden games, people you
talked to, city collectibles, genre games won, games owned, Star Shop items...), checked every couple of seconds.
A new one plays a chime, shows a line and adds its points once. Open the Journal from Esc > Journal or with L."""
from .data import PLANETS, GAMES


def _n(v):
    return len(v) if v else 0


def _tokens(sv):
    return sum(len(v) for v in (sv.get('tokens') or {}).values())


def _talks(sv):
    return sum((sv.get('talks') or {}).values())


def _won(sv, prefix):
    return sum(1 for k in (sv.get('mg_won') or []) if k.startswith(prefix))


# id, title, description, (save -> (have, need)), points
ACH = [
    ('first_steps', 'First steps', 'Visit three planets', lambda s: (_n(s.get('visited')), 3), 100),
    ('explorer', 'Explorer', 'Visit all nine planets', lambda s: (_n(s.get('visited')), len(PLANETS)), 400),
    ('films', 'Film night', 'Watch five planet welcome films', lambda s: (_n(s.get('intros_seen')), 5), 150),
    ('edge', 'Edge of everything', 'Fly to the edge of the solar system', lambda s: (1 if s.get('edge_seen') else 0, 1), 150),
    ('starlight', 'A light in the dark', 'Find your first Starlight in open space', lambda s: (_n(s.get('starlights')), 1), 100),
    ('starlights', 'Lamplighter of space', 'Find all twelve Starlights', lambda s: (_n(s.get('starlights')), 12), 600),
    ('halls', 'Hall hopper', 'Walk into all six genre halls', lambda s: (len([h for h in (s.get('visited_halls') or []) if h != 'shop']), 6), 250),
    ('gems', 'Gem hunter', 'Find six hidden games in the cities', lambda s: (_n(s.get('found_games')), 6), 200),
    ('gems_all', 'Treasure keeper', 'Find all hidden games in the cities', lambda s: (_n(s.get('found_games')), 24), 600),
    ('listener', 'Good listener', 'Hear about ten games from people', lambda s: (_n(s.get('heard')), 10), 150),
    ('friends', 'Friend of the town', 'Talk with people twenty times', lambda s: (_talks(s), 20), 200),
    ('tokens', 'Pocketful', 'Collect twenty things in the cities', lambda s: (_tokens(s), 20), 200),
    ('genre', 'Local champion', 'Win three of the six city games', lambda s: (_won(s, 'play-'), 3), 250),
    ('genre_all', 'Champion of the rings', 'Win all six city games', lambda s: (_won(s, 'play-'), 6), 500),
    ('library', 'Collector', 'Own three games', lambda s: (_n(s.get('owned')), 3), 150),
    ('wishes', 'Wishful', 'Put five games on your wishlist', lambda s: (_n(s.get('wish')), 5), 100),
    ('shopper', 'Shopper', 'Buy three things in the Star Shop', lambda s: (_n(s.get('items')), 3), 150),
]


def unlocked(sv):
    return list(sv.get('achievements') or [])


def check(g, quiet=False):
    """unlock what is newly done; returns the list of new ones"""
    sv = g.save.d
    have = set(unlocked(sv))
    new = []
    for aid, title, desc, fn, pts in ACH:
        if aid in have:
            continue
        try:
            a, b = fn(sv)
        except Exception:
            continue
        if a >= b:
            new.append((aid, title, pts))
    if new:
        sv['achievements'] = sorted(have | {a for a, _, _ in new})
        g.save.write()
        if not quiet:
            for aid, title, pts in new:
                g.save['points'] += pts
            g.save.write(); g._refresh_hud()
            g.sfx('win', 0.45)
            aid, title, pts = new[0]
            more = f'  (and {len(new) - 1} more)' if len(new) > 1 else ''
            g.ui.toast(f'Achievement: {title}  ·  +{sum(p for _, _, p in new)} points{more}', 5)
    return new


def rows(g):
    """the Journal page: your numbers first, then every achievement with its progress"""
    sv = g.save.d
    got = set(unlocked(sv))
    out = []
    for aid, title, desc, fn, pts in sorted(ACH, key=lambda a: (a[0] in got, ACH.index(a))):
        try:
            a, b = fn(sv)
        except Exception:
            a, b = 0, 1
        done = aid in got
        small = f'{desc}  ·  {min(a, b)} of {b}  ·  {pts} points'
        out.append((('Done:  ' if done else '') + title, small, 'Done' if done else f'{min(a, b)} / {b}', None, False))
    return out


def summary(g):
    sv = g.save.d
    sl = g.starlights.count() if hasattr(g, 'starlights') else (0, 12)
    got = len(unlocked(sv))
    return (f"{got} of {len(ACH)} achievements  ·  planets {_n(sv.get('visited'))}/{len(PLANETS)}  ·  Starlights {sl[0]}/{sl[1]}  ·  "
            f"hidden games {_n(sv.get('found_games'))}/24  ·  heard of {_n(sv.get('heard'))}/{len(GAMES)} games")
