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

private theorem chain_tail (i n : Nat) :
    (List.range' (i+1) n).map (chainAt (i+n+1)) = rest i n := by
  induction n generalizing i with
  | zero => simp [rest]
  | succ n ih =>
    rw [List.range'_succ, List.map_cons, rest, show i+(n+1)+1 = i+1+n+1 by omega, ih]
    have hy : X (i+1) - 3 = Y i := by unfold X Y; omega
    simp [chainAt, hy, row, show X (i+1) + 1 = Y (i+1) by rfl]

private theorem links_range (i n : Nat) :
    (List.range' i n).flatMap linksAt = links i n := by
  induction n generalizing i with
  | zero => simp [links]
  | succ n ih =>
    rw [List.range'_succ, List.flatMap_cons, ih]
    rfl

theorem tie_eq (n : Nat) :
    tieCNF (n+1) false = (row 0 n :: rest 0 n) ++ links 0 (n+1) := by
  change (List.range (n+1)).map (chainAt (n+1)) ++
      (List.range (n+1)).flatMap linksAt = _
  have ht := chain_tail 0 n
  rw [Nat.zero_add] at ht
  rw [List.range_eq_range', links_range, List.range'_succ, List.map_cons, ht]
  simp [chainAt, row, X, Y]

private theorem rest_bounds (i n : Nat) :
    (rest i n).length = n ∧ ∀ c ∈ rest i n, c.length ≤ 3 := by
  induction n generalizing i with
  | zero => simp [rest]
  | succ n ih =>
    obtain ⟨hlen, hwidth⟩ := ih (i+1)
    simp only [rest, List.length_cons, hlen, true_and]
    intro c hc
    rcases List.mem_cons.mp hc with rfl | h
    · unfold row; split <;> simp
    · exact hwidth c h

private theorem link_bounds (i n : Nat) :
    (links i n).length = 2*n ∧ ∀ c ∈ links i n, c.length ≤ 3 := by
  induction n generalizing i with
  | zero => simp [links]
  | succ n ih =>
    obtain ⟨hlen, hwidth⟩ := ih (i+1)
    rw [links]
    constructor
    · simp only [List.length_cons, hlen]; omega
    · intro c hc
      rcases List.mem_cons.mp hc with rfl | h
      · simp
      rcases List.mem_cons.mp h with rfl | h
      · simp
      exact hwidth c h

private def inputVars (i n : Nat) :=
  varList ((row i n :: rest i n) ++ links i (n+1))

private theorem count_next (i n v : Nat) :
    (inputVars i (n+1)).count v =
      [X i, Y i, Y i, X i, 4*i+3, X i, 4*i+4].count v +
      (inputVars (i+1) n).count v := by
  have happ (as bs : List Clause) : catLits (as ++ bs) = catLits as ++ catLits bs := by
    induction as with
    | nil => rfl
    | cons _ _ ih => simp [catLits, ih]
  unfold inputVars varList
  rw [links, row]
  simp only [happ, catLits, rest, Nat.succ_ne_zero, ↓reduceIte,
    List.cons_append, List.nil_append, List.map_cons, List.map_append,
    List.count_append, List.count_cons, List.count_nil, A, B]
  omega

/-- Each stage occupies one block of four variable IDs. A stage contributes
    at most three copies and its block is disjoint from all later ones. -/
private theorem count_bound (i n v : Nat) :
    (inputVars i n).count v ≤ 3 ∧ (v < X i → (inputVars i n).count v = 0) := by
  induction n generalizing i with
  | zero =>
    change [X i, X i, 4*i+3, X i, 4*i+4].count v ≤ 3 ∧
      (v < X i → [X i, X i, 4*i+3, X i, 4*i+4].count v = 0)
    simp only [X, List.count_cons, List.count_nil, beq_iff_eq]
    repeat' split
    all_goals omega
  | succ n ih =>
    rw [count_next]
    obtain ⟨hle, hz⟩ := ih (i+1)
    simp only [X, Y, List.count_cons, List.count_nil, beq_iff_eq] at hz ⊢
    repeat' split
    all_goals omega

theorem input_bounds (n : Nat) :
    (tieCNF (n+1) false).length = 3*(n+1) ∧
    (∀ c ∈ tieCNF (n+1) false, c.length ≤ 3) ∧
    (∀ v, (varList (tieCNF (n+1) false)).count v ≤ 3) := by
  rw [tie_eq]
  obtain ⟨hr, wr⟩ := rest_bounds 0 n
  obtain ⟨hl, wl⟩ := link_bounds 0 (n+1)
  refine ⟨?_, ?_, fun v => (count_bound 0 n v).1⟩
  · rw [List.length_append, List.length_cons, hr, hl]; omega
  · intro c hc
    rcases List.mem_append.mp hc with h | h
    · rcases List.mem_cons.mp h with rfl | h'
      · unfold row; split <;> simp
      · exact wr c h'
    · exact wl c h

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
  | succ n ih =>
    rw [pivots, List.length_cons, List.length_cons, List.length_cons, ih]
    omega

private theorem links_pool_length (i n : Nat) : (varList (links i n)).length = 4*n := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    change (varList (links (i+1) n)).length + 4 = 4*(n+1)
    rw [ih]
    omega

theorem pool_length (n : Nat) :
    (varList (tieCNF (n+1) false)).length = 7*(n+1)-2 := by
  rw [pool_eq, List.length_append, pivots_length, links_pool_length]
  omega

end KemenyAudit
