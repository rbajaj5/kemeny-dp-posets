import Basis

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
open SFT.Mathematics.DiscreteObjects

namespace KemenyAudit

/-! The product chooses one positive ballot literal from each pair.
We use the constructors of Mem and Pairwise directly, so that even
canonical ordering and inclusion are checked without axioms. -/

private theorem singleton_eq {α : Type} {a b : α} (h : a ∈ [b]) : a = b := by
  cases h with
  | head => rfl
  | tail _ h => cases h

private theorem snoc_length (c : Clause) (l : Literal) :
    (c ++ [l]).length = c.length + 1 := by
  induction c with
  | nil => rfl
  | cons _ _ ih => exact congrArg Nat.succ ih

private theorem snoc_cancel {c d : Clause} {x y : Literal}
    (h : c ++ [x] = d ++ [y]) : c = d := by
  induction c generalizing d with
  | nil =>
    cases d with
    | nil => rfl
    | cons _ d =>
      have e : [] = d ++ [y] := (List.cons.inj h).2
      cases d <;> contradiction
  | cons a c ih =>
    cases d with
    | nil =>
      have e : c ++ [x] = [] := (List.cons.inj h).2
      cases c <;> contradiction
    | cons b d =>
      obtain ⟨rfl, he⟩ := List.cons.inj h
      exact congrArg (List.cons a) (ih he)

private abbrev children (i : Nat) (cs : List Clause) :=
  cs.flatMap fun c => [c ++ [A i], c ++ [B i]]

private theorem length_double (i : Nat) (cs : List Clause) :
    (children i cs).length = cs.length * 2 := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    change (children i cs).length + 2 = cs.length.succ * 2
    rw [ih, Nat.succ_mul]

theorem cube_length (i : Nat) : (cube i).length = 2^i := by
  induction i with
  | zero => rfl
  | succ i ih =>
    change (children i (cube i)).length = 2^(i+1)
    rw [length_double, ih, Nat.pow_succ]

private theorem parent_of {i : Nat} {d : Clause} {cs : List Clause} (h : d ∈ children i cs) :
    ∃ c ∈ cs, ∃ l, (l = A i ∨ l = B i) ∧ d = c ++ [l] := by
  induction cs with
  | nil => cases h
  | cons c cs ih =>
    change d ∈ (c ++ [A i]) :: (c ++ [B i]) :: children i cs at h
    cases h with
    | head => exact ⟨c, .head _, A i, .inl rfl, rfl⟩
    | tail _ ht =>
      cases ht with
      | head => exact ⟨c, .head _, B i, .inr rfl, rfl⟩
      | tail _ hh =>
        obtain ⟨u, hu, he⟩ := ih hh
        exact ⟨u, .tail _ hu, he⟩

private theorem children_of {i : Nat} {c : Clause} {cs : List Clause} (hc : c ∈ cs) :
    c ++ [A i] ∈ children i cs ∧ c ++ [B i] ∈ children i cs := by
  induction hc with
  | head => exact ⟨.head _, .tail _ (.head _)⟩
  | tail _ _ ih => exact ⟨.tail _ (.tail _ ih.1), .tail _ (.tail _ ih.2)⟩

private theorem cube_step {i : Nat} {d : Clause} (h : d ∈ cube (i+1)) :
    ∃ c ∈ cube i, ∃ l, (l = A i ∨ l = B i) ∧ d = c ++ [l] :=
  parent_of (i := i) (cs := cube i) h

theorem cube_width (i : Nat) : ∀ c ∈ cube i, c.length = i := by
  induction i with
  | zero =>
    intro c hc
    obtain rfl : c = [] := singleton_eq hc
    rfl
  | succ i ih =>
    intro d hd
    obtain ⟨c, hc, l, _, rfl⟩ := cube_step hd
    rw [snoc_length, ih c hc]

private theorem slot {i : Nat} {l : Literal} (h : l = A i ∨ l = B i) :
    X i ≤ l.1 ∧ l.1 < X (i+1) := by
  rcases h with rfl | rfl
  · exact ⟨.step (.step .refl), Nat.le.step .refl⟩
  · exact ⟨.step (.step (.step .refl)), Nat.le.refl⟩

