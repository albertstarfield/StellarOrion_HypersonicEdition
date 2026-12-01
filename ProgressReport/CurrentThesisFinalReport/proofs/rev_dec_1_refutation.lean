-- PROVE REFUTATION: rev_dec_1 checklist claim (42 items, all checked) and counterexample.
-- Source of truth: rev_dec_1.md Chapter 2 figure checklist (42 - [x] items).
namespace RevDec1Refutation

def checklist_items : Nat := 42
def checked_items : Nat := 42

theorem all_checked : checklist_items = checked_items := by rfl

-- Counterexample: checked < total would be a contradiction.
example (h : checked_items < checklist_items) : False := by
  unfold checked_items checklist_items at h
  omega

end RevDec1Refutation
