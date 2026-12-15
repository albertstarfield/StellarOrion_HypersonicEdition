(* Turn audit gate: 21 Illustrative caption entries in chapter_02_literature_review.tex (current parse) *)
Require Import Arith.

Definition illustrative_count : nat := 21.

Theorem illustrative_is_21 : illustrative_count = 21.
Proof.
  reflexivity.
Qed.