theorem cube_lt (i : Nat) : ∀ c ∈ cube i, ∀ l ∈ c, l.1 < X i := by
  induction i with
  | zero =>
    intro c hc
    obtain rfl : c = [] := singleton_eq hc
    intro x hx
    cases hx
  | succ i ih =>
    intro d hd
    obtain ⟨c, hc, l, hl, rfl⟩ := cube_step hd
    intro x hx
    rcases memAppendOr c [l] x hx with h | h
    · exact Nat.lt_trans (Nat.lt_of_lt_of_le (ih c hc x h) (slot hl).1) (slot hl).2
    · obtain rfl := singleton_eq h
      exact (slot hl).2

private theorem snoc_sorted {c : Clause} (h : c.Pairwise (fun a b => a.1 < b.1))
    (l : Literal) (hl : ∀ x ∈ c, x.1 < l.1) :
    (c ++ [l]).Pairwise (fun a b => a.1 < b.1) := by
  induction h with
  | nil => exact .cons (fun _ h => nomatch h) .nil
  | @cons a t ha _ ih =>
    apply List.Pairwise.cons
    · intro b hb
      rcases memAppendOr t [l] b hb with h | h
      · exact ha b h
      · obtain rfl := singleton_eq h
        exact hl a (.head _)
    · exact ih (fun x hx => hl x (.tail _ hx))

/-- Every clause is in canonical increasing order of variable identifiers. -/
theorem cube_sorted (i : Nat) :
    ∀ c ∈ cube i, c.Pairwise (fun a b => a.1 < b.1) := by
  induction i with
  | zero =>
    intro c hc
    obtain rfl : c = [] := singleton_eq hc
    exact .nil
  | succ i ih =>
    intro d hd
    obtain ⟨c, hc, l, hl, rfl⟩ := cube_step hd
    exact snoc_sorted (ih c hc) l
      (fun x hx => Nat.lt_of_lt_of_le (cube_lt i c hc x hx) (slot hl).1)

private theorem unique_children (i : Nat) {cs : List Clause} (h : cs.Nodup) :
    (children i cs).Nodup := by
  induction h with
  | nil => exact .nil
  | @cons c t hc _ ih =>
    have fresh (l : Literal) (d : Clause) (hd : d ∈ children i t) : c ++ [l] ≠ d := by
      obtain ⟨p, hp, _, _, rfl⟩ := parent_of hd
      exact fun he => hc p hp (snoc_cancel he)
    change ((c ++ [A i]) :: (c ++ [B i]) :: children i t).Nodup
    apply List.Pairwise.cons
    · intro d hd
      cases hd with
      | head =>
        intro eq
        have h := congrArg Prod.fst (List.cons.inj (List.append_cancel_left eq)).1
        exact (Nat.ne_of_lt (Nat.lt_succ_self (4*i+3))) h
      | tail _ hd => exact fresh _ d hd
    · exact .cons (fresh _) ih

/-- Different parents have disjoint children by cancelling the final slot.
    The two children of one parent have different final literals. -/
theorem cube_nodup (i : Nat) : (cube i).Nodup := by
  induction i with
  | zero => exact .cons (fun _ h => nomatch h) .nil
  | succ i ih => exact unique_children i ih

