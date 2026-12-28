"""Pack build/win_amd64 into dist/IndieVerse-Windows.zip:  py -3.13 tools/make_zip.py"""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / 'build' / 'win_amd64', ROOT / 'dist' / 'IndieVerse-Windows.zip'
OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    files = [f for f in sorted(SRC.rglob('*')) if f.is_file() and f.name != 'IndieVerse-debug.exe']          # the debug program is for us only
    for f in files:
        z.write(f, Path('IndieVerse') / f.relative_to(SRC))
print(OUT, len(files), 'files', round(OUT.stat().st_size / 2**20), 'MB')
