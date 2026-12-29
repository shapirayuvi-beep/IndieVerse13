"""Writes all content of the old game as data for the new one:  py -3.13 godot/tools/bring_words.py

Reads game/cozy/*.py (nothing there is changed) and writes godot/data/*.json. Run it again whenever the old game changes; never correct the JSON by hand before phase G2 takes it over.
tests/count_words.py counts the result against the old code; core/data_check.gd checks that everything fits together."""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; DATA = ROOT / 'godot' / 'data'; OLD = ROOT / 'game' / 'cozy'
sys.path[:0] = [str(ROOT / 'game'), str(Path(__file__).parent)]
from cozy import halls_art, townrooms  # noqa: E402,F401  (these two first: the rooms lean on them)
from cozy import chatter, cities, citylife, data, decor, discover, duels, fair, finds, folk, hollowfolk, hollowrooms, hollowtown, intro, journal, kettlefolk, kettleplay, kettleton, prismfolk, prismrooms, prismtown, shophall, ships, store, wildrange, halls  # noqa: E402,E501
from play_table import PLAY  # noqa: E402

CITY = dict(horror='hollow-town', pvp='ironhold', open='wildlands', cozy='kettleton', puzzle='prism-city', platformer='bounce-town')
PHASE = dict(horror='G7', pvp='G8', open='G8', cozy='G6', puzzle='G7', platformer='G8')
WORLD = {p['genre']: p['id'] for p in data.PLANETS if p.get('genre')}
BIG = dict(cozy=(kettleton, kettlefolk), horror=(hollowtown, hollowfolk), puzzle=(prismtown, prismfolk))
# Seven names belonged to two people each. They were never the same person, so one of the two has a new name: (where, old name) -> new name
NEW_NAME = {('bloomfall', 'Fern'): 'Bracken', ('bloomfall', 'Tumble'): 'Thistledown', ('lumen', 'Glim'): 'Glint', ('hollowmoon', 'Moth'): 'Vesper', ('cozy', 'Moss'): 'Burdock', ('horror', 'Pip-Pip'): 'Dot', ('puzzle', 'Tock'): 'Presto'}
# which code speaks in which city, so that a new name is used there too
SPEAKS = {'townrooms': 'cozy', 'kettleplay': 'cozy', 'hollowrooms': 'horror', 'prismrooms': 'puzzle', 'ridetalk': 'puzzle'}
# the bodies of the eight who were always there: folk.ROLES has only the short name
BODIES = dict(cozy=('critter', 'maker', 'traveller'), horror=('cloak', 'ghost'), pvp=('knight', 'squire'), open=('traveller', 'maker'), puzzle=('robot',), platformer=('jelly',))
# people who speak in an activity but never had an entry
SPEAKERS = [('Astra', 'keeper of the Star Shop', 'bazaar', None, ('astra', 'astra'), 'The Star Shop'), ('Master Trebb', 'master of the catapult', 'ironpeak', 'pvp', ('squire', None), None),
            ('Captain Plop', 'captain of the Sky Cannon', 'skyhop', 'platformer', ('jelly', None), None), ('Auntie Wobble', 'keeper of the mood tubs', 'skyhop', 'platformer', ('jelly', None), None)]
GUESTS = {'Fern the fox': 'Russet the fox', 'Bramble the bear': 'Burr the bear', 'Pip the rabbit': 'Thimble the rabbit'}          # guests of the tea bar: their names were taken too


def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower().replace("'", '')).strip('-')


def renamed(genre, text):
    for (where, old), new in NEW_NAME.items():
        if where == genre:
            text = re.sub(rf'(?<![\w-]){re.escape(old)}(?![\w-])', new, text)
    for old, new in GUESTS.items():
        text = text.replace(old, new)
    return text


def write(name, note, rows, **more):
    DATA.mkdir(parents=True, exist_ok=True); s = json.dumps(dict(note=note, **more, rows=rows), indent=1, ensure_ascii=False)
    s = re.sub(r'\[\s+((?:-?[\d.]+,\s+)*-?[\d.]+)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m[1]) + ']', s)          # short lists of numbers on one line
    (DATA / f'{name}.json').write_text(s + '\n', encoding='utf8', newline='\n'); print(f'{name:14}{len(rows):5}')


def hexa(c): return '#' + ''.join('%02x' % round(max(0, min(1, v)) * 255) for v in c[:3])


