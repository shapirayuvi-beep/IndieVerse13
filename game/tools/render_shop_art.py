"""Shop pictures of the pieces that have a Blender model, for the new look: py -3.13 tools/render_shop_art.py [names]     writes assets/shop/art/*.jpg
(the old pictures from render_shop.py stay for the old look). Build the models first with tools/build_art.py."""
import subprocess
import sys
from pathlib import Path
from build_art import BLENDER
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cozy import ships
from cozy.decor import MOODS
JOBS = [f'decor_{d}=decor_{d}' for d in ('aquarium', 'jukebox', 'arcade', 'telescope', 'beanbag', 'planetlamp', 'bonsai', 'rocket', 'piano', 'startree')] + [f'ship_{d[0]}=ship_{d[0]}' for d in ships.DESIGNS]
JOBS += [f'ship_manta=paint_{p[0]}@' + ','.join(f'{s}:#%02x%02x%02x' % tuple(round(255 * v) for v in c[:3]) for s, c in (p[3] or {}).items()) for p in ships.PAINTS]
JOBS += ['ship_acorn=trail_%s@!' % t[0] + ','.join(f'{v:.3f}' for v in (*ships.NEW['acorn']['mouths'][0][0], ships.NEW['acorn']['mouths'][0][1], *t[3][0], *t[3][1])) for t in ships.TRAILS]

code = lambda c: ''.join('%02x' % round(255 * v / max(1, *c)) for v in c)
LIGHTS = [f"{m[0]};{','.join(code(c) for c in m[3])};{code(m[4])}" for m in MOODS]                     # the cabin lights have a picture of their own: art/lib/shop_moods.py

if __name__ == '__main__':
    jobs = [j for j in JOBS if not sys.argv[1:] or any(a in j for a in sys.argv[1:])]; script = Path(__file__).resolve().parents[2] / 'art' / 'lib' / 'shop_pictures.py'
    lights = [q for q in LIGHTS if not sys.argv[1:] or any(a in 'mood_' + q for a in sys.argv[1:])]; n = 2 if lights else 3
    calls = [(script, jobs[i::n]) for i in range(min(n, len(jobs)))] + ([(script.with_name('shop_moods.py'), lights)] if lights else [])
    run = [subprocess.Popen([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-t', '4', '--python', str(f), '--', *js], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace') for f, js in calls]
    bad = 0
    for r in run:
        out = r.communicate()[0]; bad += r.returncode != 0; print('\n'.join(line for line in out.splitlines() if line.startswith('picture') or 'Error' in line or 'File "' in line))
    sys.exit(bad)
