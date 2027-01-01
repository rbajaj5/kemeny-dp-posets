import Basis

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
namespace KemenyAudit

/- Convert the range-based generator from the executable examples into the
   recursive form used in the proof, without reordering any literals. -/
private def chainAt (k i : Nat) : Clause :=
  (if i == 0 then [] else [(X i - 3, false)]) ++ [(X i, true)] ++
    (if i + 1 == k then [] else [(X i + 1, true)])

private def linksAt (i : Nat) : List Clause :=
  [[(X i, false), (X i + 2, true)], [(X i, false), (X i + 3, true)]]

private theorem same_id (i : Nat) : (i == i) = true := by
  induction i with
  | zero => rfl
  | succ _ ih => exact ih

private theorem diff_id {a b : Nat} (h : a ≠ b) : (a == b) = false := by
  cases he : (a == b) with
  | false => rfl
  | true => exact False.elim (h (Nat.eq_of_beq_eq_true he))

private theorem tail_row (i n : Nat) :
    chainAt (i+1+n+1) (i+1) = (Y i,false) :: row (i+1) n := by
  unfold chainAt
  cases n with
  | zero =>
    rw [Nat.add_zero, same_id]
    rfl
  | succ n =>
    have lt : i+1+1 < i+1+(n+1)+1 :=
      Nat.succ_lt_succ (Nat.lt_add_of_pos_right (Nat.zero_lt_succ _))
    rw [diff_id (Nat.ne_of_lt lt)]
    rfl

private theorem chain_tail (i n : Nat) :
    (List.range' (i+1) n).map (chainAt (i+n+1)) = rest i n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    rw [List.range'_succ, List.map_cons, ← Nat.add_assoc i n 1, Nat.add_right_comm i n 1, ih, tail_row]
    rfl

