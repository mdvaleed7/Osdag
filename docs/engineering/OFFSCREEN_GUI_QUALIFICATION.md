# Osdag catalogue and offscreen validation

Source baseline: `8aa1f4fbbeb0afe45d6c987f12ca5acfec595ee8` plus the present catalogue and startup fix. No Windows, hardware 3D viewport, report output, complete welded design, or IS 800:2026 equivalence is claimed.

## Reproducible smoke

Use a disposable writable source checkout and an isolated conda-forge environment. The tested Linux x86-64 combination was Python 3.11.18, PyQt 5.15.11 (Qt 5.15.15), and pythonocc-core 7.8.1.1. Keep the desktop unchanged; do not disable antivirus. FOSSEE's [official upstream install guide](https://static.fossee.in/osdag/installation-files/2026/release-2026-Feb-05.pdf) describes an upstream packaged comparator, not this fork.

```sh
micromamba create -p ./osdag-smoke-env --override-channels -c conda-forge \
  python=3.11.18 pyqt=5.15.11 pythonocc-core=7.8.1.1 numpy
./osdag-smoke-env/bin/python -m pip install requests pylatex pyyaml pygithub pandas openpyxl
PYTHONPATH=src QT_QPA_PLATFORM=offscreen ./osdag-smoke-env/bin/python scripts/offscreen_gui_smoke.py
./osdag-smoke-env/bin/python -m unittest discover -s tests -v
```

Evidence from the Linux cloud: a real Qt widget grab of Osdag's main window, 900 × 600 with 11 panels; live bundled Bolt/Material/Beams reads; OCC kernel box volume 24 for edges 2, 3, and 4; direct loaded welded class returns **Not assessed**. This is main-window UI rendering and CAD **kernel** verification, not OpenGL viewport or an end-to-end design module. The welded entry in the main screen remains disabled. No report, model file, or design assertion was generated.

## Catalogue and packaging

Fresh writable installation builds the SQLite database from the shipped SQL without a separate SQLite shell executable. The bootstrap validates required data tables before installing the file. An existing nonempty catalogue is neither silently reset nor overwritten after a timestamp change; if invalid, opening fails with a backup/recovery diagnostic. Migration of user tables and a read-only installation's first-run storage strategy are not implemented. The legacy source-export command is separate and was not validated.

Modern startup imports pandas and openpyxl; the dependency metadata declares both. The window uses Qt focus rather than moving/clicking the global mouse. No X11 mouse-input backend is required for the offscreen main-window smoke.

## Welded checks supported by the evidence

- Independent flange-only elastic geometry, verified for the synthetic 600 mm deep × 200 mm wide × 20 mm thick flange pair: subtract the central rectangle from the envelope, then divide by half depth to obtain 2,243,555.56 mm³. The [Bentley IS 800:2007 bending notes](https://docs.bentley.com/LiveContent/web/STAAD.Pro%20Help-v2024/en/topics/Design_Codes/Indian_Codes/c-stpst_IS800-2007_Bending.html) corroborate the half-depth/flange-only geometry for their slender-section example; that is a geometry cross-check, not reclassification of this fixture or qualification of a slender section.
- Plastic/Compact helper check uses an independent flange force couple: each flange area 4,000 mm², fy 250 MPa, γ 1.10, centroid separation 580 mm, yielding 527.272727 kN·m in the isolated branch. Semi-compact helper uses the elastic modulus and yields 509.898990 kN·m. Vendor [IS 800:2007 I-section example without LTB](https://docs.bentley.com/LiveContent/web/STAAD.Pro-v2025.0.1/Help/en/topics/Verification/09%20Steel%20Design/v-stpst_IS_800_2007_LSD_-_I_Section_-_without_LTB.html) independently illustrates class and low-shear selection, not this exact welded girder; no STAAD analysis was run.
- Mandatory next acceptance cases: traceable plate classification, web shear buckling and stiffeners, high-shear interaction, unbraced LTB, load/support combinations, ordered result/report fields, Windows renderer, and archived signed-off project-adopted-standard benchmarks. Keep the welded path gated.

A local wheel built from clean staged sources without a pre-seeded database and rendered the same offscreen window after installation into an isolated target. First run created a validated catalogue. The development wheel version was 0.0.0 and it was not published. The build warned about legacy license metadata syntax; upstream license text and attribution are unchanged, and future packaging metadata should be reviewed against upstream rights before any external release.

## Import-order and repeated-check follow-up

Exact parent `b812ae6e2dcb29bb43ec0813dfff060400802540`: 22 headless tests passed. The solver test now imports the real source module without stripping imports or injecting private constants. Engineering label values were preserved; existing fixed/hinged averaging for partial fixity is now reachable and was independently reproduced for one and two bolts. This verifies the implementation of the existing branch, not independent qualification of compression-member design. Repeated flange tests now clear previous capacity state on failure; numeric overflow cannot expose a result.

Four independent processes tested solver-first, catalogue/Common-first, component-first, and GUI-template-first startup. Reproduce each from this checkout with `PYTHONPATH=src QT_QPA_PLATFORM=offscreen python scripts/offscreen_gui_smoke.py --first-import <module>`, using `osdag.utils.common.is800_2007`, `osdag.Common`, `osdag.utils.common.component` and `osdag.gui.ui_template`. Linux main-window rendering and the OCC kernel box test also passed again. Interactive Xvfb/GLX is blocked by the cloud executor's denied Unix-domain sockets; no 3D viewport rendering or validation is claimed. Do not enable the welded menu or use the isolated flange results for sign-off.

## Development CI scope

The Ubuntu latest hosted runner could not provision Python 3.9; its job stopped at setup, before any tests. The revised headless CI matrix targets Python 3.10, 3.11 and 3.12. This is a test-scope change, not a change to the package's declared Python compatibility (>=3.8) or proof of support or non-support outside the tested matrix. The Windows Python 3.14 source test run passed 22 headless tests following closure of test-owned temporary SQLite connections. It does not establish a Windows interactive GUI, 3D viewport or welded-member engineering qualification.
