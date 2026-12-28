"""Games that developers add on this computer: what is let in, how it is kept, and who may talk to the form."""
import http.client
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / 'game'; sys.path.insert(0, str(ROOT))
from panda3d.core import PNMImage, StringStream          # noqa: E402
from cozy import data, devform, devgames as D            # noqa: E402

GOOD = dict(title='Tidal Clock', studio='Two Tests', genre='cozy', price=4.5, blurb='A clock that runs on the tide, and you are its keeper.', link='https://example.itch.io/tidal')
MP4, WEBM = b'\0\0\0\x18ftypmp42' + b'\0' * 60, b'\x1a\x45\xdf\xa3' + b'\0' * 60


def jpeg(w=160, h=90, v=0.5):
    p = PNMImage(w, h); p.fill(v, 0.3, 0.2); s = StringStream(); p.write(s, 'a.jpg'); return bytes(s.getData())


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.home = Path(t.name)
        for k in ('USERPROFILE', 'HOME'):
            old = os.environ.get(k); os.environ[k] = t.name; self.addCleanup(lambda k=k, old=old: os.environ.__setitem__(k, old) if old is not None else os.environ.pop(k, None))
        self.assertTrue(str(D.folder()).startswith(t.name)); self.addCleanup(lambda: ([data.GAME.pop(r[0], None) for r in D.MINE], D.MINE.clear()))

    def add(self, **kw):
        values, bad = D.check({**GOOD, **kw}); self.assertEqual(bad, {}); return D.store(values, jpeg(96, 128), [jpeg()])


class Words(unittest.TestCase):
    def test_good(self):
        self.assertEqual(D.check(GOOD), (GOOD, {}))

    def test_each_field_is_checked(self):
        for k, v in (('title', ''), ('title', 'x' * 33), ('title', 'שלום לכולם'), ('title', 7), ('studio', '\U0001f600 games'), ('blurb', 'short'), ('blurb', 'x' * 181), ('genre', 'chess'), ('genre', []), ('price', -1), ('price', float('nan')),
                     ('price', True), ('price', '5'), ('price', 1000), ('link', None)):
            self.assertEqual(list(D.check({**GOOD, k: v})[1]), [k], (k, v))
        self.assertEqual(set(D.check(None)[1]), {'title', 'studio', 'blurb', 'genre', 'link'})

    def test_links(self):
        for u in ('https://a.itch.io/b?c=1#d', 'https://store.steampowered.com/app/1/'):
            self.assertEqual(D.check_link(u), u)
        for u in ('http://a.com/bcd', 'javascript:alert(1)//', 'file:///C:/Windows/x.exe', 'https://user:pw@a.com/', 'https://localhost/abc', 'https://127.0.0.1/abc', 'https://a.com:8443/', 'https://a.com/ b', 'https://a.com/"b', 'https://a.com:x/',
                  'https://-a.com/bc', 'https://', 'steam://run/1234', 'https://a.com/' + 'x' * 300, 'https://\u0430pple.com/', '\\\\server\\share\\x'):
            self.assertIsNone(D.check_link(u), u)

    def test_pictures_and_trailers(self):
        self.assertEqual(D.jpeg_size(jpeg(200, 100)), (200, 100)); self.assertTrue(D.good_picture(jpeg()))
        for b in (b'', b'\x89PNG\r\n\x1a\n' + b'\0' * 99, jpeg()[:-40], jpeg(32, 32), b'\xff\xd8\xff\xe0' + b'\0' * 40 + b'\xff\xd9', b'<script>'):
            self.assertFalse(D.good_picture(b))
        self.assertEqual([D.trailer_kind(b) for b in (MP4, WEBM, b'MZ' + b'\0' * 20, b'')], ['mp4', 'webm', None, None])


class Keeping(Base):
    def test_store_load_remove(self):
        gid = self.add(); D.load(); m = data.GAME[gid]
        self.assertEqual((m['title'], m['rating'], m['mine'], m['trailer']), ('Tidal Clock', 0.0, True, None)); self.assertEqual([r[0] for r in D.of_genre('cozy')], [gid]); self.assertEqual(D.of_genre('pvp'), [])
        self.assertEqual(len(D.MINE[0]), len(data.GAMES[0])); self.assertNotIn(gid, [g[0] for g in data.GAMES])
        self.assertTrue(D.remove(gid)); D.load(); self.assertNotIn(gid, data.GAME); self.assertEqual(D.MINE, []); self.assertFalse(D.remove(gid)); self.assertEqual(list(D.folder().iterdir()), [])

    def test_change_keeps_id_and_trailer(self):
        t = self.home / 't'; t.write_bytes(MP4); values = D.check(GOOD)[0]; gid = D.store(values, jpeg(96, 128), [jpeg()], t); a = D.read(D.folder() / gid); self.assertFalse(t.exists())
        self.assertEqual(D.store(dict(values, title='Tidal Clock 2'), jpeg(96, 128), [jpeg(), jpeg()], a['trailer'], gid), gid); b = D.read(D.folder() / gid)
        self.assertEqual((b['title'], len(b['shots']), b['added'], b['trailer'].read_bytes()), ('Tidal Clock 2', 2, a['added'], MP4)); self.assertNotEqual(a['cover'], b['cover']); self.assertEqual(len(list(D.folder().iterdir())), 1)

    def test_a_failed_save_leaves_nothing(self):
        t = self.home / 't'; t.write_bytes(b'MZ' + b'\0' * 40)
        with self.assertRaises(ValueError):
            D.store(D.check(GOOD)[0], jpeg(96, 128), [jpeg()], t)
        self.assertEqual(list(D.folder().iterdir()), [])

    def test_remove_only_takes_games(self):
        (self.home / '.cozyrings').mkdir(); save = self.home / '.cozyrings' / 'save.json'; save.write_text('{}'); D.folder().mkdir()
        for i in ('', '.', '..', '../save.json', 'my-../x', 'my-a/../..', 'MY-A', 'my-', 'C:'):
            self.assertFalse(D.remove(i), i)
        self.assertEqual(save.read_text(), '{}'); self.assertTrue(D.folder().is_dir())

    def test_a_folder_from_somebody_else(self):
        gid = self.add(); f = D.folder() / gid / 'game.json'; good = json.loads(f.read_text(encoding='utf8')); self.assertIsNotNone(D.read(f.parent))
        for k, v in (('cover', '../../save.json'), ('cover', 'C:/x.jpg'), ('cover', 'nothing.jpg'), ('shots', []), ('shots', ['a.exe']), ('shots', 5), ('trailer', good['cover']), ('trailer', 'x.mp4'), ('link', 'file:///c:/x.exe'), ('genre', 'none'), ('title', 9)):
            f.write_text(json.dumps({**good, k: v}), encoding='utf8'); self.assertIsNone(D.read(f.parent), (k, v))
        for t in ('', '[]', 'null', '{', '{"title":' + '[' * 3000):
            f.write_text(t); self.assertIsNone(D.read(f.parent), t[:9])
        D.load(); self.assertEqual(D.MINE, [])

    def test_sweep_only_takes_leftovers(self):
        gid = self.add(); (D.folder() / '.new-0123456789ab').mkdir(); (D.folder() / 'notes').mkdir(); D.sweep(); self.assertEqual({p.name for p in D.folder().iterdir()}, {gid, 'notes'})


