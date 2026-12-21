"""Exercise the catalogue selectors without starting Qt or loading the CAD stack."""
from pathlib import Path
from runpy import run_path
from unittest import TestCase


class CatalogueBounds(TestCase):
    def test_inclusive_and_strict_bounds(self):
        source = Path(__file__).resolve().parents[1] / "src/osdag/utils/common/common_calculation.py"
        select = run_path(str(source))
        sizes = [20, 12, 16, 16]
        self.assertEqual(select["choose_higher_value"](16, sizes), 16)
        self.assertEqual(select["choose_smaller_value"](16, sizes), 16)
        self.assertEqual(select["choose_next_value"](16, sizes), 20)
        self.assertEqual(select["choose_previous_value"](16, sizes), 12)
        self.assertIsNone(select["choose_next_value"](16, sizes, max_value=18))
        self.assertIsNone(select["choose_previous_value"](16, sizes, min_value=14))