# ------------------------------------------------------------------ people
def people():
    out = []

    def add(name, job, role, world, genre, body, lines, **more):
        where = world if role == 'host' else genre; new = NEW_NAME.get((where, name), name)
        row = dict(id=slug(new), name=new, job=job, role=role, world=world, city=CITY.get(genre)); row.update({k: v for k, v in more.items() if v not in (None, '')})
        if new != name:
            row['name_in_old_game'] = name
        row['body'] = dict(kind=body[0], who=body[1] or ''); row['lines'] = [renamed(genre, x) for x in lines]; out.append(row); return row

    def dressed(q):
        d = {k: q[k] for k in ('size', 'clip') if q.get(k)}; d['tools'] = (q.get('tools') or '').split() or None
        d['dye'] = [hexa(c) for c in q['dye']] if q.get('dye') else None; return d
    for w in data.PLANETS:
        f = intro.FILMS[w['id']]
        for i, h in enumerate(f['hosts']):
            add(h, f"welcomes you to {w['name']}", 'host', w['id'], None, ('alien', f['alien']), [f['lines'][i]])
    for g, L in citylife.PEOPLE.items():
        more = getattr(BIG[g][1], 'MORE', {}) if g in BIG else {}
        for (name, job), first, tip in zip(L['talkers'], chatter.CHAT[g], L['lines'], strict=True):
            short, tools, clip = folk.ROLES[name]; kind = next((k for k in BODIES[g] if any(m.endswith('_' + short) for m in folk.KINDS[k])), None); assert kind, (name, short)
            add(name, job, 'resident', WORLD[g], g, (kind, short), (first, *more.get(name, ())), recommends=tip, tools=(tools or '').split() or None, clip=clip)
    for g, (town, who) in BIG.items():
        where = {p['key']: slug(p['name']) for p in town.PLACES}
        for q in who.PEOPLE:
            add(q['name'], q['job'], 'resident', WORLD[g], g, q['fig'], q['lines'], place=where.get(q.get('in')), **dressed(q))
    for q in duels.CHAMPIONS:
        add(q[0], 'duellist', 'rival', 'ironpeak', 'pvp', q[1], [q[7]], if_you_win=q[8], if_you_lose=q[9], hearts=q[2], likes=list(q[6]))
    for q in duels.RIDERS:
        add(q[0], 'rider in the tilt', 'rival', 'ironpeak', 'pvp', q[1], [], if_you_win=q[4], if_you_lose=q[5], likes=list(q[3]))
    for g, role, rows in (('puzzle', 'passenger', prismfolk.MATES), ('platformer', 'pilot', fair.PILOTS)):
        for q in rows:
            add(q['name'], q['job'], role, WORLD[g], g, q['fig'], q['stories'], hello=q['hello'], bye=q['bye'], moods=q['moods'], opens=list(q['opens']), yes=q['yes'], no=q['no'], **dressed(q))
    for name, job, world, g, body, place in SPEAKERS:
        add(name, job, 'speaker', world, g, body, shophall.GREETINGS if name == 'Astra' else [], place=slug(place) if place else None)
    ids = [q['id'] for q in out]; twice = {i for i in ids if ids.count(i) > 1}; assert not twice, twice
    return out


# ------------------------------------------------------------------ words inside the code
SKIP = {'autotest', 'look', 'post', 'nightlight', 'heavens', 'space', 'folk', 'melt', 'models', 'squash', 'geo', 'kit', 'assets3d'}


