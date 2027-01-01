import Basis

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
  SFT.Mathematics.DiscreteObjects

namespace KemenyAudit

/-- The released filter leaves any prefix avoiding the pivot intact. -/
theorem dropRight (v : Nat) (c d : Clause) (h : ∀ l ∈ c, l.1 ≠ v) :
    dropLit v (c ++ d) = c ++ dropLit v d := by
  induction c with
  | nil => rfl
  | cons x xs ih =>
    have hx := Nat.eqBNe x.1 v (h x (.head _))
    have ht := ih (fun l hl => h l (.tail _ hl))
    unfold dropLit at ht ⊢
    rw [List.cons_append, List.cons_append, listFilter, hx, ht]
    rfl

private theorem filter_eq {α : Type} (f : α → Bool) (cs : List α) :
    listFilter f cs = cs.filter f := by
  induction cs with
  | nil => rfl
  | cons c cs ih => rw [listFilter, List.filter_cons, ih]

private theorem join_filter (test : Clause → Bool) (f : Clause → List Clause)
    (cs : List Clause) :
    joinB (fun c => if test c then f c else []) cs =
      (cs.filter test).flatMap f := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [joinB, ih, List.filter_cons]
    cases test c <;> simp

/-- Only the pivot's opposite sign disqualifies a parent in PolySatElim. -/
private def parent (v : Nat) (s : Bool) (c : Clause) : Bool :=
  has c (v, s) = true && has c (v, !s) = false

/-- Re-express the released list operations with standard list combinators.
The product preserves the two parent orders and all multiplicities. -/
private theorem elim_partition (v : Nat) (cs : List Clause) :
    elimVar v cs =
      cs.filter (noVLits v) ++ (cs.filter (parent v true)).flatMap fun c =>
        (cs.filter (parent v false)).map fun d => dropLit v c ++ dropLit v d := by
  unfold elimVar resolvents
  rw [filter_eq]
  change _ ++ joinB (fun c => if parent v true c then
      (listFilter (parent v false) cs).map (fun d => dropLit v c ++ dropLit v d)
      else []) cs = _
  rw [filter_eq]
  exact congrArg (_ ++ ·) (join_filter (parent v true)
    (fun c => (cs.filter (parent v false)).map fun d => dropLit v c ++ dropLit v d) cs)

private theorem unused_filters (v : Nat) (cs : List Clause) (h : Fresh v cs) :
    cs.filter (noVLits v) = cs ∧ ∀ s, cs.filter (parent v s) = [] := by
  refine ⟨List.filter_eq_self.mpr (fun c hc => noVLits_false v c (h c hc)), ?_⟩
  intro s
  apply List.filter_eq_nil_iff.mpr
  intro c hc ht
  have hp := (Bool.and_eq_true_iff.mp ht).1
  exact h c hc (v, s) ((hasIff c _).mp (of_decide_eq_true hp)) rfl

private theorem signed_filters (v : Nat) (s : Bool) (cs : List Clause)
    (h : ∀ c ∈ cs, (v, s) ∈ c ∧ (v, !s) ∉ c) :
    cs.filter (noVLits v) = [] ∧ cs.filter (parent v s) = cs ∧
      cs.filter (parent v (!s)) = [] := by
  refine ⟨List.filter_eq_nil_iff.mpr ?_, List.filter_eq_self.mpr ?_,
    List.filter_eq_nil_iff.mpr ?_⟩
  · intro c hc ht
    exact noVLits_elim v c ht _ (h c hc).1 rfl
  · intro c hc
    have hp := (hasIff c _).mpr (h c hc).1
    have hn := boolEqFalseOfNeTrue _ (fun he => (h c hc).2 ((hasIff c _).mp he))
    simp [parent, hp, hn]
  · intro c hc ht
    exact (h c hc).2 ((hasIff c _).mp (of_decide_eq_true (Bool.and_eq_true_iff.mp ht).1))

theorem skipPivot (v : Nat) (cs : List Clause) (h : Fresh v cs) : elimVar v cs = cs := by
  obtain ⟨hk, hr⟩ := unused_filters v cs h
  rw [elim_partition, hk, hr true, List.flatMap_nil, List.append_nil]

/-- One round where all negative parents are fresh tails prefixed by ¬v.
The positive parents may precede or follow the untouched blocks. -/
theorem pivot (v : Nat) (p q a b ns : List Clause)
    (hp : Positive v p) (hq : Positive v q)
    (ha : Fresh v a) (hb : Fresh v b) (hn : Fresh v ns) :
    elimVar v (p ++ a ++ ns.map (fun d => (v,false) :: d) ++ b ++ q) =
      (a ++ b) ++ (p ++ q).flatMap (fun c => ns.map (fun d => dropLit v c ++ d)) := by
  obtain ⟨ap, ax⟩ := unused_filters v a ha
  obtain ⟨bp, bx⟩ := unused_filters v b hb
  obtain ⟨pk, pp, pn⟩ := signed_filters v true p hp
  obtain ⟨qk, qp, qn⟩ := signed_filters v true q hq
  have neg : ∀ c ∈ ns.map (fun d => (v,false) :: d),
      (v,false) ∈ c ∧ (v,!false) ∉ c := by
    intro c hc
    obtain ⟨d, hd, rfl⟩ := List.mem_map.mp hc
    refine ⟨.head _, ?_⟩
    intro he
    cases he with
    | tail _ h => exact hn d hd _ h rfl
  obtain ⟨nk, nn, np⟩ := signed_filters v false _ neg
  have strip : ∀ d ∈ ns, dropLit v ((v,false) :: d) = d := by
    intro d hd
    have hd' := dropRight v d [] (hn d hd)
    rw [List.append_nil] at hd'
    have hdn : dropLit v d = d := by simpa [show dropLit v [] = [] from rfl] using hd'
    unfold dropLit at hdn ⊢
    simp [listFilter, Nat.eqBSelf, hdn]
  simp only [Bool.not_true, Bool.not_false] at pn qn np
  simp only [elim_partition, List.filter_append, ap, bp, ax, bx, pk, pp, pn, qk, qp, qn,
    nk, nn, np, List.nil_append, List.append_nil]
  congr 2
  funext c
  rw [List.map_map]
  apply List.map_congr_left
  intro d hd
  simp only [Function.comp_apply, strip d hd]

end KemenyAudit
