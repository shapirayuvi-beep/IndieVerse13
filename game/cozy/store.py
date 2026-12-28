"""The Star Shop catalogue: ships, paint jobs, engine trails, cabin furniture, cabin lights and keepsakes.
Item ids: 'ship:manta', 'paint:midnight', 'trail:ion', 'decor:aquarium', 'mood:aurora'; keepsakes keep their
old ids from the first Points Shop (for example 'cauldron'). Free items count as owned from the start."""
from .ships import DESIGNS, PAINTS, TRAILS
from .decor import DECOR, MOODS
from .data import SHOP_ITEMS, GAME

CATS = [
    ('ships', 'Ships', 'New ships to fly. Change ships any time in the hangar.', (0.45, 0.75, 1.0)),
    ('paints', 'Paint jobs', 'Paint any of your ships. Pick the paint in the hangar.', (1.0, 0.55, 0.75)),
    ('trails', 'Engine trails', 'The colour of the flame behind your ship.', (1.0, 0.65, 0.3)),
    ('cabin', 'Cabin furniture', 'Big pieces for your cabin on Hearth. They appear there as soon as you buy them.', (0.55, 0.9, 0.6)),
    ('moods', 'Cabin lights', 'Change the colour of the lights in your cabin.', (0.75, 0.55, 1.0)),
    ('keepsakes', 'Keepsakes', 'Small things from the games you love, for the collection case in your cabin.', (1.0, 0.82, 0.42)),
]
CAT = {c[0]: c for c in CATS}

ITEMS = []
for d in DESIGNS:
    ITEMS.append(dict(id='ship:' + d[0], cat='ships', name=d[1], price=d[2], blurb=d[3], ref=d[0]))
for p in PAINTS:
    ITEMS.append(dict(id='paint:' + p[0], cat='paints', name=p[1], price=p[2], blurb='A full paint job: hull, stripes and trim. Works on every ship.' if p[0] != 'factory' else "Each ship's own colours.", ref=p[0]))
for t in TRAILS:
    ITEMS.append(dict(id='trail:' + t[0], cat='trails', name=t[1], price=t[2], blurb='A new colour for your engine flame.', ref=t[0]))
for d in DECOR:
    ITEMS.append(dict(id='decor:' + d[0], cat='cabin', name=d[1], price=d[2], blurb=d[3], ref=d[0]))
for m in MOODS:
    ITEMS.append(dict(id='mood:' + m[0], cat='moods', name=m[1], price=m[2], blurb=m[5], ref=m[0]))
for it in SHOP_ITEMS:
    ITEMS.append(dict(id=it[0], cat='keepsakes', name=it[1], price=it[2], blurb=f"From {GAME[it[4]]['title']}. It goes in the collection case in your cabin.", ref=it[4]))
ITEM = {i['id']: i for i in ITEMS}

# what Astra shows first
PICKS = ['ship:whale', 'paint:aurora', 'decor:aquarium', 'trail:violet', 'decor:arcade', 'ship:teapot']

EQUIP_KEY = {'ships': 'ship', 'paints': 'paint', 'trails': 'trail', 'moods': 'mood'}


def owned(save, iid):
    it = ITEM.get(iid)
    return bool(it) and (it['price'] == 0 or iid in save['items'])


def equipped(save, iid):
    it = ITEM[iid]
    k = EQUIP_KEY.get(it['cat'])
    return bool(k) and save.get(k, '') == it['ref']


def preview_name(iid):
    return iid.replace(':', '_')
