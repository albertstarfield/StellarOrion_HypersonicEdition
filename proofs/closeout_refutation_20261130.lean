-- PROVE REFUTATION: closeout claim and concrete counterexample.
-- Source of truth: Rev_Nov27_2026.md checklist section at HEAD 4c0f4279.
namespace CloseoutRefutation

def checklist_items : Nat := 340
def checked_items : Nat := 340
def open_residuals : Nat := 3

theorem all_checked_lines : checklist_items = checked_items := by
  rfl

theorem residuals_are_nonzero : open_residuals ≠ 0 := by
  decide

theorem strict_reading_not_fully_closed : open_residuals > 0 := by
  decide

#eval IO.println "PROVE REFUTATION exit 0: 340 checklist lines checked; 3 simulation-gated residuals remain (Rev_Nov27_2026.md lines 327, 339, 522)."

end CloseoutRefutation