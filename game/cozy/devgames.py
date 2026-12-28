"""Games that developers add on this computer: kept in ~/.cozyrings/games, one folder a game (game.json, pictures, trailer), never in the save.

Everything is checked when it is saved and again when it is read, so a folder that came from somebody else cannot do harm: known fields only,
plain file names, real JPEG pictures, a trailer of a known kind, an https link. See docs/architecture/adr-0003-developer-games.md."""
import json
import math
import os
import re
import secrets
import shutil
import struct
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

from .data import GAME, GENRES

LIMITS = dict(title=(2, 32), studio=(2, 28), blurb=(20, 180))
MAX_GAMES, MAX_SHOTS = 60, 5
MAX_PICTURE, MAX_TRAILER = 4 << 20, 150 << 20
MAX_SIDE = 2048                                           # pixels of a picture's long side
ID = re.compile(r'^my-[a-z0-9]+(?:-[a-z0-9]+)*$')
FILE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*\.(?:jpg|mp4|webm)$')
# the letters the game's font can draw: Latin, Greek, Cyrillic and common signs. No Hebrew or Arabic yet
LETTERS = ((0x20, 0x7e), (0xa0, 0x148), (0x14a, 0x17f), (0x38e, 0x3a1), (0x3a3, 0x3ce), (0x400, 0x45f), (0x2013, 0x2015), (0x2018, 0x201e), (0x2026, 0x2026))

MINE = []                                                 # rows as in data.GAMES; the rating is 0.0: nobody has rated them


def folder():
    return Path.home() / '.cozyrings' / 'games'


def drawable(text):
    """can the game's font draw every letter?"""
    return all(any(a <= ord(ch) <= b for a, b in LETTERS) for ch in text)


def check_link(url):
    """an https address of a real looking site, or None"""
    if not isinstance(url, str) or not 10 <= len(url) <= 300 or not url.isascii() or re.search(r'[\s\x00-\x1f\x7f"\'<>\\^`{|}]', url):
        return None
    try:
        u = urlsplit(url); host, port = u.hostname or '', u.port
    except ValueError:
        return None
    if u.scheme != 'https' or u.username is not None or u.password is not None or port not in (None, 443):
        return None
    return url if re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{0,61}[a-z0-9]', host) else None


def host_of(url):
    return urlsplit(url).hostname or ''


def check(raw):
    """the form's words: (clean values, {field: what is wrong})"""
    out, bad = {}, {}
    raw = raw if isinstance(raw, dict) else {}
    for k, (lo, hi) in LIMITS.items():
        v = raw.get(k); v = ' '.join(unicodedata.normalize('NFC', v).split()) if isinstance(v, str) else ''
        if not lo <= len(v) <= hi:
            bad[k] = f'Between {lo} and {hi} letters, please.'
        elif not drawable(v):
            bad[k] = 'The game cannot draw some of these letters yet (Hebrew, Arabic and emoji are missing). Please write it in English.'
        out[k] = v
    out['genre'] = raw.get('genre')
    if not isinstance(out['genre'], str) or out['genre'] not in GENRES:
        bad['genre'] = 'Choose the kind of game.'
    p = raw.get('price', 0)
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not math.isfinite(p) or not 0 <= p <= 999:
        bad['price'] = 'A price between 0 and 999 dollars. 0 is free.'
    else:
        out['price'] = round(float(p), 2)
    out['link'] = check_link(raw.get('link').strip() if isinstance(raw.get('link'), str) else None)
    if out['link'] is None:
        bad['link'] = 'A full address that starts with https://'
    return out, bad


def jpeg_size(b):
    """(width, height) of a JPEG picture, or None if it is not one"""
    if b[:3] != b'\xff\xd8\xff' or b[-2:] != b'\xff\xd9':
        return None
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xff:
            return None
        m = b[i + 1]
        if m == 0xff:
            i += 1; continue
        n = struct.unpack('>H', b[i + 2:i + 4])[0]
        if m in (0xc0, 0xc1, 0xc2):
            h, w = struct.unpack('>HH', b[i + 5:i + 9]); return (w, h) if w and h else None
        if m == 0xda or n < 2:
            return None
        i += 2 + n
    return None


def good_picture(b):
    s = jpeg_size(b) if len(b) <= MAX_PICTURE else None
    return s is not None and 64 <= min(s) and max(s) <= MAX_SIDE


def trailer_kind(head):
    """'mp4', 'webm' or None, by how the file begins"""
    return 'mp4' if head[4:8] == b'ftyp' else 'webm' if head[:4] == b'\x1a\x45\xdf\xa3' else None


def _row(m):
    return (m['id'], m['title'], m['studio'], m['genre'], m['price'], 0.0, m['blurb'])