/-- Even forgetting literal order, no two distinct product clauses subsume one another. -/
theorem cube_antichain (i : Nat) {c d : Clause} (hc : c ∈ cube i) (hd : d ∈ cube i)
    (h : c ⊆ d) : c = d := by
  induction i generalizing c d with
  | zero =>
    have ec : c = [] := singleton_eq hc
    have ed : d = [] := singleton_eq hd
    exact ec.trans ed.symm
  | succ i ih =>
    obtain ⟨u, hu, x, hx, rfl⟩ := cube_step hc
    obtain ⟨v, hv, y, _, rfl⟩ := cube_step hd
    have lx := (slot hx).1
    have eq : x = y := by
      have hmem : x ∈ u ++ [x] := List.mem_append_right _ List.mem_cons_self
      rcases memAppendOr v [y] x (h hmem) with h' | h'
      · exact False.elim ((Nat.not_le_of_gt (cube_lt i v hv x h')) lx)
      · exact singleton_eq h'
    subst y
    have incl : u ⊆ v := by
      intro z hz
      rcases memAppendOr v [x] z (h (List.mem_append_left [x] hz)) with hz' | hz'
      · exact hz'
      · obtain rfl := singleton_eq hz'
        exact False.elim ((Nat.not_le_of_gt (cube_lt i u hu _ hz)) lx)
    rw [ih hu hv incl]

private theorem holds_snoc (a : Assignment) (c : Clause) (l : Literal) :
    ClauseHolds a (c ++ [l]) ↔ ClauseHolds a c ∨ Holds a l := by
  constructor
  · rintro ⟨x, hx, h⟩
    rcases memAppendOr c [l] x ((hasIff _ _).mp hx) with h' | h'
    · exact .inl ⟨x, (hasIff _ _).mpr h', h⟩
    · obtain rfl := singleton_eq h'
      exact .inr h
  · rintro (⟨x, hx, h⟩ | h)
    · exact ⟨x, (hasIff _ _).mpr (List.mem_append_left _ ((hasIff _ _).mp hx)), h⟩
    · exact ⟨l, (hasIff _ _).mpr (List.mem_append_right _ List.mem_cons_self), h⟩

private theorem sat_step (a : Assignment) (i : Nat) :
    satAll a (cube (i+1)) ↔ satAll a (cube i) ∨ (Holds a (A i) ∧ Holds a (B i)) := by
  constructor
  · intro h
    have prev (l : Literal) (hl : l = A i ∨ l = B i) (hn : ¬ Holds a l) :
        satAll a (cube i) := by
      intro c hc
      apply ((holds_snoc a c l).mp (h _ ?_)).resolve_right hn
      rcases hl with rfl | rfl
      · exact (children_of (i := i) hc).1
      · exact (children_of (i := i) hc).2
    by_cases ha : satLitB a (A i) = true
    · by_cases hb : satLitB a (B i) = true
      · exact .inr ⟨(satLitB_iff _ _).mp ha, (satLitB_iff _ _).mp hb⟩
      · exact .inl (prev _ (.inr rfl) fun h' => hb ((satLitB_iff _ _).mpr h'))
    · exact .inl (prev _ (.inl rfl) fun h' => ha ((satLitB_iff _ _).mpr h'))
  · intro h d hd
    obtain ⟨c, hc, l, hl, rfl⟩ := cube_step hd
    apply (holds_snoc a c l).mpr
    rcases h with h' | ⟨ha, hb⟩
    · exact .inl (h' c hc)
    · right
      rcases hl with rfl | rfl
      · exact ha
      · exact hb

/-- In the released satisfaction predicate, the projected formula is true
    exactly when both ballots reverse some common adjacent pair. -/
theorem cube_semantics (i : Nat) (a : Assignment) :
    satAll a (cube i) ↔ ∃ j < i, Holds a (A j) ∧ Holds a (B j) := by
  induction i with
  | zero =>
    constructor
    · intro h
      exact False.elim (clauseHolds_nil a (h [] List.mem_cons_self))
    · rintro ⟨j, hj, _⟩
      exact False.elim (Nat.not_lt_zero j hj)
  | succ i ih =>
    refine (sat_step a i).trans ?_
    constructor
    · rintro (hprev | h)
      · obtain ⟨j, hj, h⟩ := ih.mp hprev
        exact ⟨j, Nat.lt_succ_of_lt hj, h⟩
      · exact ⟨i, Nat.lt_succ_self i, h⟩
    · rintro ⟨j, hj, h⟩
      rcases Nat.lt_succ_iff_lt_or_eq.mp hj with h' | rfl
      · exact .inl (ih.mpr ⟨j, h', h⟩)
      · exact .inr h

end KemenyAudit