class TheForm(Base):
    def setUp(self):
        super().setUp(); self.f = devform.Form(ROOT / 'assets' / 'form' / 'index.html', probe=lambda p: None); self.addCleanup(self.f.close); self.port = self.f.server.server_address[1]

    def ask(self, path, body=None, key=None, **headers):
        c = http.client.HTTPConnection('127.0.0.1', self.port, timeout=10); h = {'Origin': self.f.origin, **headers}; h = {k: v for k, v in h.items() if v is not None}
        if body is not None and not isinstance(body, bytes):
            body = json.dumps(body).encode()
        c.request('GET' if body is None else 'POST', f'/{self.f.key if key is None else key}/{path}', body, h); r = c.getresponse(); b = r.read(); c.close(); return r.status, (json.loads(b) if r.getheader('Content-Type') == 'application/json' else b)

    def send(self, **kw):
        ref = lambda k, b: self.ask(k, b)[1]['ref']
        return self.ask('save', {**GOOD, 'mine': True, 'cover': ref('picture', jpeg(96, 128)), 'shots': [ref('picture', jpeg())], 'trailer': ref('trailer', MP4), **kw})

    def test_only_this_computer(self):
        self.assertEqual(self.f.server.server_address[0], '127.0.0.1')

    def test_add_change_remove(self):
        code, d = self.send(); self.assertEqual(code, 200, d); gid = d['id']; g = self.ask('games')[1]['games'][0]; self.assertEqual(g['title'], 'Tidal Clock'); self.assertEqual(self.ask(f'file/{gid}/{g["cover"]}')[1][:3], b'\xff\xd8\xff')
        code, d = self.ask('save', {**GOOD, 'title': 'New name', 'id': gid, 'mine': True, 'cover': g['cover'], 'shots': g['shots'], 'trailer': g['trailer']}); self.assertEqual((code, d), (200, {'id': gid}))
        self.assertEqual(self.ask('remove', {'id': gid})[0], 200); self.assertEqual(self.ask('games')[1]['games'], [])
        self.assertEqual([self.f.news.get_nowait()[0] for _ in range(self.f.news.qsize())], ['added', 'letgo', 'changed', 'letgo', 'removed'])

    def test_what_is_missing_is_named(self):
        self.assertEqual(set(self.ask('save', {})[1]['errors']), {'title', 'studio', 'blurb', 'genre', 'link', 'cover', 'shots', 'mine'}); self.assertEqual(list(self.send(mine=False)[1]['errors']), ['mine'])
        self.assertEqual(self.send(cover='../../save.json')[0], 400); self.assertEqual(self.send(id='my-nobody-000000')[0], 400); self.assertEqual(self.ask('games')[1]['games'], [])

    def test_strangers_are_refused(self):
        b = {'id': self.send()[1]['id']}
        for kw in (dict(Origin='https://evil.example'), dict(Origin=None), dict(Origin='null'), dict(Host='evil.example'), dict(key='guess'), dict(key='')):
            self.assertEqual(self.ask('remove', b, **kw)[0], 403, kw)
        self.assertEqual(self.ask('games', key='guess')[0], 404); self.assertEqual(self.ask('games', Host='evil.example')[0], 404); self.assertEqual(len(self.ask('games')[1]['games']), 1)
        for p in ('file/../../save.json', 'file/x/y', 'file/' + b['id'] + '/game.json', '..', 'games/x'):
            self.assertEqual(self.ask(p)[0], 404, p)

    def test_odd_files_are_refused(self):
        self.assertEqual(self.ask('save', b'[' * 9000)[0], 400);         self.assertEqual(self.ask('picture', b'MZ' + b'\0' * 99)[0], 400); self.assertEqual(self.ask('trailer', b'MZ' + b'\0' * 99)[0], 400); self.assertEqual(self.ask('save', b'{')[0], 400); self.assertEqual(self.ask('save', b'x' * (devform.MAX_JSON + 1))[0], 413)
        self.assertEqual(list(self.f.up.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
