"""Writes docs/what-came-along.md: one row for everything of the old game, with its new home and its state:  py -3.13 godot/tools/came_along.py"""
import json
from pathlib import Path

G = Path(__file__).resolve().parent.parent; J = lambda n: json.loads((G / f'data/{n}.json').read_text(encoding='utf8'))['rows']  # noqa: E731
PHASE = {'kettleton': 'G6', 'hollow-town': 'G7', 'prism-city': 'G7', 'ironhold': 'G8', 'bounce-town': 'G8', 'wildlands': 'G8', None: 'G5'}; CITY = {c['id']: c['name'] for c in J('cities')}; PLACE = {p['id']: p['name'] for p in J('places')}; WORLD = {w['id']: w['name'] for w in J('worlds')}
o = []; n = 0


def table(title, note, head, rows):
    global n
    n += len(rows); o.extend([f'## {title} ({len(rows)})', '', *([note, ''] if note else []), '| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head), *('| ' + ' | '.join(str(c).replace('|', '/') for c in r) + ' |' for r in rows), ''])


where = lambda a: CITY.get(a) or WORLD.get(a) or {'space': 'between the worlds', 'every-city': 'every city'}[a]  # noqa: E731
table('Worlds', '', ('World', 'New home', 'State'), [(w['name'], 'a map of its own with a round horizon (5.3)', 'words and colours are here; map: ' + ('G2' if w['id'] == 'hearth' else PHASE.get(w['city'], 'G5'))) for w in J('worlds')])
table('Cities', 'With their districts, calls, happenings and rides.', ('City', 'What comes with it', 'State'), [(c['name'], f"{len(c['districts'])} districts, {len(c['events'])} happenings, {sum(len(v) for v in c['calls'].values())} calls, {'a ride with ' + str(len(c['ride']['stops'])) + ' stops' if c['ride'] else 'no ride'}, things to collect: {c['collect']}", 'words are here; built in ' + c['phase'] + ('' if c['districts'] else ', which must first invent its districts (5.5)')) for c in J('cities')])
table('Districts', '', ('District', 'City', 'State'), [(d['name'], c['name'], 'words are here; built in ' + c['phase']) for c in J('cities') for d in c['districts']])
table('Things that happen now and then', '', ('What', 'City', 'State'), [(e['words'], c['name'], 'words are here; built in ' + c['phase']) for c in J('cities') for e in c['events']])
table('Places', '', ('Place', 'Kind', 'New home', 'State'), [(p['name'], p['kind'], CITY.get(p['city'], 'Bazaar'), 'name is here; built in ' + p['phase']) for p in J('places')])
table('Everything there is to do', 'The rules in numbers and the points stand in `data/activities.json`, the sentences in `data/words.json`. How fast a needle or a foe moves is still in the old code named here, and is ported by the phase that builds it.', ('Activity', 'New home', 'Old code', 'State'),
      [(a['name'], where(a['where']) + (', ' + PLACE[a['place']] if a['place'] else '') + f" ({a['chapter']})", a['old_code'], 'rules and points are here; built in ' + a['phase']) for a in J('activities')])
HOME = dict(host='welcome film of their world', rival='sport of Ironhold', passenger='the light tram', pilot='the balloon', speaker='their activity')
table('People', 'All their lines are here. Where two people had one name, one of them has a new name.', ('Person', 'Who', 'New home', 'Lines', 'State'),
      [(q['name'] + (f" (was {q['name_in_old_game']})" if 'name_in_old_game' in q else ''), q['job'], (CITY.get(q['city']) or WORLD[q['world']]) + ', ' + (HOME.get(q['role']) or PLACE.get(q.get('place'), 'in the street')), len(q['lines']), 'words are here; lives there from ' + ('G2' if q['world'] == 'hearth' else 'G5' if q['role'] == 'host' else PHASE[q['city']])) for q in J('people')])
table('Stories told by several people', '', ('Story', 'City', 'Steps', 'State'), [(s['name'], CITY[s['city']], len(s['steps']), 'words are here; told from ' + PHASE[s['city']]) for s in J('stories')])
table('The Star Shop', '', ('Thing', 'Points', 'New home', 'State'), [(i['name'], i['price'], {'ships': 'the pad of Hearth', 'paints': 'the hangar', 'trails': 'the hangar', 'cabin': 'furniture that does something (9.3)', 'lights': 'the mood of a room'}.get(i['shelf'], 'furniture, the collection case'), 'name and price are here; shop: G5, furniture: G3') for i in J('shop')])
table('The Journal', '', ('Achievement', 'What', 'State'), [(a['name'], a['what'], 'here; counted from G4') for a in J('achievements')])
table('First tasks', '', ('Task', 'New home', 'State'), [(a['what'], 'the campfire on Hearth', 'here; the first evening (G2) decides which stay') for a in J('quests')])
table('Starlights', '', ('Note', 'New home', 'State'), [(a['words'], 'free flight (5.4)', 'here; G5') for a in J('starlights')])
table("Ranger Pike's list", '', ('Entry', 'New home', 'State'), [(f"{a['count']} x {a['id']}", 'the Wildlands, or as photographs with gentle wilds', 'here; G8') for a in J('hunts')])
table('Sample games', 'Each with its feelings and its letter.', ('Game', 'Kind', 'State'), [(g['title'], g['genre'], 'here, and can be recommended (`discovery/finder.gd`)') for g in J('games')])
table('Letters about games', '', ('About', 'From', 'State'), [(l['game'], l['sender'], 'here; the first one in G2, the post office in G6') for l in J('letters')])
table('Links for developers', '', ('Link', 'New home', 'State'), [(l['name'], 'the campfire of Lumen (15.8)', 'here; G5') for l in J('dev-links')])
if (G / 'data/songs.json').exists():
    table('Songs', 'The files are **not** in the new game and not in git: their rights are not confirmed in writing.', ('Song', 'Played in', 'State'), [(s['name'], s['for_'], 'waits for the rights') for s in J('songs')])
table('Sounds', '', ('Sound', 'State'), [(s['file'], 'in the new game' if s['here'] else 'comes with the place that needs it, from `game/assets/sfx`') for s in J('sounds')])
w = J('words'); top = ['# What came along from the old game', '', f'{n} rows, written by `tools/came_along.py` from the data. **Nothing was left out on purpose**, and `tests/count_words.py` finds nothing missing. "Here" means: its words and numbers are data of the new game. It can be seen and played only from the phase that is named.', '',
                      f"Besides these rows: {sum(len(q['words']) for q in w)} sentences that stood inside the old code (`data/words.json`), {len(J('passers'))} passers-by without a name (`data/passers.json`), and the models (`docs/models.md`).", '']
(G / 'docs/what-came-along.md').write_text('\n'.join(top + o), encoding='utf8', newline='\n'); print(n, 'rows')
