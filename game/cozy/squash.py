"""Model files made small for the download, without losing a single bit (.bmz).

A model is mostly long lists of corners, 36 bytes each. Side by side, the same byte of all corners packs far better than corner after corner, and better still
when only the change from one corner to the next is written. unsquash() gives back exactly the .bam that went in.

BMZ3 (since C3) is a fifth smaller again: most numbers in those lists are whole steps of 1/8 ... 1/16384 (build_art.py rounds them so), and written as whole numbers the change
from corner to corner is tiny; a triangle names its corners by how far they lie below the newest one.

file: b'BMZ1' (or b'BMZ2': packed smaller but slower to open, for what the start of the game does not wait for), how many lists, for each list (place, length,
bytes in a row), then the packed bytes. Images that the start does not wait for are packed the same way (.txo.xz)
"""
import lzma
import struct
import zlib
import numpy as np


def tight(data, image=False):
    """the smallest packing; tenths of a second for a big image to open again, on a thread of its own. Images are blocks of 8 and 16 bytes, so the packer is
    told to look at the place inside the block; the lists of a model are single bytes in a row, where the place says nothing"""
    lc, lp, pb = (1, 3, 3) if image else (0, 0, 0)
    return lzma.compress(data, format=lzma.FORMAT_ALONE, filters=[dict(id=lzma.FILTER_LZMA1, preset=9 | lzma.PRESET_EXTREME, dict_size=1 << 24, nice_len=273, lc=lc, lp=lp, pb=pb)])


def squash(raw, lists, level=9, small=False):
    """raw: a .bam file; lists: [(place, length, row)] parts of it that are plain rows"""
    out = np.frombuffer(raw, np.uint8).copy()
    for o, n, s in lists:
        a = out[o:o + n].reshape(-1, s); out[o:o + n] = np.diff(a, axis=0, prepend=np.zeros((1, s), np.uint8)).T.ravel()
    return (b'BMZ2' if small else b'BMZ1') + struct.pack('<I', len(lists)) + b''.join(struct.pack('<III', *e) for e in lists) + (tight(out.tobytes()) if small else zlib.compress(out.tobytes(), level))


STEPS = range(3, 15)          # a column of numbers may be whole steps of 1/2**k


def _fold(d): return ((d << 1) ^ (d >> 31)).view('<u4')          # small numbers of either sign become small numbers


def _column(v):
    """four bytes of each row as steps from row to row: (code, planes), or None when they are no such numbers"""
    f = np.frombuffer(v.tobytes(), '<f4')
    if np.isfinite(f).all() and np.abs(f).max(initial=0) < 1e5:
        for k in STEPS:
            q = f.astype(float) * 2 ** k
            if (q == np.round(q)).all() and np.abs(q).max(initial=0) < 2 ** 30:
                q = q.astype('<i4'); d = _fold(np.diff(q, prepend=np.int32(0)).astype('<i4')); return (k, d.view(np.uint8).reshape(-1, 4).T) if (q / 2.0 ** k).astype('<f4').tobytes() == f.tobytes() else None


def _corners(b, s):
    """a list of triangles whose corners are numbered in the order they first appear"""
    w = np.frombuffer(b, '<u%d' % s).astype(np.int64); new = np.maximum.accumulate(np.concatenate([[-1], w[:-1]])) + 1; d = new - w
    return d.astype('<u%d' % s).view(np.uint8).reshape(-1, s).T if (d >= 0).all() and (np.cumsum(d == 0) - (d == 0) == new).all() else None


def pack3(raw, lists):
    """raw as a BMZ3 file; the lists as squash() wants them"""
    out = np.frombuffer(raw, np.uint8).copy(); head = b''
    for o, n, s in lists:
        a = np.frombuffer(raw, np.uint8, n, o).reshape(-1, s); w = _corners(a.tobytes(), s) if s in (2, 4) else None
        if w is not None:
            out[o:o + n] = w.ravel(); head += struct.pack('<IIIB', o, n, s, 255); continue
        P, codes = [], []
        for c in range(0, s, 4):
            q = _column(a[:, c:c + 4]) if c + 4 <= s else None; codes.append(q[0] if q else 0); P.append(q[1] if q else np.diff(a[:, c:c + 4], axis=0, prepend=np.zeros((1, min(4, s - c)), np.uint8)).T)
        out[o:o + n] = np.concatenate(P).ravel(); head += struct.pack('<IIIB', o, n, s, 0) + bytes(codes)
    return b'BMZ3' + struct.pack('<II', len(lists), len(head)) + head + tight(out.tobytes())