private theorem links_range (i n : Nat) :
    (List.range' i n).flatMap linksAt = links i n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    change [(X i,false), A i] :: [(X i,false), B i] ::
      (List.range' (i+1) n).flatMap linksAt = _
    rw [ih]
    rfl

theorem tie_eq (n : Nat) :
    tieCNF (n+1) false = (row 0 n :: rest 0 n) ++ links 0 (n+1) := by
  change (List.range (n+1)).map (chainAt (n+1)) ++
      (List.range (n+1)).flatMap linksAt = _
  have ht := chain_tail 0 n
  rw [Nat.zero_add] at ht
  rw [List.range_eq_range', links_range, List.range'_succ, List.map_cons, ht]
  cases n <;> rfl

private theorem size_append {α : Type} (as bs : List α) :
    (as ++ bs).length = as.length + bs.length := by
  induction as with
  | nil => exact (Nat.zero_add bs.length).symm
  | cons a as ih =>
    change (as ++ bs).length + 1 = as.length.succ + bs.length
    rw [ih, Nat.succ_add]

private theorem rest_bounds (i n : Nat) :
    (rest i n).length = n ∧ ∀ c ∈ rest i n, c.length ≤ 3 := by
  induction n generalizing i with
  | zero => exact ⟨rfl, fun _ h => nomatch h⟩
  | succ n ih =>
    obtain ⟨hlen, hwidth⟩ := ih (i+1)
    refine ⟨congrArg Nat.succ hlen, ?_⟩
    intro c hc
    change c ∈ ((Y i,false) :: row (i+1) n) :: rest (i+1) n at hc
    cases hc with
    | head =>
      cases n with
      | zero => exact Nat.le_succ 2
      | succ _ => exact Nat.le_refl 3
    | tail _ h => exact hwidth c h

private theorem link_bounds (i n : Nat) :
    (links i n).length = 2*n ∧ ∀ c ∈ links i n, c.length ≤ 3 := by
  induction n generalizing i with
  | zero => exact ⟨rfl, fun _ h => nomatch h⟩
  | succ n ih =>
    obtain ⟨hlen, hwidth⟩ := ih (i+1)
    refine ⟨congrArg (fun t => t+2) hlen, ?_⟩
    intro c hc
    rw [links] at hc
    cases hc with
    | head => exact Nat.le_succ 2
    | tail _ h =>
      cases h with
      | head => exact Nat.le_succ 2
      | tail _ ht => exact hwidth c ht

/-- Traversing the chain emits each X once and each connector Y twice,
    leaving the variables of the suffix in their original order. -/
private theorem chain_pool (i n : Nat) (suffix : List Clause) :
    varList ((row i n :: rest i n) ++ suffix) = pivots i n ++ varList suffix := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    change X i :: Y i :: Y i :: varList ((row (i+1) n :: rest (i+1) n) ++ suffix) =
      X i :: Y i :: Y i :: (pivots (i+1) n ++ varList suffix)
    rw [ih]

theorem pool_eq (n : Nat) :
    varList (tieCNF (n+1) false) = pivots 0 n ++ varList (links 0 (n+1)) := by
  rw [tie_eq, chain_pool]

theorem pivots_length (i n : Nat) : (pivots i n).length = 3*n+1 := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih => exact congrArg (fun t => t+3) (ih (i+1))

private theorem links_pool_length (i n : Nat) : (varList (links i n)).length = 4*n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih => exact congrArg (fun t => t+4) (ih (i+1))

theorem pool_length (n : Nat) :
    (varList (tieCNF (n+1) false)).length = 7*(n+1)-2 := by
  rw [pool_eq, size_append, pivots_length, links_pool_length,
    Nat.add_right_comm (3*n) 1 (4*(n+1))]
  have h : 3*n + 4*n = 7*n := by
    rw [Nat.mul_comm 3 n, Nat.mul_comm 4 n, ← Nat.mul_add, Nat.mul_comm n 7]
  exact congrArg (fun t => t+5) h

/- Count directly in the emitted pool. The helpers below unfold Lean's
   accumulator for List.count without using propositional extensionality. -/
private def hit (v x : Nat) := if x == v then 1 else 0

private theorem count_offset (p : Nat → Bool) (xs : List Nat) (a : Nat) :
    List.countP.go p xs a = List.countP.go p xs 0 + a := by
  induction xs generalizing a with
  | nil => exact (Nat.zero_add a).symm
  | cons x xs ih =>
    rw [List.countP.go.eq_2, List.countP.go.eq_2]
    cases hx : p x with
    | false => exact ih a
    | true =>
      change List.countP.go p xs (a+1) = List.countP.go p xs 1 + a
      rw [ih (a+1), ih 1, Nat.succ_add]
      rfl

private theorem count_one (v x : Nat) (xs : List Nat) :
    (x :: xs).count v = xs.count v + hit v x := by
  unfold List.count List.countP hit
  rw [List.countP.go.eq_2]
  cases hx : x == v with
  | false => rfl
  | true => exact count_offset _ xs 1

private theorem count_cat (v : Nat) (xs ys : List Nat) :
    (xs ++ ys).count v = xs.count v + ys.count v := by
  induction xs with
  | nil => exact (Nat.zero_add _).symm
  | cons x xs ih =>
    change (x :: (xs ++ ys)).count v = _
    rw [count_one, count_one, ih, Nat.add_right_comm _ _ (hit v x)]

private def stage (i n v : Nat) :=
  (match n with
    | 0 => [X i]
    | _+1 => [X i, Y i, Y i]).count v +
  [X i, 4*i+3, X i, 4*i+4].count v

private def total (i n v : Nat) :=
  (pivots i n).count v + (varList (links i (n+1))).count v

private theorem total_succ (i n v : Nat) :
    total i (n+1) v = stage i (n+1) v + total (i+1) n v := by
  change ([X i, Y i, Y i] ++ pivots (i+1) n).count v +
      ([X i, 4*i+3, X i, 4*i+4] ++ varList (links (i+1) (n+1))).count v = _
  rw [count_cat, count_cat, ← Nat.add_assoc, Nat.add_right_comm _ _ ([X i, 4*i+3, X i, 4*i+4].count v),
    Nat.add_assoc]
  rfl

private theorem hit_self (x : Nat) : hit x x = 1 := by
  unfold hit
  rw [same_id]
  rfl

private theorem miss {v x : Nat} (h : x ≠ v) : hit v x = 0 := by
  unfold hit
  rw [diff_id h]
  rfl

private theorem stage_eval (i n v : Nat) :
    stage i n v =
      ((match n with
        | 0 => 0
        | _+1 => 0 + hit v (Y i) + hit v (Y i)) + hit v (X i)) +
       (0 + hit v (4*i+4) + hit v (X i) + hit v (4*i+3) + hit v (X i)) := by
  cases n <;> unfold stage <;> repeat rw [count_one]
  all_goals rfl

private theorem stage_earlier (i n v : Nat) (h : v < X i) : stage i n v = 0 := by
  have hy : v < Y i := Nat.le_succ_of_le h
  have ha : v < 4*i+3 := Nat.le_succ_of_le hy
  have hb : v < 4*i+4 := Nat.le_succ_of_le ha
  rw [stage_eval, miss (Nat.ne_of_gt h), miss (Nat.ne_of_gt hy),
      miss (Nat.ne_of_gt ha), miss (Nat.ne_of_gt hb)]
  cases n <;> rfl

private theorem stage_later (i n v : Nat) (h : X (i+1) ≤ v) : stage i n v = 0 := by
  have hb : 4*i+4 < v := h
  have ha : 4*i+3 < v := Nat.lt_of_succ_lt hb
  have hy : Y i < v := Nat.lt_of_succ_lt ha
  have hx : X i < v := Nat.lt_of_succ_lt hy
  rw [stage_eval, miss (Nat.ne_of_lt hx), miss (Nat.ne_of_lt hy),
      miss (Nat.ne_of_lt ha), miss (Nat.ne_of_lt hb)]
  cases n <;> rfl

/-- An ID in a stage can be a selector, a connector or one of two ballot
bits. These occur three times, at most twice and once each respectively. -/
private theorem stage_bound (i n v : Nat) (hv : v < X (i+1)) : stage i n v ≤ 3 := by
  rcases Nat.lt_or_ge v (X i) with earlier | start
  · rw [stage_earlier i n v earlier]
    exact Nat.zero_le _
  have xy : X i < Y i := Nat.lt_succ_self _
  have ya : Y i < 4*i+3 := Nat.lt_succ_self _
  have ab : 4*i+3 < 4*i+4 := Nat.lt_succ_self _
  rw [stage_eval]
  rcases Nat.eq_or_lt_of_le start with h | hx
  · rw [← h, hit_self, miss (Nat.ne_of_gt xy), miss (Nat.ne_of_gt (Nat.lt_trans xy ya)),
        miss (Nat.ne_of_gt (Nat.lt_trans (Nat.lt_trans xy ya) ab))]
    cases n <;> exact Nat.le_refl 3
  rw [miss (Nat.ne_of_lt hx)]
  rcases Nat.eq_or_lt_of_le (show Y i ≤ v from hx) with h | hy
  · rw [← h, hit_self, miss (Nat.ne_of_gt ya), miss (Nat.ne_of_gt (Nat.lt_trans ya ab))]
    cases n with
    | zero => exact Nat.zero_le _
    | succ _ => exact Nat.le_succ 2
  rw [miss (Nat.ne_of_lt hy)]
  rcases Nat.eq_or_lt_of_le (show 4*i+3 ≤ v from hy) with h | ha
  · rw [← h, hit_self, miss (Nat.ne_of_gt ab)]
    cases n <;> exact Nat.le_succ_of_le (Nat.le_succ 1)
  have he : 4*i+4 = v := Nat.le_antisymm ha (Nat.le_of_lt_succ hv)
  rw [miss (Nat.ne_of_lt ha), ← he, hit_self]
  cases n <;> exact Nat.le_succ_of_le (Nat.le_succ 1)

/-- Distinct stages use disjoint consecutive blocks of four variable IDs. -/
private theorem count_bound (i n v : Nat) :
    total i n v ≤ 3 ∧ (v < X i → total i n v = 0) := by
  induction n generalizing i with
  | zero =>
    change stage i 0 v ≤ 3 ∧ (v < X i → stage i 0 v = 0)
    refine ⟨?_, stage_earlier i 0 v⟩
    rcases Nat.lt_or_ge v (X (i+1)) with h | h
    · exact stage_bound i 0 v h
    · rw [stage_later i 0 v h]
      exact Nat.zero_le _
  | succ n ih =>
    rw [total_succ]
    obtain ⟨bound, earlier⟩ := ih (i+1)
    constructor
    · rcases Nat.lt_or_ge v (X (i+1)) with h | h
      · rw [earlier h]
        exact stage_bound i (n+1) v h
      · rw [stage_later i (n+1) v h, Nat.zero_add]
        exact bound
    · intro h
      have h' : v < X (i+1) := Nat.lt_of_lt_of_le h (Nat.le_add_right (X i) 4)
      rw [earlier h', stage_earlier _ _ _ h]

theorem input_bounds (n : Nat) :
    (tieCNF (n+1) false).length = 3*(n+1) ∧
    (∀ c ∈ tieCNF (n+1) false, c.length ≤ 3) ∧
    (∀ v, (varList (tieCNF (n+1) false)).count v ≤ 3) := by
  obtain ⟨hr, wr⟩ := rest_bounds 0 n
  obtain ⟨hl, wl⟩ := link_bounds 0 (n+1)
  refine ⟨?_, ?_, ?_⟩
  · rw [tie_eq, size_append, List.length_cons, hr, hl, Nat.add_comm,
      Nat.succ_mul 2 (n+1)]
  · rw [tie_eq]
    intro c hc
    rcases memAppendOr _ _ _ hc with h | h
    · cases h with
      | head =>
        cases n with
        | zero => exact Nat.le_succ_of_le (Nat.le_succ 1)
        | succ _ => exact Nat.le_succ 2
      | tail _ h' => exact wr c h'
    · exact wl c h
  · intro v
    rw [pool_eq, count_cat]
    exact (count_bound 0 n v).1

end KemenyAudit
