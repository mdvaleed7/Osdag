# Validation | 2026-12-13

`python -m unittest discover -s tests -v` passed one test with six assertions. For unsorted [20,12,16,16] at 16, inclusive upper/lower choices are 16, strict neighbours 20/12. With limits 18 and 14 no strict neighbour exists. tests/test_catalogue_bounds.py loads utils/common/common_calculation.py. No strength calculation is validated.

## Limits

Module_test.py uses a custom suite; its execution by the default pytest job was not established. utils/calculations/fin_plate_calculator.py adds two placeholder inputs; distinguish it from design_type/connection/fin_plate_connection.py. No active call to that placeholder confirmed. GUI, CAD, database, reports and code checks unverified.

## Master QA Audit & P0/P1 Remediation (2026-12-21)

- Removed tracked stray JVM/debugger PID artifact `.attach_pid3495` from repository root.
- Verified `flake8 --select=E9,F63,F7,F82 src` reports `0` fatal syntax/undefined-name errors.
- **Fixed Independently Verified P0/P1 Defects on PR branch `audit/optistruct-master-qa`:**
  1. `src/osdag/utils/common/is800_2007.py:893` (P0): Fixed always-truthy `section_class == KEY_Plastic or KEY_Compact` → `section_class in (KEY_Plastic, KEY_Compact)` so Class 3 Semi-Compact sections correctly use `beta_b = Ze/Zp` instead of `1.0` (~12–18% unconservative).
  2. `src/osdag/design_type/flexural_member/flexure_othersupp.py:923, 934` (P0): Fixed `* self.gamma_m0` → `/ self.gamma_m0` (21% unconservative safety-factor inversion) and truthy-`or` / case-mismatch `self.section_class == 'plastic' or 'compact'`.
  3. `src/osdag/design_type/plate_girder/weldedPlateGirder.py:939` (P0): Fixed truthy-`or` `self.section_class_girder == 'Plastic' or 'Compact'` → `in ('Plastic', 'Compact')`.
  4. `src/osdag/design_type/connection/base_plate_connection.py:2846, 4911, 5457, 5581` (P1): Fixed 4 truthy-`or` checks (`dp_column_type`, `moment_bp_case`, `SHS/RHS`) and circular `CHS` weld perimeter `math.pi * self.column_D`.
- Added headless pure-Python unit & AST regression suite `tests/test_is800_headless.py`: **6/6 tests PASS (`0.603s`)**.
- **Remaining Open Upstream Issues (Documented for Qualified/IITB Review):**
  1. `src/osdag/Common.py:18` circular import causes `NameError: KEY_DP_FAB_SHOP` on direct headless import.
  2. `src/osdag/utils/common/is800_2007.py:78–97` (`Table2_web_OfI_H_box_section`, Check 2) now floors the calculated limit at `42*eps`; denominator handling under high tension still needs review.
  3. `src/osdag/design_type/plate_girder/weldedPlateGirder.py:946` was previously recorded as unassigned; the audited baseline assigns that branch, but it has not been independently qualified.

## Welded plate girder safety gate

The former GUI path could return successful status without verifying bending; it now returns **Not assessed** and cannot generate a welded-girder report. The internal legacy braced/low-shear flange-only helper uses the correct extreme-fiber distance `d/2` and refuses unverified branches. Isolated headless benchmarks do not qualify web-buckling, high-shear interaction, lateral-torsional buckling, the GUI, catalogue/material routing, CAD, or reports.

The main-branch CI job explicitly runs the headless `tests/` collection. Full-source pytest collection is separate: the Linux audit environment lacked the SQLite CLI (legacy Bolt database initialization) and PythonOCC. This is not a GUI/integration pass.
