"""How many of everything the old game has, asked from its own lists (for tests/count_words.py)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'game'))


def counts():
    from cozy import halls_art, townrooms  # noqa: F401
    from cozy import cities, citylife, data, discover, duels, fair, hollowfolk, hollowtown, intro, journal, kettlefolk, kettleplay, kettleton, prismfolk, prismtown, store, wildrange
    big = (kettlefolk, hollowfolk, prismfolk)
    people = sum(len(q['talkers']) for q in citylife.PEOPLE.values()) + sum(len(m.PEOPLE) for m in big) + sum(len(f['hosts']) for f in intro.FILMS.values()) + len(duels.CHAMPIONS) + len(duels.RIDERS) + len(fair.PILOTS) + len(prismfolk.MATES) + 4          # Astra, Master Trebb, Captain Plop, Auntie Wobble
    names = {(g, n) for g, c in cities.CITIES.items() for n in (c['central'], *c['places'], *c['shrine_names'])} | {(g, h[0]) for g, h in data.HALLS.items()} | {(g, p['name']) for g, m in (('cozy', kettleton), ('horror', hollowtown), ('puzzle', prismtown)) for p in m.PLACES}
    return dict(worlds=len(data.PLANETS), genres=len(data.GENRES), games=len(data.GAMES), cities=len(cities.CITIES), places=len(names), people=people, stories=sum(len(m.THREADS) for m in big), passers=sum(len(m.SCENES) for m in big), shop=len(store.ITEMS),
                achievements=len(journal.ACH), starlights=len(discover.NOTES), hunts=len(wildrange.LIST), letters=len(kettleplay.MAIL), **{'dev-links': len(data.DEV_TOOLS)}, sounds=len(list((ROOT / 'game/assets/sfx').glob('*.*'))))
