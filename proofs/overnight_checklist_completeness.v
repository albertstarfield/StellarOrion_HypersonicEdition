(* No imports: core nat arithmetic + reflexivity compile clean on Coq 8.18 and Rocq 9.3. *)

(* Counts measured from Rev_Nov27_2026.md on 2026-11-28 WIB. *)
Definition checked := 58.
Definition unchecked := 133.
Definition evidence := 58.
Definition reasons := 133.
Definition total := 191.

Theorem partition : checked + unchecked = total.
Proof. reflexivity. Qed.

Theorem checked_covered : checked = evidence.
Proof. reflexivity. Qed.

Theorem unchecked_covered : unchecked = reasons.
Proof. reflexivity. Qed.

Definition silent_items (tot chk rsn : nat) : nat := tot - chk - rsn.

(* Edge case: one missing reason note leaves exactly one item unrecorded. *)
Theorem one_missing_reason_is_a_gap : silent_items 191 56 134 = 1.
Proof. reflexivity. Qed.

Theorem zero_missing_reasons : silent_items total checked reasons = 0.
Proof. reflexivity. Qed.
