import Std

def pct (a b : Rat) : Rat := 100 * (a / b - 1)

-- Exact decimal readings from the Ada/SPARK FFI audit.
def q_sg : Rat := 253620703125 / 10000000000
def q_flight : Rat := 359 / 25
def heat : Rat := 3443397216796875 / 10000000000000
def heat_flight : Rat := 9753 / 50
def beta : Rat := 3207831954956055 / 100000000000000
def beta_flight : Rat := 269 / 10
def decel : Rat := 14239157676696777 / 1000000000000000
def decel_flight : Rat := 197 / 10
def beta_ratio : Rat := 10984477122582204 / 10000000000000000

theorem flux_rounds_76_6 : 1531 / 20 ≤ pct q_sg q_flight ∧ pct q_sg q_flight < 1533 / 20 := by
  native_decide

theorem heat_rounds_76_5 : 153 / 2 ≤ pct heat heat_flight ∧ pct heat heat_flight < 383 / 5 := by
  native_decide

theorem beta_rounds_19_3 : 77 / 4 ≤ pct beta beta_flight ∧ pct beta beta_flight < 387 / 20 := by
  native_decide

theorem decel_rounds_minus_27_7 : -111 / 4 ≤ pct decel decel_flight ∧ pct decel decel_flight < -553 / 20 := by
  native_decide

theorem beta_ratio_rounds_9_84 : 9835 / 1000 ≤ pct beta_ratio 1 ∧ pct beta_ratio 1 < 9845 / 1000 := by
  native_decide
