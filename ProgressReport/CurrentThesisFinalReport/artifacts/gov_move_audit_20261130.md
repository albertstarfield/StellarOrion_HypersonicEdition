# GOV-MOVE AUDIT ALL (2026-11-30)

compiled .tex files: 24; labels: 289; refs: 397
duplicate labels: NONE
undefined refs: NONE
fig:governing_equations label lines Ch2/Ch3: [1122] []
Derivation Chain subsection Ch2/Ch3: [1080] []
Ch3 governing text lines: [(33, 'The governing equations and the derivation chain from kinetic theory to optimisation are presented in Chapter~'), (177, 'Unlike continuum CFD methods that solve the Reynolds-Averaged Navier--Stokes (RANS) equations, this study empl')]
TOC entry: ['\\contentsline {subsection}{\\numberline {2.13.2}Derivation Chain and Governing Equations}{54}{subsection.2.13.2}%']
GOV-01 checklist line: [(679, '- [x] **GOV-01 — "Chapter 3 for now still have Governing equation and etc. Make it that it is on Chapter 2."**: moved the Chapter ')]
build log warnings/errors: overfull_hbox=0 underfull_hbox=0 undefined_ref=0 undefined_cite=0 latex_warning=0 fatal=0
HEAD: a1264afab3ba6d17038335137216ddaa53554f2a
ORIGIN: a1264afab3ba6d17038335137216ddaa53554f2a
TRACKED_MODS: NONE

## PROVE REFUTATION — concrete counterexample

Claim refuted: "all governing-equations content is still in Chapter 3."
Counterexample: fig:governing_equations is *defined* at chapter_02_literature_review.tex:1122,
and Chapter 3 only references it at chapter_03_methodology.tex:33. Therefore the universal claim is false.
