namespace KemenyAudit

/-- A power-of-two index beats any proposed polynomial bound, even after
a prescribed cutoff. The choice `k = 2^(a+a)` lets us use `a < 2^a` twice. -/
theorem beats_polynomials (C d N : Nat) :
    ∃ k : Nat, N < k ∧ C * (10*k+1)^d < 2^k := by
  let a := N + C + 4*d + 1
  let t := a + a
  have ha : 0 < a := by unfold a; omega
  have hs : a * a < 2^t := by
    rw [show t = a + a from rfl, Nat.pow_add]
    exact Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_right Nat.lt_two_pow_self ha)
      (Nat.mul_le_mul_left _ (Nat.le_of_lt Nat.lt_two_pow_self))
  have hdeg : 1 + (d + d) ≤ a := by unfold a; omega
  have hexp : C + (t + 4) * d < 2^t := by
    apply Nat.lt_of_le_of_lt _ hs
    calc
      C + (t + 4) * d = C + 4*d + a*(d+d) := by
        unfold t
        rw [Nat.add_mul, Nat.add_mul, Nat.mul_add]
        omega
      _ ≤ a + a*(d+d) := Nat.add_le_add_right (by unfold a; omega) _
      _ = a * (1 + (d+d)) := by rw [Nat.mul_add a 1, Nat.mul_one]
      _ ≤ a * a := Nat.mul_le_mul_left a hdeg
  have hsize : 10 * 2^t + 1 ≤ 2^(t+4) := by
    rw [Nat.pow_add 2 t 4]
    have : 0 < 2^t := Nat.pow_pos (by decide)
    change 10 * 2^t + 1 ≤ 2^t * 16
    omega
  refine ⟨2^t, Nat.lt_of_le_of_lt (by unfold t a; omega) Nat.lt_two_pow_self, ?_⟩
  calc
    C * (10 * 2^t + 1)^d ≤ 2^C * (2^(t+4))^d :=
      Nat.mul_le_mul (Nat.le_of_lt Nat.lt_two_pow_self) (Nat.pow_le_pow_left hsize d)
    _ = 2^(C + (t+4)*d) := by rw [Nat.pow_add 2 C, Nat.pow_mul 2 (t+4)]
    _ < 2^(2^t) := Nat.pow_lt_pow_right (by decide) hexp

end KemenyAudit
