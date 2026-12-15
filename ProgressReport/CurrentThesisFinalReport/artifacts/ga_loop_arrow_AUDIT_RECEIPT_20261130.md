# Receipt: 10x ten-seed GA loop on the pipeline arrow (2026-11-30)

## Claim under test
User correction: `figures/fignew_pipeline.png` did not visually illustrate the
10x ten-seed GA loop on the arrow; text alone was insufficient.

## Refutation (pre-fix vs post-fix, same crop band)
- PRE-FIX image extracted from `HEAD~1:.../figures/fignew_pipeline.png`
  (`/tmp/old_fignew_pipeline.png`, sha256
  `e117646c0b683bf5e665ab7ca9c93e583c79e0e83e0bdfde2f1fc51140f2a52e`):
  vision read the rose feedback arrow label as **"reject and resample"** and
  answered **No** to "does the feedback arrow have a 10x badge".
- POST-FIX image (`figures/fignew_pipeline.png`, sha256
  `a26b7a7ec98e622e8015d2c97629b190b2d06a647a67bdf4522beeff9aa90849`):
  vision read a rose circular **"10x"** badge sitting on the feedback arrow and
  the label **"next seed: repeat GA loop 10x (seeds 42..51)"**, with no text
  overlap. Built PDF page 101 independently gave the same reading.
- Verdict: the correction is **refuted as of commit `09374a9c`**. The 10x is now
  on the arrow geometry, not only in prose. The pre-fix state *was* defective.

## Code and text changes (file:line)
- `figures/make_pipeline_figure.py:417` heading -> `Ten-seed GA loop (10x, analytic only)`.
- `figures/make_pipeline_figure.py:458` arrow label -> `next seed: repeat GA loop 10x (seeds 42..51)`.
- `figures/make_pipeline_figure.py:462-471` circular `10x` badge drawn on the
  feedback rail (magenta/rose, white text, zorder 6); parked right of the label
  after an earlier position occluded it.
- `figures/make_pipeline_figure.py:576-590` cropped inclusion derived from the
  same render (ink bbox + 20 px halo), so full and cropped PNGs cannot drift.
- `chapter_03_methodology.tex:460` `ActualText` alt text synced to the new band.
- `chapter_03_methodology.tex:461` includes `fignew_pipeline_cropped.png`.
- `Rev_Nov27_2026.md:675` checklist item PGF-04 with evidence handle.

## Verification receipts
- Generator: `artifacts/ga_loop_arrow_regen_FINAL.log`, rc=0, every fit check
  `[ok]`; wrote `fignew_pipeline.png` 1586x2017 px and
  `fignew_pipeline_cropped.png` 1554x1951 px, effective label 8.39 pt.
- Determinism: re-ran the generator; before/after sha256 identical for both PNGs
  (`a26b7a7e...`, `58364b96...`).
- OCR: `artifacts/ga_loop_arrow_OCR_FINAL.txt` reads
  `Ten-seed GA loop (10x, analytic only)` and `seeds 42..51`.
- Built PDF: `latexmk -g -pdf` then plain settle, both rc=0
  (`artifacts/latexmk_ga_loop_arrow_20261130.log`); engine `pdfTeX 3.141592653
  2026-04-21`, 220 pages; `main.log` counts = LaTeX Warning 0, Overfull hbox 0,
  Underfull hbox 0, Overfull vbox 0, undefined 0, fatal 0. `qpdf --check`:
  no syntax/stream errors. Rendered page 101 at 300 dpi; vision confirmed the
  10x badge on the arrow in the shipped PDF.
- Arithmetic claim "seeds 42..51 = 10 runs" checked directly:
  `lean artifacts/ga_loop_arrow_seed_count.lean` rc=0; theorem at
  `artifacts/ga_loop_arrow_seed_count.lean:2`:
  `theorem seed_span_42_to_51 : 51 - 42 + 1 = 10 := by decide`.
- No simulation restart: only the figure generator, LaTeX sources, PDF and
  checklist were touched; no solver/campaign artifacts were regenerated.

## Git state at answer time
- Commit `09374a9cdb3defd7f080c3c52d7dcfd99fc62e97`
  `fix(thesis): put the 10x ten-seed GA loop on the pipeline arrow`.
- `git rev-parse HEAD` = `git ls-remote --heads origin/main` = that hash.
- `git status --porcelain --untracked-files=no` = 0 lines (tracked tree clean;
  only pre-existing untracked `.bak` files and these receipts remain).