def read(path):
    """one game's folder: its values with whole paths for the files, or None if anything about it is wrong"""
    try:
        path = Path(path); f = path / 'game.json'
        if not ID.match(path.name) or path.is_symlink() or f.stat().st_size > 20000:
            return None
        raw = json.loads(f.read_text(encoding='utf8')); out, bad = check(raw)
        if bad:
            return None
        names = [raw['cover'], *raw['shots']] + ([raw['trailer']] if raw.get('trailer') else [])
        if not 1 <= len(raw['shots']) <= MAX_SHOTS or not all(isinstance(n, str) and FILE.match(n) for n in names) or any((path / n).is_symlink() for n in names):
            return None
        for n in [raw['cover'], *raw['shots']]:
            if not n.endswith('.jpg') or (path / n).stat().st_size > MAX_PICTURE or not good_picture((path / n).read_bytes()):
                return None
        t = raw.get('trailer') or None
        if t:
            with open(path / t, 'rb') as h:
                if trailer_kind(h.read(16)) != t.rsplit('.', 1)[1] or (path / t).stat().st_size > MAX_TRAILER:
                    return None
        added = raw.get('added', 0)
        out.update(id=path.name, mine=True, rating=0.0, cover=path / raw['cover'], shots=[path / n for n in raw['shots']], trailer=path / t if t else None,
                   added=float(added) if isinstance(added, (int, float)) and math.isfinite(added) else 0.0)
        return out
    except (OSError, ValueError, KeyError, TypeError, struct.error, RecursionError):
        return None


def load():
    """read all added games again; the newest first. They are found in data.GAME like any other game"""
    d = folder(); got = []
    try:
        names = sorted(p for p in d.iterdir() if p.is_dir() and ID.match(p.name))[:MAX_GAMES] if d.is_dir() else []
    except OSError:
        names = []
    for p in names:
        m = read(p)
        if m is None:
            print('added game skipped, its folder is not in order:', p.name)
        else:
            got.append(m)
    got.sort(key=lambda m: (-m['added'], m['id']))
    for k in [k for k, v in GAME.items() if v.get('mine')]:
        del GAME[k]
    GAME.update((m['id'], m) for m in got); MINE[:] = [_row(m) for m in got]
    return got


def of_genre(genre):
    return [r for r in MINE if r[3] == genre]


def _fresh_id(title):
    s = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode().lower(); s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:24].strip('-') or 'game'
    return f'my-{s}-{secrets.token_hex(3)}'


def store(values, cover, shots, trailer=None, gid=None):
    """write a game: values from check(), pictures as bytes, trailer as the path of a checked file (it is moved) or of the one it has.
    The folder is made whole beside its place and then swapped in, so a crash never leaves half a game. Gives the id."""
    root = folder(); root.mkdir(parents=True, exist_ok=True)
    if gid is not None and (not ID.match(gid) or not (root / gid).is_dir()):
        raise ValueError('no such game')
    if gid is None and sum(1 for p in root.iterdir() if p.is_dir() and ID.match(p.name)) >= MAX_GAMES:
        raise ValueError(f'There are {MAX_GAMES} added games already. Remove one first.')
    if not good_picture(cover) or not 1 <= len(shots) <= MAX_SHOTS or not all(good_picture(s) for s in shots):
        raise ValueError('A cover and one to five pictures, please.')
    old = read(root / gid) if gid else None; new = gid or _fresh_id(values['title']); tmp = root / f'.new-{secrets.token_hex(6)}'; tmp.mkdir()
    try:
        tag = secrets.token_hex(3)                            # new names after every change, so an old picture is never shown from memory
        meta = dict(v=1, **{k: values[k] for k in ('title', 'studio', 'genre', 'price', 'blurb', 'link')}, added=old['added'] if old else time.time(), cover=f'cover-{tag}.jpg', shots=[], trailer=None)
        (tmp / meta['cover']).write_bytes(cover)
        for i, s in enumerate(shots):
            n = f'shot-{i + 1}-{tag}.jpg'; (tmp / n).write_bytes(s); meta['shots'].append(n)
        if trailer is not None:
            with open(trailer, 'rb') as h:
                kind = trailer_kind(h.read(16))
            if kind is None or os.path.getsize(trailer) > MAX_TRAILER:
                raise ValueError('The trailer must be an MP4 or WebM file.')
            meta['trailer'] = f'trailer-{tag}.{kind}'
            (shutil.copyfile if old and Path(trailer).parent == root / gid else shutil.move)(str(trailer), str(tmp / meta['trailer']))
        (tmp / 'game.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf8')
        if gid:
            away = root / f'.old-{secrets.token_hex(6)}'; _patiently(lambda: os.rename(root / gid, away))
            try:
                _patiently(lambda: os.rename(tmp, root / new))
            except OSError:
                os.rename(away, root / gid); raise
            shutil.rmtree(away, ignore_errors=True)
        else:
            os.rename(tmp, root / new)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True); raise
    return new


def _patiently(fn):
    """Windows keeps a folder while a file in it is open (a trailer that is playing): wait for the game to let go"""
    for i in range(25):
        try:
            return fn()
        except PermissionError:
            if i == 24:
                raise
            time.sleep(0.1)


def remove(gid):
    """take one added game away, files and all; True if it was there"""
    p = folder() / gid if ID.match(gid) else None
    if p is None or not p.is_dir() or p.is_symlink():
        return False
    away = folder() / f'.old-{secrets.token_hex(6)}'; _patiently(lambda: os.rename(p, away)); shutil.rmtree(away, ignore_errors=True)
    return True


def sweep():
    """leftovers of a crash: only the half-made folders this file makes itself"""
    d = folder()
    if d.is_dir():
        for p in d.iterdir():
            if p.is_dir() and not p.is_symlink() and re.fullmatch(r'\.(?:new|old|up)-[0-9a-f]{12}', p.name):
                shutil.rmtree(p, ignore_errors=True)


def price(p):
    return 'Free' if p == 0 else f'${p:.2f}'


def stars(rating, long=False):
    """the words for a rating; an added game has none"""
    return 'New' if not rating else f'{rating:.1f} stars' if long else f'{rating} stars'
