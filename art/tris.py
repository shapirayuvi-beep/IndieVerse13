"""list the triangles of each step and the size of models whose names start with the words given: cd game && py -3.13 ../art/tris.py manor_ hall_"""
import sys, glob, os
sys.path.insert(0, os.getcwd())
from panda3d.core import NodePath
from cozy import squash
for f in sorted(glob.glob('assets/models/*.bmz')):
    n = os.path.basename(f)[:-4]
    if n.startswith(tuple(sys.argv[1:])):
        p = NodePath(squash.read(f)); a, b = p.getTightBounds()
        print(f"{n:24}", ' '.join(f"{c.getName()}={sum(g.getPrimitive(0).getNumFaces() for g in c.node().getGeoms())}" for c in p.findAllMatches('**/+GeomNode')), ' x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (a.x, b.x, a.y, b.y, a.z, b.z))
