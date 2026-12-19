"""Run the existing regression fixtures against the isolated build with scripted actors."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'research/level_brief_v1/evidence_v3'))
from prepare import build

tree = build(with_history=True)
sys.path[:0] = [str(tree), str(ROOT)]
from research.level_brief_v1 import whole_games as W

assert W.ROOT == tree
modules = ['tests.test_' + m for m in (
    'layered_learning', 'layered_learning_regressions', 'layered_learning_replay',
    'layered_alternatives', 'layered_alternatives_replay', 'interaction_memory')]
if __name__ == '__main__':
    unittest.main(module=None, argv=[sys.argv[0], '-v', *modules])
