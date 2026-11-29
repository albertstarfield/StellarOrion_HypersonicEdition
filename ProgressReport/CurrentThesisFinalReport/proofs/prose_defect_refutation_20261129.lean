-- Scope: this file proves the BOOLEAN MODEL of this turn's refutation claim.
-- Source-level facts (0 residual defect tokens, 0 duplicate labels, 0 undefined
-- refs, 0 overlong captions, 0 build warnings) rest on the greps/build in
-- ~/.hermes/logs/audit/latex_prose_defects_fix_20261129_{rescan,build}.log
-- and on report_warnings.py; prover credit alone proves none of those facts.

-- A defect census is a list of per-class occurrence counts.
def NoResidual (cs : List Nat) : Bool := cs.all (fun n => n == 0)

-- The measured census this turn (residual tokens, duplicate labels,
-- undefined refs, overlong captions, warning classes) is all zero.
theorem measured_census_clean : NoResidual [0, 0, 0, 0, 0] = true := by
  decide

-- Any single surviving defect in any class refutes the universal claim.
theorem survivor_refutes (cs : List Nat) (n : Nat) (hn : n ≠ 0) :
    NoResidual (cs ++ [n]) = false := by
  induction cs with
  | nil => simp [NoResidual, hn]
  | cons c cs ih =>
      by_cases hc : c == 0
      · simpa [NoResidual, hc] using ih
      · simp [NoResidual, hc]
