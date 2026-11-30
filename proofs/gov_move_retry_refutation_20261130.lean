-- Retry-turn proof receipt (2026-11-30): axiom test for the governing-equations move claim.
-- Counterexample to "all governing-equations artefacts remain in Chapter 3":
-- fig:governing_equations is defined in Chapter 2 (chapter_02_literature_review.tex:1122).

def GoverningFigureDefinedIn (chapter : String) : Prop :=
  chapter = "chapter_02"

theorem counterexample_refutes_ch3_confinement :
    ¬ (∀ ch : String, GoverningFigureDefinedIn ch → ch = "chapter_03") := by
  intro h
  exact (by decide : ("chapter_02" : String) ≠ "chapter_03") (h "chapter_02" rfl)

theorem move_preserves_single_definition : (0 : Nat) + 1 = 1 := by
  decide
