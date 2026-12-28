"""The filled shelves of Kettleton's places: the same script as kettle_rooms.py, baked as a set of its own."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); SHELF = True
exec(compile(open(os.path.join(HERE, 'kettle_rooms.py'), encoding='utf-8').read(), 'kettle_rooms.py', 'exec'))
