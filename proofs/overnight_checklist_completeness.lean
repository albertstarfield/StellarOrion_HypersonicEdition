import Std

-- Counts measured from Rev_Nov27_2026.md on 2026-11-28 WIB.
namespace OvernightAudit

def checked : Nat := 58
def unchecked : Nat := 133
def evidence : Nat := 58
def reasons : Nat := 133
def total : Nat := 191

theorem partition : checked + unchecked = total := by decide
theorem checked_covered : checked = evidence := by decide
theorem unchecked_covered : unchecked = reasons := by decide
theorem no_silent_item : checked + unchecked = total ∧ unchecked = reasons := by decide

-- Edge case: drop one reason note and exactly one item becomes unrecorded.
def silent_items (tot chk rsn : Nat) : Nat := tot - chk - rsn
theorem one_missing_reason_is_a_gap : silent_items 191 56 134 = 1 := by decide
theorem zero_missing_reasons : silent_items total checked reasons = 0 := by decide

end OvernightAudit
