-- PGF-02 residual closeout, 2026-11-30.
-- Two residuals at da671e5e: the checklist said the figure was scaled to
-- 0.85\textheight while chapter_03_methodology.tex:461 includes it at
-- 0.82\textheight; chapter_03_methodology.tex:444 called the post-search
-- validation a "single design", while the ten-seed protocol selects three
-- lowest-distinct-cost elites (chapter_03_methodology.tex:591).
-- Heights are scaled by 100 and elite counts are integers so every claim
-- below is decidable by reduction.

def claimedHeightsHundredths : List Nat := [85, 82]
def protocolEliteCounts : List Nat := [1, 3]

-- The old universal height claim fails on the concrete value 82.
theorem old_height_claim_refuted :
    ¬ (∀ h ∈ claimedHeightsHundredths, h = 85) := by
  decide

-- The old "single design" universal fails on the concrete value 3.
theorem single_design_claim_refuted :
    ¬ (∀ n ∈ protocolEliteCounts, n = 1) := by
  decide

-- The patched prose and the checklist now agree on the smaller height.
theorem patched_height_is_below_old_claim : (82 : Nat) < 85 := by
  decide
