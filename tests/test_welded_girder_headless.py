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

    def test_similarity_scaling_semi_compact_strength(self):
        # Similar sections have elastic section moduli proportional to length cubed.
        base = self.methods["bending_strength_girder"](self.girder())
        for scale in (0.5, 2.0):
            with self.subTest(scale=scale):
                shape = SimpleNamespace(flange_width=200 * scale, flange_thickness=20 * scale, depth=600 * scale)
                actual = self.methods["bending_strength_girder"](self.girder(section_property=shape))
                self.assertAlmostEqual(actual / base, scale**3, places=10)

    def test_zero_and_overlapping_flange_geometry_never_returns_capacity(self):
        for width, thickness, depth in (
            (0, 20, 600), (200, -20, 600), (200, 300, 600), (200, 301, 600),
            (math.nan, 20, 600), (200, 20, math.inf),
        ):
            with self.subTest(width=width, thickness=thickness, depth=depth):
                shape = SimpleNamespace(flange_width=width, flange_thickness=thickness, depth=depth)
                trial = self.girder(section_property=shape)
                with self.assertRaisesRegex(ValueError, "invalid flange geometry"):
                    self.methods["bending_strength_girder"](trial)
                self.assertFalse(hasattr(trial, "M_d"))

    def test_unverified_support_and_slender_section_never_return_capacity(self):
        for overrides in ({"support": None}, {"section_class_girder": "Slender"}):
            with self.subTest(overrides=overrides):
                trial = self.girder(**overrides)
                with self.assertRaisesRegex(NotImplementedError, "not assessed"):
                    self.methods["bending_strength_girder"](trial)
                self.assertFalse(hasattr(trial, "M_d"))

    def test_plastic_and_compact_flange_bending_against_force_couple(self):
        # Independent mechanics: compressive force acts at upper flange centroid
        # and tensile force at lower centroid 580 mm away.
        expected = (200 * 20 * 250 / 1.1) * 580
        for section_class in ("Plastic", "Compact"):
            with self.subTest(section_class=section_class):
                trial = self.girder(section_class_girder=section_class)
                actual = self.methods["bending_strength_girder"](trial)
                self.assertAlmostEqual(actual, expected, delta=0.01)

    def test_unphysical_material_input_never_returns_capacity(self):
        for fy, gamma in ((0, 1.1), (-250, 1.1), (math.nan, 1.1), (250, 0), (250, math.inf)):
            with self.subTest(fy=fy, gamma=gamma):
                trial = self.girder(material_property=SimpleNamespace(fy=fy), gamma_m0=gamma)
                with self.assertRaisesRegex(ValueError, "yield strength or resistance factor"):
                    self.methods["bending_strength_girder"](trial)
                self.assertFalse(hasattr(trial, "M_d"))

    def test_rejected_repeat_clears_prior_capacity_for_same_member(self):
        trial = self.girder()
        self.assertGreater(self.methods["bending_strength_girder"](trial), 0)
        trial.high_shear_check = True
        with self.assertRaisesRegex(NotImplementedError, "low shear has not been established"):
            self.methods["bending_strength_girder"](trial)
        for name in ("M_d", "bending_strength_section_reduced", "beta_b_lt"):
            self.assertFalse(hasattr(trial, name))

    def test_extreme_size_overflow_does_not_expose_a_capacity(self):
        props = SimpleNamespace(flange_width=200, flange_thickness=1.0e120, depth=1.0e125)
        trial = self.girder(section_property=props)
        with self.assertRaisesRegex(ValueError, "outside the numeric range"):
            self.methods["bending_strength_girder"](trial)
        self.assertFalse(hasattr(trial, "M_d"))
