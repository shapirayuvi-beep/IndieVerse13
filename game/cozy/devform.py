"""The form where a developer adds a game: a page in the browser, served by the game itself and only to this computer (127.0.0.1).

Nothing goes to the internet. The address holds a secret that changes every time, and requests that did not come from the page itself are refused,
so another site open in the same browser cannot add or remove games."""
import json
import os
import queue
import secrets
import shutil
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import devgames
from .data import GENRES

MAX_JSON = 64 << 10
TYPES = {'.jpg': 'image/jpeg', '.mp4': 'video/mp4', '.webm': 'video/webm'}


def probe_trailer(path):
    """can the game play this file? (None if yes, else what is wrong)"""
    from panda3d.core import Filename, MovieVideo
    f = Filename.fromOsSpecific(str(path)); f.setBinary(); v = MovieVideo.get(f); c = v.open() if v is not None else None
    if c is None or c.sizeX() < 16 or c.sizeY() < 16:
        return 'The game cannot play this video. An MP4 file (H.264) works best.'
    if max(c.sizeX(), c.sizeY()) > 1920 or min(c.sizeX(), c.sizeY()) > 1080:
        return f'This video is {c.sizeX()} by {c.sizeY()}. At most 1920 by 1080, please.'
    if c.length() > 185:
        return 'At most three minutes, please.'
    return None


class Form:
    """the small server behind the form. Its threads never touch the game: what happened waits in self.news for the game to read"""
    def __init__(self, page, probe=probe_trailer):
        self.news = queue.Queue(); self.probe = probe; self.page = Path(page); self.key = secrets.token_urlsafe(24); self.files, self.lock = {}, threading.Lock()
        devgames.sweep(); devgames.folder().mkdir(parents=True, exist_ok=True); self.up = devgames.folder() / f'.up-{secrets.token_hex(6)}'; self.up.mkdir()
        form = self

        class Handler(_Handler):
            owner = form
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler); self.server.daemon_threads = True
        self.origin = f'http://127.0.0.1:{self.server.server_address[1]}'; self.url = f'{self.origin}/{self.key}/'
        threading.Thread(target=self.server.serve_forever, name='game-form', daemon=True).start()

    def close(self):
        self.server.shutdown(); self.server.server_close(); shutil.rmtree(self.up, ignore_errors=True)

    def games(self):
        """what the page lists"""
        out = []
        for p in devgames.folder().iterdir():
            m = devgames.read(p) if p.is_dir() and devgames.ID.match(p.name) else None
            if m:
                out.append({**{k: m[k] for k in ('id', 'title', 'studio', 'genre', 'price', 'blurb', 'link', 'added')}, 'cover': m['cover'].name, 'shots': [s.name for s in m['shots']], 'trailer': m['trailer'].name if m['trailer'] else None})
        return sorted(out, key=lambda m: -m['added'])

    def take(self, kind, name, path):
        with self.lock:
            if len(self.files) >= 40:                          # somebody tries many trailers: the oldest go
                k = next(iter(self.files)); old = self.files.pop(k)[1]; old.unlink(missing_ok=True)
            self.files[name] = (kind, path)

    def _file(self, ref, kind, old):
        """a file the page names: one it has just sent, or one the game already has"""
        if isinstance(ref, str):
            with self.lock:
                got = self.files.get(ref)
            if got and got[0] == kind:
                return got[1]
            for p in ([old['cover'], *old['shots']] if kind == 'picture' else [old['trailer']]) if old else ():
                if p is not None and p.name == ref:
                    return p
        raise ValueError('A file is missing. Please choose it again.')

    def save(self, d):
        """(id, None) or (None, {field: what is wrong})"""
        d = d if isinstance(d, dict) else {}; values, bad = devgames.check(d); gid = d.get('id') or None; old = None
        if gid is not None:
            old = devgames.read(devgames.folder() / gid) if isinstance(gid, str) and devgames.ID.match(gid) else None
            if old is None:
                return None, {'all': 'This game is not here any more.'}
        if d.get('mine') is not True:
            bad['mine'] = 'Only add a game that is yours, or that you may show.'
        shots = d.get('shots') if isinstance(d.get('shots'), list) else []
        if not d.get('cover'):
            bad['cover'] = 'A cover picture, please.'
        if not 1 <= len(shots) <= devgames.MAX_SHOTS:
            bad['shots'] = f'One to {devgames.MAX_SHOTS} pictures from the game, please.'
        if bad:
            return None, bad
        try:
            pics = [self._file(r, 'picture', old).read_bytes() for r in [d['cover'], *shots]]; trailer = self._file(d['trailer'], 'trailer', old) if d.get('trailer') else None
            if old is not None:
                self.news.put(('letgo', gid))
            gid = devgames.store(values, pics[0], pics[1:], trailer, gid)
        except ValueError as e:
            return None, {'all': str(e)}
        except OSError as e:
            print('added game not saved:', e); return None, {'all': 'The files could not be saved. Is the disk full?'}
        self.news.put(('changed' if old else 'added', gid)); return gid, None


