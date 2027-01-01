namespace KemenyAudit

/- Elementary versions of the power laws by induction. This avoids even the
propositional extensionality dependency of the library's Nat.pow_add. -/
private theorem mul_assoc' (a b c : Nat) : a*b*c = a*(b*c) := by
  induction c with
  | zero => rfl
  | succ c ih => rw [Nat.mul_succ, Nat.mul_succ b, Nat.mul_add, ih]

private theorem pow_add' (a b c : Nat) : a^(b+c) = a^b * a^c := by
  induction c with
  | zero => rw [Nat.add_zero, Nat.pow_zero, Nat.mul_one]
  | succ c ih =>
    rw [Nat.add_succ, Nat.pow_succ, ih, Nat.pow_succ a c, mul_assoc']

private theorem pow_mul' (a b c : Nat) : a^(b*c) = (a^b)^c := by
  induction c with
  | zero => rfl
  | succ c ih => rw [Nat.mul_succ, pow_add', ih, Nat.pow_succ]

private theorem pow2_strict {x y : Nat} (h : x < y) : 2^x < 2^y := by
  apply Nat.lt_of_lt_of_le _ (Nat.pow_le_pow_right (by decide : 0 < 2) h)
  rw [Nat.pow_succ, Nat.mul_succ, Nat.mul_one]
  exact Nat.lt_add_of_pos_right (Nat.pow_pos (by decide))

/-- A power-of-two index beats any proposed polynomial bound, even after
a prescribed cutoff. The choice `k = 2^(a+a)` lets us use `a < 2^a` twice. -/
theorem beats_polynomials (C d N : Nat) :
    ∃ k : Nat, N < k ∧ C * (10*k+1)^d < 2^k := by
  let a := N + C + 4*d + 1
  let t := a + a
  have ha : 0 < a := Nat.succ_pos _
  have hs : a * a < 2^t := by
    rw [show t = a + a from rfl, pow_add']
    exact Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_right Nat.lt_two_pow_self ha)
      (Nat.mul_le_mul_left _ (Nat.le_of_lt Nat.lt_two_pow_self))
  have hdeg : 1 + (d + d) ≤ a := by
    unfold a
    rw [Nat.add_comm 1]
    apply Nat.succ_le_succ
    rw [← Nat.two_mul]
    exact Nat.le_trans (Nat.mul_le_mul_right d (by decide : 2 ≤ 4)) (Nat.le_add_left _ _)
  have hc : C + 4*d ≤ a := by
    unfold a
    rw [Nat.add_assoc N C (4*d)]
    exact Nat.le_trans (Nat.le_add_left _ _) (Nat.le_succ _)
  have hexp : C + (t + 4) * d < 2^t := by
    apply Nat.lt_of_le_of_lt _ hs
    calc
      C + (t + 4) * d = C + 4*d + a*(d+d) := by
        unfold t
        rw [Nat.mul_comm (a+a+4), Nat.mul_add, Nat.mul_add d a a, Nat.mul_comm d a,
          Nat.mul_comm d 4, Nat.mul_add a d d, Nat.add_comm (a*d+a*d), Nat.add_assoc]
      _ ≤ a + a*(d+d) := Nat.add_le_add_right hc _
      _ = a * (1 + (d+d)) := by rw [Nat.mul_add a 1, Nat.mul_one]
      _ ≤ a * a := Nat.mul_le_mul_left a hdeg
  have hsize : 10 * 2^t + 1 ≤ 2^(t+4) := by
    rw [pow_add' 2 t 4, Nat.mul_comm (2^t)]
    calc
      10 * 2^t + 1 ≤ 10 * 2^t + 2^t :=
        Nat.add_le_add_left (Nat.pow_pos (by decide)) _
      _ = 11 * 2^t := by rw [Nat.mul_comm 11, Nat.mul_succ, Nat.mul_comm 10]
      _ ≤ 2^4 * 2^t := Nat.mul_le_mul_right (2^t) (by decide)
  have hn : N ≤ t := by
    have hna : N ≤ a := Nat.le_trans (Nat.le_add_right N C)
      (Nat.le_trans (Nat.le_add_right _ _) (Nat.le_succ _))
    exact Nat.le_trans hna (Nat.le_add_right _ _)
  refine ⟨2^t, Nat.lt_of_le_of_lt hn Nat.lt_two_pow_self, ?_⟩
  calc
    C * (10 * 2^t + 1)^d ≤ 2^C * (2^(t+4))^d :=
      Nat.mul_le_mul (Nat.le_of_lt Nat.lt_two_pow_self) (Nat.pow_le_pow_left hsize d)
    _ = 2^(C + (t+4)*d) := by rw [pow_add' 2 C, pow_mul' 2 (t+4)]
    _ < 2^(2^t) := pow2_strict hexp

end KemenyAudit
