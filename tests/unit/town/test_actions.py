"""Every kind of action has one branch in Game.act(). Two branches with one name shut the cabin's door: the first one took its key press."""
import ast
import unittest
from collections import Counter
from pathlib import Path

GAME = Path(__file__).resolve().parents[3] / 'game' / 'cozy' / 'game.py'


class Actions(unittest.TestCase):
    def test_no_kind_twice(self):
        act = next(n for n in ast.walk(ast.parse(GAME.read_text(encoding='utf8'))) if isinstance(n, ast.FunctionDef) and n.name == 'act')
        kinds, node = [], next(n for n in act.body if isinstance(n, ast.If))
        while node is not None:
            c = node.test
            if isinstance(c, ast.Compare) and getattr(c.left, 'id', '') == 'kind' and isinstance(c.ops[0], ast.Eq):
                kinds.append(c.comparators[0].value)
            node = node.orelse[0] if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If) else None
        self.assertGreater(len(kinds), 20)
        self.assertEqual([k for k, n in Counter(kinds).items() if n > 1], [])


if __name__ == '__main__':
    unittest.main()
