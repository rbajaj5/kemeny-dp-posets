import Basis

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
open SFT.Mathematics.DiscreteObjects

namespace KemenyAudit

/-! The product chooses one positive ballot literal from each pair. -/

private theorem length_double (cs : List Clause) (a b : Literal) :
    (cs.flatMap fun c => [c ++ [a], c ++ [b]]).length = cs.length * 2 := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [List.flatMap_cons, List.length_append, ih]
    change 2 + cs.length * 2 = cs.length.succ * 2
    rw [Nat.succ_mul]
    exact Nat.add_comm 2 _

theorem cube_length (i : Nat) : (cube i).length = 2^i := by
  induction i with
  | zero => rfl
  | succ i ih => rw [cube, length_double, ih, Nat.pow_succ]

private theorem cube_step {i : Nat} {d : Clause} (h : d ∈ cube (i+1)) :
    ∃ c ∈ cube i, ∃ l, (l = A i ∨ l = B i) ∧ d = c ++ [l] := by
  rw [cube] at h
  obtain ⟨c, hc, hd⟩ := List.mem_flatMap.mp h
  rcases List.mem_cons.mp hd with ha | hb
  · exact ⟨c, hc, A i, Or.inl rfl, ha⟩
  · exact ⟨c, hc, B i, Or.inr rfl, List.mem_singleton.mp hb⟩

theorem cube_width (i : Nat) : ∀ c ∈ cube i, c.length = i := by
  induction i with
  | zero => simp [cube]
  | succ i ih =>
    intro d hd
    obtain ⟨c, hc, l, _, rfl⟩ := cube_step hd
    rw [List.length_append, ih c hc]
    rfl

theorem cube_lt (i : Nat) : ∀ c ∈ cube i, ∀ l ∈ c, l.1 < X i := by
  induction i with
  | zero => simp [cube]
  | succ i ih =>
    intro d hd
    obtain ⟨c, hc, l, hl, rfl⟩ := cube_step hd
    intro x hx
    rcases List.mem_append.mp hx with h | h
    · have := ih c hc x h
      unfold X at *
      omega
    · obtain rfl := List.mem_singleton.mp h
      rcases hl with rfl | rfl <;> simp [A, B, X] <;> omega

/-- Every clause is in canonical increasing order of variable identifiers. -/
theorem cube_sorted (i : Nat) :
    ∀ c ∈ cube i, c.Pairwise (fun a b => a.1 < b.1) := by
  induction i with
  | zero => simp [cube]
  | succ i ih =>
    intro d hd
    obtain ⟨c, hc, l, hl, rfl⟩ := cube_step hd
    apply List.pairwise_append.mpr
    refine ⟨ih c hc, List.pairwise_singleton _ _, ?_⟩
    intro x hx y hy
    obtain rfl := List.mem_singleton.mp hy
    have := cube_lt i c hc x hx
    unfold X at this
    rcases hl with rfl | rfl <;> simp [A, B] <;> omega

/-- Different parents have disjoint children by cancelling the final slot.
    The two children of one parent have different final literals. -/
theorem cube_nodup (i : Nat) : (cube i).Nodup := by
  induction i with
  | zero => exact List.pairwise_singleton _ _
  | succ i ih =>
    rw [cube]
    apply List.pairwise_flatMap.mpr
    constructor
    · intro c _
      apply List.pairwise_pair.mpr
      intro eq
      have h := congrArg Prod.fst (List.cons.inj (List.append_cancel_left eq)).1
      simp [A, B] at h
    · apply List.Pairwise.imp _ ih
      intro a b h x hx y hy heq
      simp only [List.mem_cons, List.not_mem_nil, or_false] at hx hy
      rcases hx with rfl | rfl <;> rcases hy with rfl | rfl <;>
        exact h (List.append_inj_left' heq rfl)

/-- Even forgetting literal order, no two distinct product clauses subsume one another. -/
theorem cube_antichain (i : Nat) {c d : Clause} (hc : c ∈ cube i) (hd : d ∈ cube i)
    (h : c ⊆ d) : c = d := by
  induction i generalizing c d with
  | zero =>
    simp [cube] at hc hd
    exact hc.trans hd.symm
  | succ i ih =>
    obtain ⟨u, hu, x, hx, rfl⟩ := cube_step hc
    obtain ⟨v, hv, y, _, rfl⟩ := cube_step hd
    have lx : X i ≤ x.1 := by
      rcases hx with rfl | rfl <;> simp [A, B, X] <;> omega
    have eq : x = y := by
      have hmem : x ∈ u ++ [x] := List.mem_append_right _ List.mem_cons_self
      rcases List.mem_append.mp (h hmem) with h' | h'
      · exact False.elim ((Nat.not_le_of_gt (cube_lt i v hv x h')) lx)
      · exact List.mem_singleton.mp h'
    subst y
    have incl : u ⊆ v := by
      intro z hz
      rcases List.mem_append.mp (h (List.mem_append_left [x] hz)) with hz' | hz'
      · exact hz'
      · obtain rfl := List.mem_singleton.mp hz'
        exact False.elim ((Nat.not_le_of_gt (cube_lt i u hu _ hz)) lx)
    rw [ih hu hv incl]

private theorem holds_snoc (a : Assignment) (c : Clause) (l : Literal) :
    ClauseHolds a (c ++ [l]) ↔ ClauseHolds a c ∨ Holds a l := by
  constructor
  · rintro ⟨x, hx, h⟩
    rcases List.mem_append.mp ((hasIff _ _).mp hx) with h' | h'
    · exact .inl ⟨x, (hasIff _ _).mpr h', h⟩
    · obtain rfl := List.mem_singleton.mp h'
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
      rw [cube]
      refine List.mem_flatMap.mpr ⟨c, hc, ?_⟩
      rcases hl with rfl | rfl
      · exact List.mem_cons_self
      · exact List.mem_cons_of_mem _ List.mem_cons_self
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
    rw [sat_step, ih]
    constructor
    · rintro (⟨j, hj, h⟩ | h)
      · exact ⟨j, Nat.lt_succ_of_lt hj, h⟩
      · exact ⟨i, Nat.lt_succ_self i, h⟩
    · rintro ⟨j, hj, h⟩
      rcases Nat.lt_succ_iff_lt_or_eq.mp hj with h' | rfl
      · exact .inl ⟨j, h', h⟩
      · exact .inr h

end KemenyAudit
