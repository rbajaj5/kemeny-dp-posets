import Input
import Transitions
import Growth

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
namespace KemenyAudit

/-- Use the released pool with repeats. Take exactly the entries from the chain. -/
def cut (k : Nat) : List Clause :=
  let cs := tieCNF k false
  elimAll ((varList cs).take (3*k-2)) cs

/-- At zero there is no chain, so the product formula requires positive k. -/
theorem cut_zero : cut 0 = [] := by decide

private theorem append_empty (cs : List Clause) : cs ++ [] = cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih => exact congrArg (List.cons c) ih

private theorem run_chain (n : Nat) :
    elimAll (pivots 0 n) (tieCNF (n+1) false) = cube (n+1) := by
  rw [tie_eq]
  have h := run_block 0 n [row 0 n] [] rfl
  rw [append_empty, Nat.zero_add] at h
  exact h

/-- Equality of lists, including order and multiplicity. -/
theorem cut_eq_cube (k : Nat) (hk : 0 < k) : cut k = cube k := by
  cases k with
  | zero => exact False.elim (Nat.not_lt_zero _ hk)
  | succ n =>
    unfold cut
    dsimp only
    rw [pool_eq, show 3*(n+1)-2 = (pivots 0 n).length by rw [pivots_length]; rfl,
      List.take_left, run_chain]

theorem cut_semantics (k : Nat) (hk : 0 < k) (a : Assignment) :
    satAll a (cut k) ↔ ∃ j < k, Holds a (A j) ∧ Holds a (B j) := by
  rw [cut_eq_cube k hk]
  exact cube_semantics k a

private theorem length_eq {α : Type} (xs : List α) : listLength xs = xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [listLength, ih, List.length_cons, Nat.add_comm]

private theorem uniform_size (k : Nat) (cs : List Clause) (h : ∀ c ∈ cs, c.length = k) :
    fsize cs = k * cs.length := by
  induction cs with
  | nil => rw [fsize, List.length_nil, Nat.mul_zero]
  | cons c cs ih =>
    rw [fsize, length_eq, h c (.head _), ih (fun d hd => h d (.tail _ hd)),
      List.length_cons, Nat.mul_succ, Nat.add_comm]

private theorem fuel_append (vs ws : List Nat) (cs : List Clause) :
    sweepFuel (vs ++ ws) cs = sweepFuel vs cs + sweepFuel ws (elimAll vs cs) := by
  induction vs generalizing cs with
  | nil => exact (Nat.zero_add _).symm
  | cons v vs ih =>
    rw [List.cons_append, sweepFuel, sweepFuel, elimAll, ih, Nat.add_assoc]

/-- The pool still has a next entry. Thus the large list is *charged*,
even though it disappears before the end of the decision procedure. -/
theorem fuel_lower_bound (k : Nat) (hk : 0 < k) :
    (k+1)*2^k+1 ≤ sweepFuel (varList (tieCNF k false)) (tieCNF k false) := by
  cases k with
  | zero => exact False.elim (Nat.not_lt_zero _ hk)
  | succ n =>
    rw [pool_eq, fuel_append, run_chain]
    have h : roundFuel (cube (n+1)) = (n+1+1)*2^(n+1)+1 := by
      rw [roundFuel, length_eq, uniform_size _ _ (cube_width (n+1)), cube_length, Nat.succ_mul (n+1)]
      rw [Nat.add_comm (2^(n+1))]
    rw [← h]
    apply Nat.le_add_left_of_le
    change _ ≤ sweepFuel (X 0 :: _) _
    rw [sweepFuel]
    exact Nat.le_add_right _ _

/-- The positive-k counterexample, stated using the release's input sizes,
variable pool, intermediate clauses and fuel counter. -/
theorem kemeny_counterexample (k : Nat) (hk : 0 < k) :
    let cs := tieCNF k false
    listLength cs = 3*k ∧ fsize cs = 7*k-2 ∧
    (∀ c ∈ cs, c.length ≤ 3) ∧ (∀ v, (varList cs).count v ≤ 3) ∧
    cut k = cube k ∧ listLength (cut k) = 2^k ∧ fsize (cut k) = k*2^k ∧
    (cut k).Nodup ∧ (∀ c ∈ cut k, c.length = k) ∧
    (∀ c ∈ cut k, c.Pairwise (fun a b => a.1 < b.1)) ∧
    (∀ c ∈ cut k, ∀ d ∈ cut k, c ⊆ d → c = d) ∧
    (k+1)*2^k+1 ≤ sweepFuel (varList cs) cs := by
  cases k with
  | zero => exact False.elim (Nat.not_lt_zero _ hk)
  | succ n =>
    dsimp only
    obtain ⟨hl,hw,hv⟩ := input_bounds n
    rw [length_eq, ← varList_len, length_eq, cut_eq_cube _ hk, length_eq,
      uniform_size _ _ (cube_width (n+1)), cube_length]
    exact ⟨hl, pool_length n, hw, hv, rfl, rfl, rfl, cube_nodup _, cube_width _,
      cube_sorted _, fun _ hc _ hd => cube_antichain _ hc hd, fuel_lower_bound _ hk⟩

/-- No coefficient, degree or starting threshold suffices on this family.
The size here is the initial clauses plus literal occurrences plus one. -/
theorem no_polynomial_sweep_bound (C d N : Nat) :
    ∃ k : Nat, N < k ∧
      let cs := tieCNF k false
      C * (listLength cs + fsize cs + 1)^d < sweepFuel (varList cs) cs := by
  obtain ⟨k,hk,hbig⟩ := beats_polynomials C d N
  have hp : 0 < k := Nat.lt_of_le_of_lt (Nat.zero_le N) hk
  obtain ⟨hm,hs,_⟩ := kemeny_counterexample k hp
  refine ⟨k,hk,?_⟩
  dsimp only
  rw [hm, hs]
  have hsize : 3*k + (7*k-2) + 1 ≤ 10*k+1 := by
    have hadd : 3*k + 7*k = 10*k := by
      rw [Nat.mul_comm 3 k, Nat.mul_comm 7 k, ← Nat.mul_add, Nat.mul_comm k 10]
    rw [← hadd]
    exact Nat.succ_le_succ (Nat.add_le_add_left (Nat.sub_le _ _) _)
  apply Nat.lt_of_le_of_lt (Nat.mul_le_mul_left C (Nat.pow_le_pow_left hsize d))
  apply Nat.lt_of_lt_of_le hbig
  apply Nat.le_trans _ (fuel_lower_bound k hp)
  rw [Nat.succ_mul]
  exact Nat.le.step (Nat.le_add_left _ _)

end KemenyAudit
