-- Local compatibility layer, not part of the upstream NatPrelude.
-- Only the arithmetic statements referenced by the pinned PolySatElim body.
namespace SFT.EchoContributions.NatPrelude

theorem nat_zero_add (n : Nat) : 0 + n = n := Nat.zero_add n
theorem nat_add_assoc (n m k : Nat) : n + m + k = n + (m + k) := Nat.add_assoc n m k
theorem nat_le_refl (n : Nat) : n ≤ n := Nat.le_refl n
theorem nat_add_le_add_left {n m : Nat} (h : n ≤ m) (k : Nat) :
    k + n ≤ k + m := Nat.add_le_add_left h k
theorem nat_le_trans {a b c : Nat} (h : a ≤ b) (g : b ≤ c) :
    a ≤ c := Nat.le_trans h g
theorem nat_le_add_left (a b : Nat) : a ≤ b + a := Nat.le_add_left a b
theorem nat_le_add_right (a b : Nat) : a ≤ a + b := Nat.le_add_right a b
theorem nat_add_left_comm (a b c : Nat) : a + (b + c) = b + (a + c) :=
  Nat.add_left_comm a b c
theorem nat_add_le_add {a b c d : Nat} (h : a ≤ b) (g : c ≤ d) :
    a + c ≤ b + d := Nat.add_le_add h g
theorem nat_zero_le (a : Nat) : 0 ≤ a := Nat.zero_le a
theorem nat_mul_le_mul {a b c d : Nat} (h : a ≤ b) (g : c ≤ d) :
    a * c ≤ b * d := Nat.mul_le_mul h g
theorem nat_le_succ (a : Nat) : a ≤ a + 1 := Nat.le_succ a
theorem nat_zero_mul (a : Nat) : 0 * a = 0 := Nat.zero_mul a
theorem nat_mul_comm (a b : Nat) : a * b = b * a := Nat.mul_comm a b

end SFT.EchoContributions.NatPrelude