def words():
    """every sentence that stands inside a function of the old game, by file and function. {…} is something the old code put in"""
    rows = []

    def text(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            return n.value
        if isinstance(n, ast.JoinedStr):
            return ''.join(v.value if isinstance(v, ast.Constant) else '{' + ast.unparse(v.value) + '}' for v in n.values)
        return None

    for f in sorted(OLD.glob('*.py')):
        if f.stem in SKIP or f.stem.endswith('_art'):
            continue
        found = {}; genre = SPEAKS.get(f.stem)

        def go(n, path):
            for c in ast.iter_child_nodes(n):
                if isinstance(c, ast.Expr) and isinstance(c.value, ast.Constant) or isinstance(c, (ast.Assert, ast.Raise)):
                    continue
                s = text(c)
                if s is not None:
                    if path and re.search(r"[A-Za-z][a-z',.!?:}]* +\S*[A-Za-z{]", s) and re.search(r'[A-Z]|[.!?…]', s) and not re.search(r'#version|gl_|\bvec[234]\b|\*\*/|\+Geom', s):
                        q = found.setdefault('.'.join(path[-2:]), []); s = renamed(genre, s); s in q or q.append(s)
                    continue
                go(c, path + [c.name] if isinstance(c, (ast.FunctionDef, ast.ClassDef)) else path)
        go(ast.parse(f.read_text(encoding='utf8')), [])
        rows += [dict(id=f'{f.stem}.{k}', city=CITY.get(genre), words=v) for k, v in found.items()]
    return rows


def rewards():
    """points of the old game, from its own calls: key -> (points, sentence)"""
    out = {}
    for f in OLD.glob('*.py'):
        for n in ast.walk(ast.parse(f.read_text(encoding='utf8'))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ('reward', 'prize'):
                a = n.args if n.func.attr == 'reward' else n.args[5:]
                if len(a) == 3 and not isinstance(a[0], ast.Name):
                    k = a[0].left if isinstance(a[0], ast.BinOp) else a[0]; pts = a[1].value if isinstance(a[1], ast.Constant) else None; out[ast.literal_eval(k)] = (pts, ast.unparse(a[2]).strip('f\'"'))
    from cozy import citygames
    for g, c in dict(horror=citygames.CandleNight, pvp=citygames.Archery, open=citygames.PhotoSafari, cozy=citygames.TeaRound, puzzle=citygames.MemoryChimes, platformer=citygames.JellyTag).items():
        out['play-' + g] = (c.win_pts, f"{c.title} in {cities.CITIES[g]['name']}")
    for g, c in cities.CITIES.items():
        out['ring-' + g] = (out['ring-'][0], f"{c['ring']} finished"); out['seek-' + g] = (out['seek-'][0], f"{c['seek']} found")
    ride = prismfolk.RIDE.get('talk') or prismfolk.RIDE; r = ride.get('reward'); out['tramtalk'] = (r[1], r[2]) if r else (30, 'Talked about games on the light tram')
    return {k: v for k, v in out.items() if k not in ('ring-', 'seek-', 'play-')}


def plays():
    got = rewards(); out = []; invite = {c['ring']: c['ring_sub'] for c in cities.CITIES.values()} | {c['seek']: c['seek_sub'] for c in cities.CITIES.values()}
    board = {k: citylife.ACTIVITY[g][1] for k, g in dict(fortune='horror', glyphs='puzzle').items()} | {'training-dummies': citylife.ACTIVITY['pvp'][1], 'quiet-views': citylife.ACTIVITY['open'][1], 'kettle-cats': citylife.ACTIVITY['cozy'][1], 'balloon-pop': citylife.ACTIVITY['platformer'][1]}
    for pid, name, where, place, what, rules, keys, old, chapter, phase in PLAY:
        keys = () if keys is None else (keys,) if isinstance(keys, str) else keys; r = [got.pop(k) for k in keys]
        words = invite.get(name) or board.get(pid)          # what the old sign said
        out.append(dict(id=pid, name=name, where=where, place=slug(place) if place else None, what=what, **({'sign': words} if words else {}), rules=rules, rewards=[dict(key=k, points=p, words=w) for k, (p, w) in zip(keys, r)], old_code=old, chapter=chapter, phase=phase))
    got.pop('thread-')                                         # stands with the stories
    assert not got, f'rewards of the old game without an activity: {got}'
    return out


def main():
    G = data.GENRES
    write('genres', 'The six kinds of games.', [dict(id=k, name=v[0], line=v[1]) for k, v in G.items()])
    write('games', 'Made-up sample games. Real games of developers stand beside them and later replace them.', [
        dict(id=g[0], title=g[1], studio=g[2], genre=g[3], price=g[4], rating=g[5], line=g[6], feels=[t for t in finds.TAGS[g[0]].split() if t not in ('solo', 'friends', 'short', 'long')],
             company=[t for t in finds.TAGS[g[0]].split() if t in ('solo', 'friends')], length=[t for t in finds.TAGS[g[0]].split() if t in ('short', 'long')], hidden_gem=g[0] in GEMS, source='sample') for g in data.GAMES],
        says=finds.SAYS, by_genre={k: v.split() for k, v in finds.BY_GENRE.items()})
    write('worlds', 'The nine worlds, their colours and what their hosts say when you come for the first time.', [
        dict(id=w['id'], name=w['name'], role=w['title'], kind=w['kind'], genre=w.get('genre'), city=CITY.get(w.get('genre')), line=w['blurb'], ground=list(w['ground']), sky=list(w['sky']), air=w['atmo'], fog=w['fog'],
             in_space=list(w['pos']), film=dict(hosts=[slug(NEW_NAME.get((w['id'], h), h)) for h in intro.FILMS[w['id']]['hosts']], lines=list(intro.FILMS[w['id']]['lines']), tag=intro.FILMS[w['id']]['tag'], close=intro.FILMS[w['id']]['close']))
        for w in data.PLANETS])
    rows = []; places = [dict(id=slug(data.HALLS['shop'][0]), name=data.HALLS['shop'][0], kind='shop', city=None, world='bazaar', district=None, line=data.HALLS['shop'][1], phase='G5')]; extras = []
    for g, c in cities.CITIES.items():
        town, who = BIG.get(g, (None, None)); t = citylife.TOKENS[g]; ride = getattr(town, 'RIDE', None) or getattr(who, 'RIDE', None)
        rows.append(dict(id=CITY[g], name=c['name'], world=WORLD[g], genre=g, line=c['sub'], centre=c['central'], hello=list(chatter.HELLO[g]), collect=t[0], collect_colour=hexa(t[1]),
                         districts=[dict(id=CITY[g] + '.' + d['key'], name=d['name'], line=d['line']) for d in getattr(town, 'DISTRICTS', ())], calls={k: list(v) for k, v in getattr(who, 'CALLS', {}).items()},
                         events=[dict(id=CITY[g] + '.' + e['key'], words=e['words'], seconds=e['long']) for e in getattr(who, 'EVENTS', ())],
                         ride=dict(stops=[s[0] for s in ride['stops']], **{k: ride[k] for k in ('on', 'off', 'hello', 'bye')}) if ride else None, phase=PHASE[g]))
        h = data.HALLS[g]; base = dict(city=CITY[g], world=WORLD[g], phase=PHASE[g])
        places.append(dict(id=slug(h[0]), name=h[0], kind='hall', district=None, line=h[1], **base))
        for p in getattr(town, 'PLACES', ()):
            i = slug(p['name']); same = next((q for q in places if q['id'] == i), None)
            if same:                                           # the hall and the house in the big city are one and the same
                same.update(kind=p['kind'], district=CITY[g] + '.' + p['district']); continue
            places.append(dict(id=i, name=p['name'], kind=p['kind'], district=CITY[g] + '.' + p['district'], **base))
        for kind, names in (('sight', (c['central'], *c['places'])), ('hidden game', c['shrine_names'])):
            for n in names:
                same = next((q for q in places if q['city'] == CITY[g] and q['name'] == n), None)
                if same:
                    same['also'] = kind; continue
                i = slug(n); i = i if all(q['id'] != i for q in places) else CITY[g] + '-' + i; places.append(dict(id=i, name=n, kind=kind, district=None, **base))
        extras += [dict(id=f'{CITY[g]}.{i}', city=CITY[g], body=dict(kind=s[3][0], who=s[3][1] or ''), tools=(s[4] or '').split(), clip=s[5]) for i, s in enumerate(getattr(who, 'SCENES', ()))]
    write('cities', 'The six cities. Ironhold, the Wildlands and Bounce Town have no districts yet: phase G8.', rows)
    write('places', 'Every place with a name. kind "sight" is out of doors, "hidden game" is where a hidden game stands.', places)
    write('people', 'Everybody with a name and everything they say. {game} is the title of a game.', people())
    write('passers', 'People without a name who do something in the streets.', extras)
    byc = {(q['city'], q.get('name_in_old_game', q['name'])): q['id'] for q in people() if q['city']}
    write('stories', 'Small stories told by several people, one step after another.', [
        dict(id=slug(t['name']), city=CITY[g], name=t['name'], steps=[dict(who=byc[CITY[g], a], words=renamed(g, b)) for a, b in t['steps']], points=rewards()['thread-'][0]) for g in ('cozy', 'horror', 'puzzle') for t in BIG[g][1].THREADS])
    write('activities', 'Everything there is to do. Rules are the numbers of the old game.', plays())
    colour = {**{'paint:' + p[0]: p[3] for p in ships.PAINTS}, **{'trail:' + t[0]: t[3] for t in ships.TRAILS}}

    def item(i):
        r = dict(id=i['id'], shelf=i['cat'], name=i['name'], price=i['price'], line=i['blurb'].replace('St..', 'St.')); c = colour.get(i['id'])
        if i['ref'] in finds.GAME:
            r['game'] = i['ref']
        if c:
            r['colours'] = [hexa(v) for v in (c.values() if isinstance(c, dict) else c) if isinstance(v, (tuple, list)) and len(v) >= 3]
        return r
    write('shop', 'The Star Shop. Prices are points, never money. What costs nothing belongs to everybody.', [item(i) for i in store.ITEMS], shelves=[dict(id=c[0], name=c[1], line=c[2]) for c in store.CATS],
          tiers=[dict(name=a, points=b) for a, b in data.TIERS], stalls=[dict(id=a, name=b, line=c) for a, b, c in data.SHOP_STALLS], stall_of={i[0]: i[3] for i in data.SHOP_ITEMS})
    need = lambda a: a[3]({})[1]  # noqa: E731
    write('achievements', 'What the Journal remembers.', [dict(id=a[0], name=a[1], what=a[2], need=need(a), points=a[4]) for a in journal.ACH])
    write('quests', 'The first tasks at the campfire.', [dict(id=a, what=b, points=c, need=d) for a, b, c, d in QUESTS])
    write('starlights', 'Notes of the twelve lanterns in open space.', [dict(id=f'starlight-{i}', words=n, points=120) for i, n in enumerate(discover.NOTES, 1)])
    write('hunts', "Ranger Pike's list. With the setting 'gentle wilds' it is a list of photographs.", [dict(id=k, count=n, words=w, likes=list(t), points=p) for k, n, w, t, p in wildrange.LIST])
    write('letters', 'One letter for every sample game.', [dict(id='letter-' + k, game=k, sender=renamed('cozy', a), words=renamed('cozy', b)) for k, (a, b) in kettleplay.MAIL.items()])
    small = [dict(id='book-pages', words=list(townrooms.PAGES)), dict(id='clock-hints', hours=[h[0] for h in hollowrooms.HINTS], words=[h[1] for h in hollowrooms.HINTS]),
             dict(id='tea-guests', words=[renamed('cozy', q) for q in halls.PerfectCup.GUESTS]), dict(id='teas', teas=[dict(name=a, needs=list(b)) for a, b in halls.PerfectCup.RECIPES], words=[q.replace('{t}', '(tea)') for q in halls.PerfectCup.SAYS]),
             dict(id='post-addresses', walls=[[list(a) for a in w] for w in townrooms.ADDRESSES])]
    small += [dict(id='back-doors', words=[w[-1] for r in townrooms.WAYS.values() for w in r.values()])]          # townrooms holds the back doors of all three cities
    small += [dict(id=k.lower().replace('.', '-'), words=sentences(*k.split('.'))) for k in ('bazaar.FRONTS', 'hollowfolk.WORDS', 'prismfolk.WORDS', 'ridetalk.MOODS', 'ridetalk.COMPANY', 'minimap.PLACE', 'stages.THEMES')]
    write('little-texts', 'Small lists used by one activity each.', small)
    write('baking', 'Bake your own game: what Poppy asks. "tag" is the feeling, company or length that is added.', [dict(id=f'question-{i}', ask=q[0], choices=[dict(name=a, tag=t, means=m) for a, t, m in q[1]]) for i, q in enumerate(kettleplay.STEPS, 1)])
    write('dev-links', 'Links for developers, at the campfire of Lumen.', [dict(id=slug(a), name=a, line=b, link=u) for a, b, u in data.DEV_TOOLS])
    write('words', 'Every sentence that stood inside the code of the old game, by file and function. {…} was filled in by the code. The activities take theirs from here.', words())
    music = sorted((ROOT / 'game/assets/music').glob('*/*.ogg')); sfx = sorted((ROOT / 'game/assets/sfx').glob('*.*'))
    if music:
        write('songs', 'The songs of the old game. The files are NOT here: their rights are not confirmed in writing yet.', [dict(id=slug(f.stem[3:]), name=f.stem[3:], for_=f.parent.name, rights='open') for f in music])
    write('sounds', 'Sounds of the old game, all made by our own scripts. "here" is true when the new game has it already.', [dict(id=f.stem, file=f.name, here=(ROOT / 'godot/audio' / f.name).exists()) for f in sfx])


def sentences(file, name):
    """what a list of the old code says, without its numbers"""
    v = next(n.value for n in ast.walk(ast.parse((OLD / f'{file}.py').read_text(encoding='utf8'))) if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == name)
    return [c.value for c in ast.walk(v) if isinstance(c, ast.Constant) and isinstance(c.value, str) and ' ' in c.value]


def constants(file, *names):
    t = ast.parse((OLD / file).read_text(encoding='utf8')); got = {n.targets[0].id: ast.literal_eval(n.value) for n in t.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in names}
    return [got[n] for n in names]


QUESTS, GEMS = constants('game.py', 'QUESTS', 'HIDDEN_GEMS')
if __name__ == '__main__':
    main()
