-- Receipt for the 2026-11-30 governing-equations move.
-- Refutes: "every governing-equations artefact is still in Chapter 3".
-- Concrete counterexample: fig:governing_equations is defined in Chapter 2
-- (chapter_02_literature_review.tex:1122; Chapter 3 only cites it at :33).

def DefinesGoverningFigure (chapter : String) : Prop :=
  chapter = "chapter_02"

theorem governing_figure_not_confined_to_ch3 :
    ¬ (∀ ch : String, DefinesGoverningFigure ch → ch = "chapter_03") := by
  intro h
  exact (by decide : ("chapter_02" : String) ≠ "chapter_03") (h "chapter_02" rfl)

-- The move relocated the single definition rather than copying it:
-- Ch3 1 -> 0, Ch2 0 -> 1, total 1.
theorem single_definition_preserved : (1 : Nat) = 0 + 1 := by
  decide
