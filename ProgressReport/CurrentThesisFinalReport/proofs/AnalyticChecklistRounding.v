From Stdlib Require Import QArith.

Local Open Scope Q_scope.

Definition pct (a b : Q) : Q := (100 * (a / b - 1))%Q.

Definition q_sg : Q := (253620703125 # 10000000000)%Q.
Definition q_flight : Q := (359 # 25)%Q.
Definition heat : Q := (3443397216796875 # 10000000000000)%Q.
Definition heat_flight : Q := (9753 # 50)%Q.
Definition beta : Q := (3207831954956055 # 100000000000000)%Q.
Definition beta_flight : Q := (269 # 10)%Q.
Definition decel : Q := (14239157676696777 # 1000000000000000)%Q.
Definition decel_flight : Q := (197 # 10)%Q.
Definition beta_ratio : Q := (10984477122582204 # 10000000000000000)%Q.

Lemma flux_rounds_76_6 : (1531 # 20 <= pct q_sg q_flight < 1533 # 20)%Q.
Proof. unfold pct, q_sg, q_flight, Qle, Qlt. vm_compute. split; [discriminate | reflexivity]. Qed.

Lemma heat_rounds_76_5 : (153 # 2 <= pct heat heat_flight < 383 # 5)%Q.
Proof. unfold pct, heat, heat_flight, Qle, Qlt. vm_compute. split; [discriminate | reflexivity]. Qed.

Lemma beta_rounds_19_3 : (77 # 4 <= pct beta beta_flight < 387 # 20)%Q.
Proof. unfold pct, beta, beta_flight, Qle, Qlt. vm_compute. split; [discriminate | reflexivity]. Qed.

Lemma decel_rounds_minus_27_7 : (-111 # 4 <= pct decel decel_flight < -553 # 20)%Q.
Proof. unfold pct, decel, decel_flight, Qle, Qlt. vm_compute. split; [discriminate | reflexivity]. Qed.

Lemma beta_ratio_rounds_9_84 : (9835 # 1000 <= pct beta_ratio 1 < 9845 # 1000)%Q.
Proof. unfold pct, beta_ratio, Qle, Qlt. vm_compute. split; [discriminate | reflexivity]. Qed.
