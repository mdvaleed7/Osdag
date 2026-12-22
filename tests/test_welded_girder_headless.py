"""Isolate source methods from the Qt/CAD entry path; no GUI validation."""
import ast
import math
from types import SimpleNamespace
from unittest import TestCase

from test_is800_headless import REPO_ROOT, _load_is800_class


class WeldedGirderBenchmarks(TestCase):
    @classmethod
    def setUpClass(cls):
        path = REPO_ROOT / "src/osdag/design_type/plate_girder/weldedPlateGirder.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        girder = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "PlateGirderWelded")
        names = {"bending_strength_girder", "func_for_validation", "results", "save_design"}
        constant = next(node for node in tree.body if isinstance(node, ast.Assign) and
                        any(isinstance(t, ast.Name) and t.id == "WELDED_GIRDER_NOT_ASSESSED" for t in node.targets))
        body = [constant] + [node for node in girder.body if isinstance(node, ast.FunctionDef) and node.name in names]
        scope = dict(math=math, IS800_2007=_load_is800_class(), KEY_DISP_DESIGN_TYPE_FLEXURE="Laterally Supported",
                     KEY_DISP_SUPPORT1="Simply Supported", KEY_DISP_SUPPORT2="Cantilever")
        exec(compile(ast.Module(body=body, type_ignores=[]), str(path), "exec"), scope)
        cls.methods = scope

    def girder(self, **overrides):
        props = dict(design_type="Laterally Supported", high_shear_check=False, section_class_girder="Semi-Compact",
                     support="Simply Supported", section_property=SimpleNamespace(flange_width=200, flange_thickness=20, depth=600),
                     material_property=SimpleNamespace(fy=250), gamma_m0=1.1)
        props.update(overrides)
        return SimpleNamespace(**props)

    def test_elastic_modulus_from_difference_of_solid_rectangles(self):
        # Full width rectangular envelope minus a same-width void between the flanges.
        i_flange = 200 * (600**3 - 560**3) / 12
        expected = (i_flange / 300) * 250 / 1.1
        actual = self.methods["bending_strength_girder"](self.girder())
        self.assertAlmostEqual(actual, expected, delta=0.01)

    def test_unbraced_or_unverified_shear_cannot_return_strength(self):
        for changes in ({"design_type": "Laterally Unsupported"}, {"high_shear_check": True}, {"high_shear_check": None}):
            trial = self.girder(**changes)
            with self.subTest(changes=changes), self.assertRaisesRegex(NotImplementedError, "not assessed"):
                self.methods["bending_strength_girder"](trial)
            self.assertFalse(hasattr(trial, "bending_strength_section_reduced"))

    def test_gui_design_and_reporting_do_not_expose_an_assessed_result(self):
        trial = self.girder(design_status=True)
        self.assertIn("not assessed", self.methods["func_for_validation"](trial, {})[0])
        self.assertFalse(trial.design_status)
        for name in ("results", "save_design"):
            with self.subTest(method=name), self.assertRaisesRegex(NotImplementedError, "not assessed"):
                self.methods[name](trial, {})