def _open3(data):
    k, h = struct.unpack_from('<II', data, 4); q = np.frombuffer(bytearray(lzma.decompress(memoryview(data)[12 + h:])), np.uint8); at = 12
    for _ in range(k):
        o, n, s, kind = struct.unpack_from('<IIIB', data, at); at += 13; a = q[o:o + n].reshape(s, -1)
        if kind == 255:
            d = np.ascontiguousarray(a.T).view('<u%d' % s).ravel(); z = d == 0; q[o:o + n] = (np.cumsum(z, dtype=np.int64) - z - d).astype('<u%d' % s).view(np.uint8); continue
        rows = np.empty((n // s, s), np.uint8)
        for i, c in enumerate(range(0, s, 4)):
            e = data[at + i]; b = a[c:c + 4]
            if e:
                d = np.ascontiguousarray(b.T).view('<u4').ravel(); v = np.cumsum((d >> 1).view('<i4') ^ -(d & 1).view('<i4'), dtype='<i4'); rows[:, c:c + 4] = (v / 2.0 ** e).astype('<f4').view(np.uint8).reshape(-1, 4)
            else:
                rows[:, c:c + 4] = np.cumsum(b, axis=1, dtype=np.uint8).T
        q[o:o + n] = rows.ravel(); at += (s + 3) // 4
    return q.tobytes()


def unsquash(data):
    """the .bam file again"""
    if data[:4] == b'BMZ3':
        return _open3(data)
    if data[:4] not in (b'BMZ1', b'BMZ2'):
        raise ValueError('not a squashed model')
    k, = struct.unpack_from('<I', data, 4); q = np.frombuffer(bytearray((lzma if data[3:4] == b'2' else zlib).decompress(memoryview(data)[8 + 12 * k:])), np.uint8)
    for i in range(k):
        o, n, s = struct.unpack_from('<III', data, 8 + 12 * i); q[o:o + n] = np.cumsum(q[o:o + n].reshape(s, -1), axis=1, dtype=np.uint8).T.ravel()
    return q.tobytes()


def lists_in(raw, node, least=512):
    """where the corner and triangle lists of this model lie in its file"""
    from panda3d.core import NodePath
    found = []
    for g in NodePath(node).findAllMatches('**/+GeomNode'):
        for ge in g.node().getGeoms():
            vd = ge.getVertexData(); arrays = [vd.getArray(i) for i in range(vd.getNumArrays())] + [p.getVertices() for p in ge.getPrimitives() if p.isIndexed()]
            for a in arrays:
                d = bytes(a.getHandle().getData()); o = raw.find(d) if len(d) >= least else -1
                if o >= 0 and all(o + len(d) <= q or o >= q + n for q, n, _ in found):
                    found.append((o, len(d), a.getArrayFormat().getStride()))
    return found


def read(path):
    """the node in a .bmz file"""
    from panda3d.core import BamFile, StringStream
    with open(path, 'rb') as f:
        s = StringStream(unsquash(f.read()))
    b = BamFile(); return b.readNode() if b.openRead(s, str(path)) else None


def write(node, path, small=False):
    """node as a .bmz file"""
    import os, tempfile
    from panda3d.core import Filename, NodePath
    fd, t = tempfile.mkstemp('.bam'); os.close(fd)
    try:
        NodePath(node).writeBamFile(Filename.fromOsSpecific(t))
        with open(t, 'rb') as f:
            raw = f.read()
    finally:
        os.remove(t)
    data = pack3(raw, lists_in(raw, node)) if small else squash(raw, lists_in(raw, node)); assert unsquash(data) == raw
    with open(path, 'wb') as f:
        f.write(data)
