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

/- Direct induction on the released listFilter keeps all of these proofs
independent of extensionality principles for predicates and functions. -/
private theorem append_empty {α : Type} (xs : List α) : xs ++ [] = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [List.cons_append, ih]

private theorem filter_append (f : Clause → Bool) (cs ds : List Clause) :
    listFilter f (cs ++ ds) = listFilter f cs ++ listFilter f ds := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [List.cons_append, listFilter, listFilter, ih]
    cases f c <;> rfl

private theorem filter_all (f : Clause → Bool) (cs : List Clause)
    (h : ∀ c ∈ cs, f c = true) : listFilter f cs = cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [listFilter, h c (.head _), ih (fun d hd => h d (.tail _ hd))]
    rfl

private theorem filter_none (f : Clause → Bool) (cs : List Clause)
    (h : ∀ c ∈ cs, f c ≠ true) : listFilter f cs = [] := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [listFilter, ite_eq_right (h c (.head _)), ih (fun d hd => h d (.tail _ hd))]

private theorem join_filter (test : Clause → Bool) (f : Clause → List Clause)
    (cs : List Clause) :
    joinB (fun c => if test c then f c else []) cs =
      (listFilter test cs).flatMap f := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [joinB, ih, listFilter]
    cases test c <;> rfl

/-- Only the pivot's opposite sign disqualifies a parent in PolySatElim. -/
private def parent (v : Nat) (s : Bool) (c : Clause) : Bool :=
  has c (v, s) = true && has c (v, !s) = false

/-- Partition the released sweep without changing order or multiplicity. -/
private theorem elim_partition (v : Nat) (cs : List Clause) :
    elimVar v cs =
      listFilter (noVLits v) cs ++ (listFilter (parent v true) cs).flatMap fun c =>
        (listFilter (parent v false) cs).map fun d => dropLit v c ++ dropLit v d := by
  exact congrArg (listFilter (noVLits v) cs ++ ·) (join_filter (parent v true)
    (fun c => (listFilter (parent v false) cs).map fun d => dropLit v c ++ dropLit v d) cs)

private theorem parent_mem (v : Nat) (s : Bool) (c : Clause)
    (h : parent v s c = true) : (v,s) ∈ c := by
  apply (hasIff c _).mp
  unfold parent at h
  cases he : has c (v,s) with
  | true => rfl
  | false =>
    rw [he] at h
    cases h

private theorem unused_filters (v : Nat) (cs : List Clause) (h : Fresh v cs) :
    listFilter (noVLits v) cs = cs ∧ ∀ s, listFilter (parent v s) cs = [] := by
  refine ⟨filter_all _ _ (fun c hc => noVLits_false v c (h c hc)), ?_⟩
  intro s
  exact filter_none _ _ (fun c hc ht => h c hc _ (parent_mem v s c ht) rfl)

private theorem signed_filters (v : Nat) (s : Bool) (cs : List Clause)
    (h : ∀ c ∈ cs, (v, s) ∈ c ∧ (v, !s) ∉ c) :
    listFilter (noVLits v) cs = [] ∧ listFilter (parent v s) cs = cs ∧
      listFilter (parent v (!s)) cs = [] := by
  refine ⟨filter_none _ _ ?_, filter_all _ _ ?_, filter_none _ _ ?_⟩
  · intro c hc ht
    exact noVLits_elim v c ht _ (h c hc).1 rfl
  · intro c hc
    have hp := (hasIff c _).mpr (h c hc).1
    have hn := boolEqFalseOfNeTrue _ (fun he => (h c hc).2 ((hasIff c _).mp he))
    unfold parent
    rw [hp, hn]
    rfl
  · intro c hc ht
    exact (h c hc).2 (parent_mem _ _ _ ht)

theorem skipPivot (v : Nat) (cs : List Clause) (h : Fresh v cs) : elimVar v cs = cs := by
  obtain ⟨hk, hr⟩ := unused_filters v cs h
  rw [elim_partition, hk, hr true]
  exact append_empty _

private theorem negative_parents (v : Nat) (ns : List Clause) (hn : Fresh v ns) :
    ∀ c ∈ ns.map (fun d => (v,false) :: d), (v,false) ∈ c ∧ (v,!false) ∉ c := by
  induction ns with
  | nil => intro c hc; cases hc
  | cons d ds ih =>
    intro c hc
    rw [List.map_cons] at hc
    cases hc with
    | head =>
      refine ⟨.head _, ?_⟩
      intro he
      cases he with
      | tail _ h => exact hn d (.head _) _ h rfl
    | tail _ h => exact ih (fun e he => hn e (.tail _ he)) _ h

private theorem strip (v : Nat) (d : Clause) (h : ∀ l ∈ d, l.1 ≠ v) :
    dropLit v ((v,false) :: d) = d := by
  have hd := dropRight v d [] h
  rw [append_empty, show dropLit v [] = [] from rfl, append_empty] at hd
  unfold dropLit at hd ⊢
  rw [listFilter, hd, Nat.eqBSelf]
  rfl

private theorem strip_map (v : Nat) (ns : List Clause) (hn : Fresh v ns) (c : Clause) :
    (ns.map (fun d => (v,false) :: d)).map (fun d => dropLit v c ++ dropLit v d) =
      ns.map (fun d => dropLit v c ++ d) := by
  induction ns with
  | nil => rfl
  | cons d ds ih =>
    rw [List.map_cons, List.map_cons, List.map_cons,
      strip v d (hn d (.head _)), ih (fun e he => hn e (.tail _ he))]

private theorem strip_product (v : Nat) (ns : List Clause) (hn : Fresh v ns) (ps : List Clause) :
    (ps.flatMap fun c =>
      (ns.map (fun d => (v,false) :: d)).map (fun d => dropLit v c ++ dropLit v d)) =
      ps.flatMap fun c => ns.map fun d => dropLit v c ++ d := by
  induction ps with
  | nil => rfl
  | cons c cs ih =>
    have app_eq {x y a b : List Clause} (h : x = y) (g : a = b) : x ++ a = y ++ b := by
      rw [h, g]
    exact app_eq (strip_map v ns hn c) ih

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
  obtain ⟨nk, nn, np⟩ := signed_filters v false _ (negative_parents v ns hn)
  rw [Bool.not_true] at pn qn
  rw [Bool.not_false] at np
  let all := p ++ a ++ ns.map (fun d => (v,false) :: d) ++ b ++ q
  have keep : listFilter (noVLits v) all = a ++ b := by
    conv => lhs; simp only [all, filter_append, ap, bp, pk, qk, nk, List.nil_append, append_empty]
  have pos : listFilter (parent v true) all = p ++ q := by
    conv => lhs; simp only [all, filter_append, ax, bx, pp, qp, np, append_empty]
  have neg : listFilter (parent v false) all = ns.map (fun d => (v,false) :: d) := by
    conv => lhs; simp only [all, filter_append, ax, bx, pn, qn, nn, List.nil_append, append_empty]
  rw [elim_partition, keep, pos, neg]
  exact congrArg ((a ++ b) ++ ·) (strip_product v ns hn (p ++ q))

end KemenyAudit