class _Handler(BaseHTTPRequestHandler):
    owner = None; protocol_version = 'HTTP/1.1'; server_version = 'IndieVerse'; sys_version = ''; timeout = 60

    def log_message(self, *a):
        pass

    def _send(self, code, body=b'', kind='application/json', **more):
        if not isinstance(body, (bytes, bytearray)):
            body = json.dumps(body).encode()
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body)))
        for k, v in {'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'same-origin', 'X-Frame-Options': 'DENY', 'Cross-Origin-Resource-Policy': 'same-origin',
                     'Content-Security-Policy': "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' blob:; media-src 'self' blob:; connect-src 'self'; form-action 'none'; base-uri 'none'", **more}.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def _path(self):
        """the parts after the secret, or None for anybody who does not know it"""
        f = self.owner; parts = self.path.split('?')[0].split('/')
        if self.headers.get('Host') != f.origin[7:] or len(parts) < 3 or not secrets.compare_digest(parts[1].encode(), f.key.encode()):
            return None
        return parts[2:]

    def _refuse(self, code, why):
        self.close_connection = True; self._send(code, {'errors': {'all': why}}, Connection='close')

    def do_GET(self):
        f = self.owner; p = self._path()
        if p is None:
            return self._refuse(404, 'Not here.')
        if p == ['']:
            return self._send(200, f.page.read_bytes(), 'text/html; charset=utf-8')
        if p == ['games']:
            return self._send(200, dict(games=f.games(), genres={k: v[0] for k, v in GENRES.items()}, limits=devgames.LIMITS, shots=devgames.MAX_SHOTS, trailer=devgames.MAX_TRAILER))
        if len(p) == 3 and p[0] == 'file':
            m = devgames.read(devgames.folder() / p[1]) if devgames.ID.match(p[1]) else None
            for q in [m['cover'], *m['shots']] if m else ():
                if q.name == p[2]:
                    return self._send(200, q.read_bytes(), TYPES[q.suffix])
        self._refuse(404, 'Not here.')

    def do_POST(self):
        f = self.owner; p = self._path()
        if p is None or self.headers.get('Origin') != f.origin:
            return self._refuse(403, 'Not allowed.')
        try:
            n = int(self.headers.get('Content-Length', ''))
        except ValueError:
            return self._refuse(411, 'How long is it?')
        most = {'picture': devgames.MAX_PICTURE, 'trailer': devgames.MAX_TRAILER}.get(p[0], MAX_JSON)
        if not 0 < n <= most:
            return self._refuse(413, f'This file is too big. At most {most >> 20} MB.')
        try:
            if p[0] in ('picture', 'trailer') and len(p) == 1:
                return self._take(p[0], n)
            d = json.loads(self.rfile.read(n))
            if p == ['save']:
                gid, bad = f.save(d); return self._send(200 if gid else 400, dict(id=gid) if gid else dict(errors=bad))
            if p == ['remove']:
                gid = d.get('id') if isinstance(d, dict) else None
                if not isinstance(gid, str) or not devgames.ID.match(gid):
                    return self._send(400, {'errors': {'all': 'No such game.'}})
                f.news.put(('letgo', gid)); ok = devgames.remove(gid); f.news.put(('removed', gid)); return self._send(200 if ok else 404, {} if ok else {'errors': {'all': 'This game is not here any more.'}})
        except (ValueError, RecursionError):
            return self._refuse(400, 'The page sent something odd. Please try again.')
        except OSError as e:
            print('game form:', type(e).__name__, e); return self._refuse(500, 'The file could not be saved.')
        self._refuse(404, 'Not here.')

    def _take(self, kind, n):
        f = self.owner; name = secrets.token_hex(12); path = f.up / name; left = n
        with open(path, 'wb') as h:
            while left:
                b = self.rfile.read(min(left, 1 << 18))
                if not b:
                    break
                h.write(b); left -= len(b)
        why = 'The file did not arrive whole.' if left else None
        if why is None and kind == 'picture' and not devgames.good_picture(path.read_bytes()):
            why = 'This is not a picture the game can show.'
        if why is None and kind == 'trailer':
            with open(path, 'rb') as h:
                ext = devgames.trailer_kind(h.read(16))
            if ext is None:
                why = 'The trailer must be an MP4 or WebM file.'
            else:
                q = path.with_suffix('.' + ext); os.rename(path, q); path = q; why = f.probe(path)
        if why:
            path.unlink(missing_ok=True); return self._send(400, {'errors': {kind: why}})
        f.take(kind, name, path); self._send(200, {'ref': name})
