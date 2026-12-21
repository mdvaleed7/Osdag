# Engineering Verification Matrix — `Osdag`

**Last Verified:** 2026-12-21 (`audit/optistruct-master-qa`, 6/6 headless unittest PASS, `flake8 E9,F63,F7,F82` = 0 errors)

| ID | Calculation / Check | Authoritative Source | Implementation | Independent Benchmark & Expected | Tolerance | Status |
|---|---|---|---|---|---|---|
| OS-01 | Catalogue size selection bounds (inclusive & strict neighbors) | Internal catalogue selector invariant | `src/osdag/utils/common/common_calculation.py` | `[20, 12, 16, 16]` at `16`: higher=`16`, smaller=`16`, next=`20`, prev=`12`; bounded `None` | Exact | **PASS (Headless CI)** (`test_catalogue_bounds.py`) |
| OS-02 | Tension yielding (`T_dg`) & net-section rupture (`T_dn`) | IS 800:2007 Cl. 6.2 & Cl. 6.3.1 | `src/osdag/utils/common/is800_2007.py` | `Ag=1000, fy=250` → `227,272.73 N`; `An=800, fu=410` → `236,160.00 N` | `0.01 N` | **PASS (Headless CI)** (`test_is800_headless.py`) |
| OS-03 | Column buckling imperfection factors (`a/b/c/d`) | IS 800:2007 Table 7 | `src/osdag/utils/common/is800_2007.py` | `a=0.21, b=0.34, c=0.49, d=0.76` | Exact | **PASS (Headless CI)** (`test_is800_headless.py`) |
| OS-04 | Design bending strength `M_d` for Plastic, Compact & Semi-Compact sections | IS 800:2007 Cl. 8.2.1.2 | `src/osdag/utils/common/is800_2007.py:893` | `Zp=1e6, Ze=0.85e6, fy=250, gamma_m0=1.1`: Plastic `227.273e6 N·mm`; Semi-Compact `193.182e6 N·mm` (fixed P0 truthy-`or` bug); Cantilever cap `1.5*Ze*fy/gamma_m0` | `1.0 N·mm` | **PASS (Headless CI)** (`test_is800_headless.py`) |
| OS-05 | High-shear semi-compact flexure (`Ze*fy/gamma_m0`) & base-plate branch guards | IS 800:2007 Cl. 8.2.1.2, Cl. 9.2.2, Cl. 10.3.6 | `flexure_othersupp.py`, `weldedPlateGirder.py`, `base_plate_connection.py` | Fixed P0 `* gamma_m0` inversion (21% unconservative) and 6 remaining truthy-`or` bugs; AST regression guard enforced | Exact AST | **PASS (AST Guard CI)** / **NOT CHECKED (Full Connection Module Runtime — Requires PyQt5/OCC)** |
| OS-06 | Web classification `Table2_web_OfI_H_box_section` Check 2 & `Common.py` circular import | IS 800:2007 Table 2 | `is800_2007.py:78–97`, `Common.py:18`, `weldedPlateGirder.py:946` | Upstream `min(..., 42*eps)` cap, `Common.py` import cycle, and plate-girder high-shear TODO remain open | N/A | **OPEN / DOCUMENTED FOR UPSTREAM REVIEW** |
| OS-07 | Full GUI, 3D PythonOCC CAD, LaTeX/PDF reports & `Module_test.py` | Osdag upstream suite | `src/osdag/gui/`, `cad/`, `design_report/` | Requires conda PyQt5 + `pythonocc-core` + MiKTeX | N/A | **NOT CHECKED (Environment Blocker)** |
