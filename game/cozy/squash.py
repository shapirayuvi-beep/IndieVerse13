"""Model files made small for the download, without losing a single bit (.bmz).

A model is mostly long lists of corners, 36 bytes each. Side by side, the same byte of all corners packs far better than corner after corner, and better still
when only the change from one corner to the next is written. unsquash() gives back exactly the .bam that went in.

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


def unsquash(data):
    """the .bam file again"""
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
    data = squash(raw, lists_in(raw, node), small=small); assert unsquash(data) == raw
    with open(path, 'wb') as f:
        f.write(data)
