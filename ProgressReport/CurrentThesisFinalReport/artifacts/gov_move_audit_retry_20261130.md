# AUDIT ALL + PROVE REFUTATION (retry turn, 2026-11-30)

## AUDIT ALL

| Check | Result | Evidence |
|---|---|---|
| compiled source files | 24 | main.tex includes only top-level *.tex; backup dirs excluded |
| unique labels | 289 | duplicate labels: NONE |
| resolved refs | 397 | undefined refs: NONE |
| fig:governing_equations definition | Ch2 line [1122], Ch3 line none | chapter_02_literature_review.tex:1122; chapter_03_methodology.tex:33 |
| Derivation Chain subsection | Ch2 line [1080], Ch3 line none | chapter_02_literature_review.tex:1080 |
| build warning classes | {'overfull_hbox': 0, 'underfull_hbox': 0, 'undefined_ref': 0, 'undefined_cite': 0, 'latex_warning': 0, 'fatal': 0} | artifacts/gov_move_build_force.log |
| git | HEAD=020640231ba2 origin=020640231ba2 tracked_mods=NONE | git rev-parse / ls-remote / diff --name-only |

## PROVE REFUTATION — concrete counterexample

Universal claim tested: every governing-equations artefact is still in Chapter 3.
Counterexample: fig:governing_equations is DEFINED in chapter_02_literature_review.tex:1122;
chapter_03_methodology.tex:33 only REFERENCES it. Formalised in
proofs/gov_move_retry_refutation_20261130.lean, theorem counterexample_refutes_ch3_confinement.
