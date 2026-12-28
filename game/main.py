"""IndieVerse: a little solar system where every planet is part of the indie game store."""
import os, sys

if getattr(sys, 'frozen', False):               # the built program shows the finished look by itself; COZY_ART=0 gives the old one
    os.environ.setdefault('COZY_ART', '1')
if os.environ.get('COZY_ART') == '0':
    os.environ['COZY_ART'] = ''
from cozy.game import main

if __name__ == '__main__':
    main()
