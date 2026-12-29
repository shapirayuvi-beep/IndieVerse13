"""The built game holds only the modules that a plain import names: one loaded by a name made up while running is missing there, and the game falls over"""
import pathlib
import re
import unittest

CODE = pathlib.Path(__file__).resolve().parents[3] / 'game' / 'cozy'


class Imports(unittest.TestCase):
    def test_nothing_is_loaded_by_a_made_up_name(self):
        for f in sorted(CODE.glob('*.py')):
            self.assertNotIn('import_module', f.read_text(encoding='utf8'), f.name)

    def test_every_module_is_named_by_an_import(self):
        words = '\n'.join(l for f in [*CODE.glob('*.py'), *CODE.parent.glob('*.py')] for l in f.read_text(encoding='utf8').splitlines() if 'import' in l)
        for f in sorted(CODE.glob('*.py')):
            if f.stem not in ('__init__', 'facades'):          # facades: the houses of the first version, used by nothing now
                self.assertRegex(words, rf'\b{re.escape(f.stem)}\b', f.name)


if __name__ == '__main__':
    unittest.main()
