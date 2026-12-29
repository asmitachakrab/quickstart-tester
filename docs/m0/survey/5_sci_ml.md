# Survey result: 5_sci_ml (2026-12-29, subagent read-only; NOT yet verified by us)

Walk in frozen order. 4 eligible found; joblib was the last one checked before the fourth was reached, then matplotlib and sympy were evaluated as shown. No credentials skips.

| # | Package | Ruling | Page / reason |
|---|---|---|---|
| 1 | pillow | ELIGIBLE | Tutorial https://pillow.readthedocs.io/en/stable/handbook/tutorial.html (v13.0.0 docs); install page https://pillow.readthedocs.io/en/stable/installation/basic-installation.html. Tutorial opens `Image.open("hopper.ppm")` and the page seems not to supply that file; `im.show()` opens an external viewer. Both are candidate friction points, not yet tested |
| 2 | scipy | SKIP (check 1) | Agent found only a User Guide index, no quickstart. **Unverified by us**: re-check before final, since scipy may have a "getting started" page the agent missed |
| 3 | fonttools | SKIP (check 1) | Docs home has no quickstart/tutorial, only API pages and `pip install fonttools` |
| 4 | scikit-learn | ELIGIBLE | https://scikit-learn.org/stable/getting_started.html (page says 1.10.0). No install step on page (points to install docs). Doctest-style blocks |
| 5 | joblib | SKIP (check 1) | Docs home has no quickstart page, only user guide sections. Unverified by us |
| 6 | matplotlib | ELIGIBLE | https://matplotlib.org/stable/users/explain/quick_start.html (3.11.2). No install step; imports may not be on the page; `plt.show()` needs a GUI backend (headless friction) |
| 7 | sympy | ELIGIBLE | https://docs.sympy.org/latest/tutorials/intro-tutorial/index.html (docs 1.14.0), install page https://docs.sympy.org/latest/install.html. A block shows `math.sqrt(8)` as `2.82842712475`, possibly truncated; unverified |

Order note: the frozen order was pillow, scipy, fonttools, scikit-learn, joblib, matplotlib, sympy. Because 4 eligible were reached at sympy, all seven were walked. The four eligible are pillow, scikit-learn, matplotlib, sympy.

## Caveats
- Fetch tool summarised pages. Only short blocks are near-verbatim. Re-extract from raw sources with curl and save SHA-256 before testing.
- A skip for "no quickstart page" (check 1) is a judgement. scipy, fonttools and joblib skips must be re-confirmed by reading their docs front pages directly, or they stay logged as "not confirmed".
- Pillow and matplotlib are fragile on a headless Linux runner (no display). Treat display-only failures as ENV_FAULT, not GUIDE_FAULT, per the labelling protocol.
