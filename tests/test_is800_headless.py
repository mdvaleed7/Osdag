"""Headless verification of pure-Python IS 800:2007 equations and P0/P1 regression guards."""

import ast
import sys
from pathlib import Path
from unittest import TestCase

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_is800_class():
    sys.path.insert(0, str(REPO_ROOT / "src"))
    try:
        from osdag.utils.common.is800_2007 import IS800_2007
        return IS800_2007
    finally:
        sys.path.pop(0)


class IS800HeadlessBenchmarks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.IS800 = _load_is800_class()

    def test_tension_yielding_and_rupture_clauses_6_2_and_6_3_1(self):
        # Cl. 6.2: T_dg = A_g * f_y / gamma_m0 = 1000 * 250 / 1.10 = 227272.73 N
        t_dg = self.IS800.cl_6_2_tension_yielding_strength(1000.0, 250.0)
        self.assertAlmostEqual(t_dg, 1000.0 * 250.0 / 1.10, places=2)

        # Cl. 6.3.1: T_dn = 0.9 * A_n * f_u / gamma_m1 = 0.9 * 800 * 410 / 1.25 = 236160 N
        t_dn = self.IS800.cl_6_3_1_tension_rupture_strength(800.0, 410.0)
        self.assertAlmostEqual(t_dn, 0.9 * 800.0 * 410.0 / 1.25, places=2)

    def test_imperfection_factors_table_7(self):
        self.assertAlmostEqual(self.IS800.cl_7_1_2_1_imperfection_factor("a"), 0.21)
        self.assertAlmostEqual(self.IS800.cl_7_1_2_1_imperfection_factor("b"), 0.34)
        self.assertAlmostEqual(self.IS800.cl_7_1_2_1_imperfection_factor("c"), 0.49)
        self.assertAlmostEqual(self.IS800.cl_7_1_2_1_imperfection_factor("d"), 0.76)

    def test_design_bending_strength_cl_8_2_1_2_plastic_compact_and_semicompact(self):
        # Plastic section, fy=250 MPa, gamma_m0=1.1, Zp=1e6 mm^3, Ze=0.85e6 mm^3
        md_ss = self.IS800.cl_8_2_1_2_design_bending_strength(
            "Plastic", 1.0e6, 0.85e6, 250.0, 1.10, "Simply Supported"
        )
        self.assertAlmostEqual(md_ss, 1.0e6 * 250.0 / 1.10, delta=1.0)

        # Semi-Compact section MUST use beta_b = Ze/Zp -> Md = Ze * fy / gamma_m0
        # (Regression guard for P0 truthy-or bug that previously returned Zp * fy / gamma_m0)
        md_sc = self.IS800.cl_8_2_1_2_design_bending_strength(
            "Semi-Compact", 1.0e6, 0.85e6, 250.0, 1.10, "Simply Supported"
        )
        self.assertAlmostEqual(md_sc, 0.85e6 * 250.0 / 1.10, delta=1.0)

        # Cantilever cap = 1.5 * Ze * fy / gamma_m0; when Zp = 2.0 * Ze, cap governs
        md_cant = self.IS800.cl_8_2_1_2_design_bending_strength(
            "Plastic", 2.0e6, 1.0e6, 250.0, 1.10, "Cantilever"
        )
        self.assertAlmostEqual(md_cant, 1.5 * 1.0e6 * 250.0 / 1.10, delta=1.0)

    def test_web_buckling_and_high_shear_thresholds(self):
        self.assertFalse(self.IS800.cl_8_2_1_2_high_shear_check(59.0, 100.0))
        self.assertTrue(self.IS800.cl_8_2_1_2_high_shear_check(61.0, 100.0))

    def test_no_truthy_or_or_inverted_gamma_m0_regressions_in_audited_modules(self):
        checked_files = [
            REPO_ROOT / "src/osdag/utils/common/is800_2007.py",
            REPO_ROOT / "src/osdag/design_type/flexural_member/flexure_othersupp.py",
            REPO_ROOT / "src/osdag/design_type/plate_girder/weldedPlateGirder.py",
            REPO_ROOT / "src/osdag/design_type/connection/base_plate_connection.py",
        ]
        for path in checked_files:
            src = path.read_text(encoding="utf-8")
            tree = ast.parse(src, filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
                    has_cmp = any(isinstance(v, ast.Compare) for v in node.values)
                    bad_const = [v for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str) and v.value]
                    bad_key = [v for v in node.values if isinstance(v, ast.Name) and v.id.startswith(("KEY_", "TYPE_", "DISP_"))]
                    self.assertFalse(
                        has_cmp and (bad_const or bad_key),
                        f"Truthy-or bug found in {path.name}:{node.lineno}: {ast.unparse(node)}",
                    )
        flex_src = (REPO_ROOT / "src/osdag/design_type/flexural_member/flexure_othersupp.py").read_text(encoding="utf-8")
        self.assertNotIn("* self.material_property.fy\n                        * self.gamma_m0", flex_src)

    def test_table2_web_check2_floor_and_welded_plate_girder_high_shear(self):
        # IS 800 Table 2 Check 2: Plastic pure bending (r1=0) allows d/tw <= 84*eps (previously broken by min(..., 42*eps))
        res_plastic = self.IS800.Table2_web_OfI_H_box_section(
            depth=600.0, web_thickness=10.0, f_y=250.0, axial_load=0.0, load_type="Compression", section_class="Plastic"
        )
        # ratio = 60 <= 84 (pure bending) -> Check 2 MUST pass (previously failed because min(84, 42) = 42!)
        self.assertEqual(res_plastic[1], "Pass")

        # Verify weldedPlateGirder.py no longer has bare unassigned `bending_strength_section` statement
        wpg_src = (REPO_ROOT / "src/osdag/design_type/plate_girder/weldedPlateGirder.py").read_text(encoding="utf-8")
        self.assertNotIn("\n                    bending_strength_section\n", wpg_src)

    def test_partial_fixity_uses_the_existing_fixed_hinged_average(self):
        name = "cl_7_5_1_2_equivalent_slenderness_ratio_of_truss_compression_members_loaded_one_leg"
        solve = getattr(self.IS800, name)
        for bolt_count, coefficients in ((1, (1.0, 0.425, 40)), (2, (0.45, 0.475, 12.5))):
            with self.subTest(bolt_count=bolt_count):
                result = solve(2500, 18, 75, 60, 6, 250, bolt_count, "Partial")
                for actual, expected in zip(result[3:], coefficients):
                    self.assertAlmostEqual(actual, expected, places=12)
                k1, k2, k3 = coefficients
                E = 200_000
                from math import pi, sqrt
                factor = sqrt(pi**2 * E / 250)
                vv, psi = 2500 / (18 * factor), 135 / (12 * factor)
                self.assertAlmostEqual(result[0], sqrt(k1 + k2 * vv**2 + k3 * psi**2), places=12)
