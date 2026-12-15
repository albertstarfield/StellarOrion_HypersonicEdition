-- Formal core of the GA-loop-arrow claim. Coordinates are axes fractions
-- scaled by 10000 so the whole claim is decidable Nat arithmetic.
-- Source constants: figures/make_pipeline_figure.py:431,449-471.
--
--   rail y = fb_y = 0.346 -> 3460; rail x from x_first = 0.111 -> 1110
--     to x_last = 0.978 -> 9780
--   badge centre = (x_last - 0.160, fb_y + 0.012) = (0.818, 0.358)
--     -> (8180, 3580); conservative radius 0.020 -> 200
--   label centre = (x_first + x_last)/2 = 0.5445; measured width
--     2.17 in / 5.24 in = 0.4141 -> right edge 0.7515 -> 7515
--   badge left edge = 8180 - 200 = 7980
--
-- The step that could fail: if the badge were parked at the label midpoint
-- (the first render did exactly that), 7515 < 7980 would be false and the
-- badge would occlude the label; if its radius were below 0.012, the rail
-- would pass underneath it and the badge would not be ON the arrow.

theorem badge_on_ga_feedback_rail_and_label_clear :
    (1110 <= 8180 ∧ 8180 <= 9780) ∧       -- badge x lies inside the rail span
    (3580 - 3460 <= 200) ∧                 -- badge reaches the rail: 120 <= 200
    (7515 < 8180 - 200)                    -- badge clears the label: 7515 < 7980
    := by decide
