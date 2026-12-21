# `Osdag` — Permanent Engineering & Development Standards

Read [`PROJECT_CONTEXT.md`](docs/engineering/PROJECT_CONTEXT.md), [`ENGINEERING_DECISIONS.md`](docs/engineering/ENGINEERING_DECISIONS.md), [`VALIDATION.md`](docs/engineering/VALIDATION.md), [`VERIFICATION_MATRIX.md`](docs/engineering/VERIFICATION_MATRIX.md), and [`ROADMAP.md`](docs/engineering/ROADMAP.md) before editing.

## 1. Repository Role & Upstream Fork Policy
- **Role:** Fork of upstream IIT Bombay Osdag (Python / PyQt5 / PythonOCC / SQLite IS 800:2007 steel design & connection suite).
- **Upstream Discipline:** Respect LGPL/upstream contribution rules, keep diffs minimal and tightly scoped, and clearly distinguish upstream bugs from fork-local changes in `docs/engineering/VALIDATION.md`.

## 2. Governing Standards & Verified P0/P1 Invariants
- **Standard:** IS 800:2007 (LSM), IS 808:1989, IS 2062:2011, IS 5624:1993, IS 456:2000 (base plate bearing).
- **Mandatory Code Invariants (Regression-Guarded in `tests/test_is800_headless.py`):**
  - Never write Python truthy-`or` membership checks (`x == A or B`); always write `x in (A, B)`.
  - `IS800_2007.cl_8_2_1_2_design_bending_strength`: Class 3 Semi-Compact sections MUST use `beta_b = Ze / Zp`, NOT `1.0`.
  - Partial safety factors (`gamma_m0`, `gamma_m1`) MUST always divide characteristic strengths (`* fy / gamma_m0`, NEVER `* gamma_m0`).
  - Keep pure calculation checks testable headlessly without importing PyQt5, PythonOCC, or launching a GUI.

## 3. Mandatory Offline Verification Gates
```powershell
python -m unittest discover -s tests -v
flake8 --select=E9,F63,F7,F82 src
```
- **Gate:** `0` fatal `flake8` errors (`E9,F63,F7,F82`) and `100%` headless `unittest` pass.
- **Environment Boundary:** Headless unit tests verify pure IS 800 math, catalogue helpers, and AST invariants ONLY. Full PyQt5 GUI, PythonOCC 3D CAD rendering, LaTeX/PDF design reports, and upstream `Module_test.py` require a conda PyQt5 + pythonocc-core environment and must NEVER be reported as verified unless actually executed.

## 4. Known Open Upstream Issues (Tracked for Qualified Review)
1. `src/osdag/Common.py:18` circular import (`from .utils.common.component import *` before `KEY_DP_FAB_SHOP` definition).
2. `src/osdag/utils/common/is800_2007.py:78–97` (`Table2_web_OfI_H_box_section`, Check 2) `min(..., 42*eps)` web-ratio cap (requires upstream/qualified confirmation before altering section classification).
3. `src/osdag/design_type/plate_girder/weldedPlateGirder.py:946` unassigned `bending_strength_section` under high shear for Plastic/Compact girders (`TODO` upstream).

## 5. Git & Change Management
- Default branch: `codex/engineering-baseline`. Never commit temporary PID/cache/IDE artifacts (`.attach_pid*`, `__pycache__/`, `.pyc`). Work on feature branches and require qualified review before merging safety-impacting calculation changes.
