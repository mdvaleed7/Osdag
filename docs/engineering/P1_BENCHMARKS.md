# Osdag P1/P2 qualification matrix (legacy IS 800:2007)

Base: P0 candidate `4d1121e50f53e28d357f116c726178468bd82c45`. This matrix separates arithmetic/software checks from upstream integration and code qualification. The IIT Bombay/FOSSEE upstream attribution and license are unchanged.

| Priority | Case | Acceptance and evidence | Current disposition |
| --- | --- | --- | --- |
| P1 | Flange-only elastic modulus, braced, low-shear, semi-compact | For a 600 mm overall section with 200 × 20 mm flanges, derive I by subtracting a 200 × 560 mm void from a 200 × 600 mm rectangle. Ze ≈ 2,243,555.56 mm³; with fy 250 MPa and γ 1.10, M ≈ 509,898,989.90 N·mm. Compare within 0.01 N·mm. Repeat at 0.5× and 2× geometry; moment ratios 1/8 and 8. | Headless pass, not a complete section design. |
| P1 | Invalid flange geometry and unsupported assessment | Block zero width, overlapping/coincident flanges, negative thickness and nonfinite values without capacity; block unverified support, slender class, unbraced LTB and high/unknown shear. Do not create an assessed result or report. | Headless pass. PyQt event wiring was not exercised. |
| P1 | Material, bolt and profile catalogues / repeatable GUI start | Use known upstream database revision with SQLite CLI and clean setup; compare selected bolt list and one material/section row against the source catalogue; open a real dialog and show the Not assessed message and blocked report. | Unverified. Linux cloud initially had no SQLite CLI or PythonOCC; isolated conda-forge bootstrap did not complete. No user workstation changes. |
| P1 | Welded girder full acceptance | Independently establish flexure classification and actions, compare braced low shear, high shear interaction, web buckling/stiffeners, and unbraced LTB with signed-off worked examples. Check CAD/report fields, units, red flags, and cross-check design/report against same model. | Not qualified; keep welded UI and reporting gated. |
| P2 | IS 800 version adoption | Maintain 2007 baseline; separately map adopted project edition using a licensed standard and qualified review. Freeze input, full-precision interfaces, benchmark tolerances and acceptance for each check before migration. | No licensed clause-by-clause audit or IS 800:2026 claim. |

Run `python -m unittest discover -s tests -v`. Tests intentionally isolate the calculation source from Qt/CAD. The headless CI matrix is not a substitute for the GUI/CAD/report acceptance rows.

Recorded candidate check: 13/13 headless unittest cases passed on Linux.
