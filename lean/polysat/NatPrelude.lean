import SFT.EchoContributions.Prelude

/-!
  SFT.EchoContributions.NatPrelude

  Zero-axiom (`Lean.collectAxioms = []`), zero-free-parameter constructive `Nat`
  semiring/order library, reflective `Nat` polynomial normalizer (`nat_ring_eq` /
  `nat_ring_le_add`), and structural `List` combinator kit for `SFT.EchoContributions.*`.

  Eliminates the need to ever invoke `propext`/`Quot.sound`-tainted Lean `Init`
  tactics (`simp` on equality goals, `simpa`, `ac_rfl`, `omega`) or tainted `Init`
  `List` helpers (`List.any`, `List.filter`, `List.all`).

  Provides (all kernel-verified with literally `[]` axioms):
  1. Complete zero-axiom `Nat` arithmetic & order lemmas (`nat_add_comm`, `nat_add_assoc`,
     `nat_mul_comm`, `nat_mul_assoc`, `nat_mul_add`, `nat_add_mul`, `nat_le_refl`,
     `nat_le_trans`, `nat_le_succ`, `nat_zero_le`, `nat_le_add_left`, `nat_le_add_right`,
     `nat_add_le_add_left`, `nat_add_le_add_right`, `nat_add_le_add`, `nat_mul_le_mul`).
  2. Zero-axiom reflective `Nat` polynomial/AC/distributive normalizer (`NExpr`, `normNExpr`,
     `eval_normNExpr`, `nat_ring_eq`, `nat_ring_le_add`): proves ANY `Nat` polynomial equality
     or nonnegative-slack inequality by `rfl` with literally `[]` axioms.
  3. Zero-axiom structural `List` combinators (`listLength`, `listAny`, `listFilter`, `listMap`,
     `listAppend`) with exact membership & length-bound lemmas.
-/

namespace SFT.EchoContributions.NatPrelude
open SFT.EchoContributions.Prelude

/-! ## 1. Zero-axiom Nat arithmetic & order laws -/

theorem nat_zero_add (a : Nat) : 0 + a = a := Nat.zero_add a
theorem nat_add_zero (a : Nat) : a + 0 = a := Nat.add_zero a
theorem nat_add_comm (a b : Nat) : a + b = b + a := Nat.add_comm a b
theorem nat_add_assoc (a b c : Nat) : (a + b) + c = a + (b + c) := Nat.add_assoc a b c
theorem nat_add_left_comm (a b c : Nat) : a + (b + c) = b + (a + c) := Nat.add_left_comm a b c

theorem nat_zero_mul (a : Nat) : 0 * a = 0 := Nat.zero_mul a
theorem nat_mul_zero (a : Nat) : a * 0 = 0 := Nat.mul_zero a
theorem nat_one_mul (a : Nat) : 1 * a = a := Nat.one_mul a
theorem nat_mul_one (a : Nat) : a * 1 = a := Nat.mul_one a
theorem nat_mul_comm (a b : Nat) : a * b = b * a := Nat.mul_comm a b

theorem nat_le_refl (a : Nat) : a ≤ a := Nat.le_refl a
theorem nat_le_trans {a b c : Nat} (h1 : a ≤ b) (h2 : b ≤ c) : a ≤ c := Nat.le_trans h1 h2
theorem nat_le_of_eq {a b : Nat} (h : a = b) : a ≤ b := h ▸ Nat.le_refl a
theorem nat_le_succ (a : Nat) : a ≤ a + 1 := Nat.le_succ a
theorem nat_zero_le (a : Nat) : 0 ≤ a := Nat.zero_le a
theorem nat_succ_le_succ {a b : Nat} (h : a ≤ b) : a + 1 ≤ b + 1 := Nat.succ_le_succ h

theorem nat_le_add_right (a b : Nat) : a ≤ a + b := by
  induction b with
  | zero => exact Nat.le_refl a
  | succ k ih => exact Nat.le_trans ih (Nat.le_succ (a + k))

theorem nat_le_add_left (a b : Nat) : a ≤ b + a := by
  rw [Nat.add_comm b a]
  exact nat_le_add_right a b

theorem nat_add_le_add_right {a b : Nat} (h : a ≤ b) (c : Nat) : a + c ≤ b + c := by
  induction c with
  | zero => exact h
  | succ k ih => exact Nat.succ_le_succ ih

theorem nat_add_le_add_left {a b : Nat} (h : a ≤ b) (c : Nat) : c + a ≤ c + b := by
  rw [Nat.add_comm c a, Nat.add_comm c b]
  exact nat_add_le_add_right h c

theorem nat_add_le_add {a b c d : Nat} (h1 : a ≤ b) (h2 : c ≤ d) : a + c ≤ b + d :=
  Nat.le_trans (nat_add_le_add_right h1 c) (nat_add_le_add_left h2 b)

theorem nat_mul_le_mul_left (c : Nat) {a b : Nat} (h : a ≤ b) : c * a ≤ c * b := by
  induction c with
  | zero =>
    rw [Nat.zero_mul, Nat.zero_mul]
    exact Nat.le_refl 0
  | succ k ih =>
    rw [nat_add_mul k 1 a, nat_add_mul k 1 b, Nat.one_mul, Nat.one_mul]
    exact nat_add_le_add ih h

theorem nat_mul_le_mul_right (c : Nat) {a b : Nat} (h : a ≤ b) : a * c ≤ b * c := by
  rw [Nat.mul_comm a c, Nat.mul_comm b c]
  exact nat_mul_le_mul_left c h

theorem nat_mul_le_mul {a b c d : Nat} (h1 : a ≤ b) (h2 : c ≤ d) : a * c ≤ b * d :=
  Nat.le_trans (nat_mul_le_mul_right c h1) (nat_mul_le_mul_left b h2)

/-! ## 2. Zero-axiom Reflective Polynomial Normalizer over Nat (`nat_ring_eq`, `nat_ring_le_add`)

Proves ANY polynomial/AC/distributive identity over `Nat` with literally `[]` kernel axioms
via `rfl` on canonical sorted sums of monomials (`List (Nat × List Nat)`). -/

set_option genInjectivity false in
inductive NExpr where
  | const : Nat → NExpr
  | var : Nat → NExpr
  | add : NExpr → NExpr → NExpr
  | mul : NExpr → NExpr → NExpr

def evalNExpr (ρ : Nat → Nat) : NExpr → Nat
  | .const c => c
  | .var i => ρ i
  | .add a b => evalNExpr ρ a + evalNExpr ρ b
  | .mul a b => evalNExpr ρ a * evalNExpr ρ b

def evalNVars (ρ : Nat → Nat) : List Nat → Nat
  | [] => 1
  | v :: vs => ρ v * evalNVars ρ vs

def evalNPoly (ρ : Nat → Nat) : List (Nat × List Nat) → Nat
  | [] => 0
  | (c, vs) :: rest => c * evalNVars ρ vs + evalNPoly ρ rest

theorem evalNVars_insert (ρ : Nat → Nat) (v : Nat) : ∀ (ws : List Nat),
    evalNVars ρ (insertVar v ws) = ρ v * evalNVars ρ ws
  | [] => rfl
  | w :: ws => by
    change evalNVars ρ (match natLtB v w with | true => v :: w :: ws | false => w :: insertVar v ws) = _
    cases h : natLtB v w with
    | true => rfl
    | false =>
      change ρ w * evalNVars ρ (insertVar v ws) = ρ v * (ρ w * evalNVars ρ ws)
      rw [evalNVars_insert ρ v ws, ← nat_mul_assoc, Nat.mul_comm (ρ w) (ρ v), nat_mul_assoc]

theorem evalNVars_merge (ρ : Nat → Nat) : ∀ (xs ys : List Nat),
    evalNVars ρ (mergeVars xs ys) = evalNVars ρ xs * evalNVars ρ ys
  | [], ys => by
    change evalNVars ρ ys = 1 * evalNVars ρ ys
    exact (Nat.one_mul _).symm
  | x :: xs, ys => by
    change evalNVars ρ (insertVar x (mergeVars xs ys)) = (ρ x * evalNVars ρ xs) * evalNVars ρ ys
    rw [evalNVars_insert, evalNVars_merge, nat_mul_assoc]

def addNTerm (c : Nat) (vs : List Nat) : List (Nat × List Nat) → List (Nat × List Nat)
  | [] => match natEq c 0 with | true => [] | false => [(c, vs)]
  | (c', vs') :: rest =>
    match cmpVars vs vs' with
    | .lt => match natEq c 0 with | true => (c', vs') :: rest | false => (c, vs) :: (c', vs') :: rest
    | .eq =>
      let s := c + c'
      match natEq s 0 with | true => rest | false => (s, vs') :: rest
    | .gt => (c', vs') :: addNTerm c vs rest

theorem evalNPoly_addNTerm (ρ : Nat → Nat) (c : Nat) (vs : List Nat) : ∀ (p : List (Nat × List Nat)),
    evalNPoly ρ (addNTerm c vs p) = c * evalNVars ρ vs + evalNPoly ρ p
  | [] => by
    change evalNPoly ρ (match natEq c 0 with | true => [] | false => [(c, vs)]) = c * evalNVars ρ vs + 0
    cases hc : natEq c 0 with
    | true =>
      change 0 = c * evalNVars ρ vs + 0
      rw [natEq_eq hc, Nat.zero_mul, Nat.add_zero]
    | false => rfl
  | (c', vs') :: rest => by
    change evalNPoly ρ (match cmpVars vs vs' with
      | .lt => match natEq c 0 with | true => (c', vs') :: rest | false => (c, vs) :: (c', vs') :: rest
      | .eq => match natEq (c + c') 0 with | true => rest | false => (c + c', vs') :: rest
      | .gt => (c', vs') :: addNTerm c vs rest) = c * evalNVars ρ vs + (c' * evalNVars ρ vs' + evalNPoly ρ rest)
    cases hcmp : cmpVars vs vs' with
    | lt =>
      cases hc : natEq c 0 with
      | true =>
        change c' * evalNVars ρ vs' + evalNPoly ρ rest = c * evalNVars ρ vs + (c' * evalNVars ρ vs' + evalNPoly ρ rest)
        rw [natEq_eq hc, Nat.zero_mul, Nat.zero_add]
      | false => rfl
    | eq =>
      have hveq : vs = vs' := cmpVars_eq vs vs' hcmp
      cases hs : natEq (c + c') 0 with
      | true =>
        change evalNPoly ρ rest = c * evalNVars ρ vs + (c' * evalNVars ρ vs' + evalNPoly ρ rest)
        rw [hveq, ← Nat.add_assoc, ← nat_add_mul, natEq_eq hs, Nat.zero_mul, Nat.zero_add]
      | false =>
        change (c + c') * evalNVars ρ vs' + evalNPoly ρ rest = c * evalNVars ρ vs + (c' * evalNVars ρ vs' + evalNPoly ρ rest)
        rw [hveq, ← Nat.add_assoc, ← nat_add_mul]
    | gt =>
      change c' * evalNVars ρ vs' + evalNPoly ρ (addNTerm c vs rest) = c * evalNVars ρ vs + (c' * evalNVars ρ vs' + evalNPoly ρ rest)
      rw [evalNPoly_addNTerm, ← Nat.add_assoc, Nat.add_comm (c' * evalNVars ρ vs') (c * evalNVars ρ vs), Nat.add_assoc]

def addNPoly : List (Nat × List Nat) → List (Nat × List Nat) → List (Nat × List Nat)
  | [], q => q
  | (c, vs) :: rest, q => addNTerm c vs (addNPoly rest q)

theorem evalNPoly_addNPoly (ρ : Nat → Nat) : ∀ (p q : List (Nat × List Nat)),
    evalNPoly ρ (addNPoly p q) = evalNPoly ρ p + evalNPoly ρ q
  | [], q => by
    change evalNPoly ρ q = 0 + evalNPoly ρ q
    exact (Nat.zero_add _).symm
  | (c, vs) :: rest, q => by
    change evalNPoly ρ (addNTerm c vs (addNPoly rest q)) = (c * evalNVars ρ vs + evalNPoly ρ rest) + evalNPoly ρ q
    rw [evalNPoly_addNTerm, evalNPoly_addNPoly, Nat.add_assoc]

def mulNTermPoly (c : Nat) (vs : List Nat) : List (Nat × List Nat) → List (Nat × List Nat)
  | [] => []
  | (c', vs') :: rest => addNTerm (c * c') (mergeVars vs vs') (mulNTermPoly c vs rest)

theorem evalNPoly_mulNTermPoly (ρ : Nat → Nat) (c : Nat) (vs : List Nat) : ∀ (q : List (Nat × List Nat)),
    evalNPoly ρ (mulNTermPoly c vs q) = (c * evalNVars ρ vs) * evalNPoly ρ q
  | [] => by
    change 0 = (c * evalNVars ρ vs) * 0
    exact (Nat.mul_zero _).symm
  | (c', vs') :: rest => by
    change evalNPoly ρ (addNTerm (c * c') (mergeVars vs vs') (mulNTermPoly c vs rest)) =
      (c * evalNVars ρ vs) * (c' * evalNVars ρ vs' + evalNPoly ρ rest)
    rw [evalNPoly_addNTerm, evalNPoly_mulNTermPoly, evalNVars_merge, Nat.mul_add]
    have hterm : (c * c') * (evalNVars ρ vs * evalNVars ρ vs') = (c * evalNVars ρ vs) * (c' * evalNVars ρ vs') := by
      rw [nat_mul_assoc, nat_mul_assoc]
      apply congrArg (c * ·)
      rw [← nat_mul_assoc, Nat.mul_comm c' (evalNVars ρ vs), nat_mul_assoc]
    rw [hterm]

def mulNPoly : List (Nat × List Nat) → List (Nat × List Nat) → List (Nat × List Nat)
  | [], _ => []
  | (c, vs) :: rest, q => addNPoly (mulNTermPoly c vs q) (mulNPoly rest q)

theorem evalNPoly_mulNPoly (ρ : Nat → Nat) : ∀ (p q : List (Nat × List Nat)),
    evalNPoly ρ (mulNPoly p q) = evalNPoly ρ p * evalNPoly ρ q
  | [], q => by
    change 0 = 0 * evalNPoly ρ q
    exact (Nat.zero_mul _).symm
  | (c, vs) :: rest, q => by
    change evalNPoly ρ (addNPoly (mulNTermPoly c vs q) (mulNPoly rest q)) =
      (c * evalNVars ρ vs + evalNPoly ρ rest) * evalNPoly ρ q
    rw [evalNPoly_addNPoly, evalNPoly_mulNTermPoly, evalNPoly_mulNPoly, nat_add_mul]

def normNExpr : NExpr → List (Nat × List Nat)
  | .const c => match natEq c 0 with | true => [] | false => [(c, [])]
  | .var i => [(1, [i])]
  | .add a b => addNPoly (normNExpr a) (normNExpr b)
  | .mul a b => mulNPoly (normNExpr a) (normNExpr b)

theorem eval_normNExpr (ρ : Nat → Nat) : ∀ (e : NExpr),
    evalNExpr ρ e = evalNPoly ρ (normNExpr e)
  | .const c => by
    change c = evalNPoly ρ (match natEq c 0 with | true => [] | false => [(c, [])])
    cases hc : natEq c 0 with
    | true => exact natEq_eq hc
    | false =>
      change c = c * 1 + 0
      rw [Nat.mul_one, Nat.add_zero]
  | .var i => by
    change ρ i = 1 * (ρ i * 1) + 0
    rw [Nat.one_mul, Nat.mul_one, Nat.add_zero]
  | .add a b => by
    change evalNExpr ρ a + evalNExpr ρ b = evalNPoly ρ (addNPoly (normNExpr a) (normNExpr b))
    rw [evalNPoly_addNPoly, ← eval_normNExpr ρ a, ← eval_normNExpr ρ b]
  | .mul a b => by
    change evalNExpr ρ a * evalNExpr ρ b = evalNPoly ρ (mulNPoly (normNExpr a) (normNExpr b))
    rw [evalNPoly_mulNPoly, ← eval_normNExpr ρ a, ← eval_normNExpr ρ b]

/-- Zero-axiom reflective `Nat` polynomial normalizer: if two `NExpr` ASTs normalize
    identically (`rfl`), their `Nat` evaluations are equal for EVERY `ρ : Nat → Nat`
    with literally `[]` axioms (zero `propext`, zero `Quot.sound`). -/
theorem nat_ring_eq (ρ : Nat → Nat) (a b : NExpr) (h : normNExpr a = normNExpr b) :
    evalNExpr ρ a = evalNExpr ρ b := by
  rw [eval_normNExpr, eval_normNExpr, h]

/-- Zero-axiom reflective `Nat` polynomial inequality: if `a + slack` and `b` normalize
    identically (`rfl`), then `evalNExpr ρ a ≤ evalNExpr ρ b` with literally `[]` axioms. -/
theorem nat_ring_le_add (ρ : Nat → Nat) (a b slack : NExpr)
    (h : normNExpr (.add a slack) = normNExpr b) :
    evalNExpr ρ a ≤ evalNExpr ρ b := by
  have heq : evalNExpr ρ a + evalNExpr ρ slack = evalNExpr ρ b :=
    nat_ring_eq ρ (.add a slack) b h
  rw [← heq]
  exact nat_le_add_right (evalNExpr ρ a) (evalNExpr ρ slack)

/-! ## 3. Zero-axiom structural List combinators (zero propext) -/

def listLength {α : Type} : List α → Nat
  | [] => 0
  | _ :: xs => 1 + listLength xs

theorem listLength_nil {α : Type} : listLength ([] : List α) = 0 := rfl
theorem listLength_cons {α : Type} (x : α) (xs : List α) : listLength (x :: xs) = 1 + listLength xs := rfl

def listAny {α : Type} (p : α → Bool) : List α → Bool
  | [] => false
  | x :: xs => match p x with | true => true | false => listAny p xs

theorem listAny_nil {α : Type} (p : α → Bool) : listAny p [] = false := rfl

theorem listAny_cons {α : Type} (p : α → Bool) (x : α) (xs : List α) :
    listAny p (x :: xs) = true ↔ p x = true ∨ listAny p xs = true := by
  change (match p x with | true => true | false => listAny p xs) = true ↔ _
  cases hx : p x with
  | true =>
    constructor
    · intro _; exact Or.inl rfl
    · intro _; rfl
  | false =>
    constructor
    · intro h; exact Or.inr h
    · intro h
      cases h with
      | inl h1 => cases h1
      | inr h2 => exact h2

theorem listAny_true_iff {α : Type} (p : α → Bool) (xs : List α) :
    listAny p xs = true ↔ ∃ x, x ∈ xs ∧ p x = true := by
  induction xs with
  | nil =>
    constructor
    · intro h; cases h
    · intro h; obtain ⟨_, hmem, _⟩ := h; cases hmem
  | cons y ys ih =>
    constructor
    · intro h
      cases (listAny_cons p y ys).mp h with
      | inl hy => exact ⟨y, List.Mem.head ys, hy⟩
      | inr hys =>
        obtain ⟨x, hx, hpx⟩ := ih.mp hys
        exact ⟨x, List.Mem.tail y hx, hpx⟩
    · intro h
      obtain ⟨x, hmem, hpx⟩ := h
      cases hmem with
      | head => exact (listAny_cons p y ys).mpr (Or.inl hpx)
      | tail _ htail => exact (listAny_cons p y ys).mpr (Or.inr (ih.mpr ⟨x, htail, hpx⟩))

def listFilter {α : Type} (p : α → Bool) : List α → List α
  | [] => []
  | x :: xs => match p x with | true => x :: listFilter p xs | false => listFilter p xs

theorem listFilter_nil {α : Type} (p : α → Bool) : listFilter p [] = [] := rfl

theorem listFilter_mem_iff {α : Type} (p : α → Bool) (xs : List α) (x : α) :
    x ∈ listFilter p xs ↔ x ∈ xs ∧ p x = true := by
  induction xs with
  | nil =>
    constructor
    · intro h; cases h
    · intro h; cases h.1
  | cons y ys ih =>
    change x ∈ (match p y with | true => y :: listFilter p ys | false => listFilter p ys) ↔ _
    cases hy : p y with
    | true =>
      constructor
      · intro h
        cases h with
        | head => exact ⟨List.Mem.head ys, hy⟩
        | tail _ ht =>
          have ⟨hm, hp⟩ := ih.mp ht
          exact ⟨List.Mem.tail y hm, hp⟩
      · intro h
        cases h.1 with
        | head => exact List.Mem.head (listFilter p ys)
        | tail _ ht => exact List.Mem.tail y (ih.mpr ⟨ht, h.2⟩)
    | false =>
      constructor
      · intro h
        have ⟨hm, hp⟩ := ih.mp h
        exact ⟨List.Mem.tail y hm, hp⟩
      · intro h
        cases h.1 with
        | head => rw [hy] at h; cases h.2
        | tail _ ht => exact ih.mpr ⟨ht, h.2⟩

theorem listFilter_length_le {α : Type} (p : α → Bool) (xs : List α) :
    listLength (listFilter p xs) ≤ listLength xs := by
  induction xs with
  | nil => exact Nat.le_refl 0
  | cons y ys ih =>
    change listLength (match p y with | true => y :: listFilter p ys | false => listFilter p ys) ≤ 1 + listLength ys
    cases p y with
    | true =>
      change 1 + listLength (listFilter p ys) ≤ 1 + listLength ys
      exact nat_add_le_add_left ih 1
    | false =>
      exact Nat.le_trans ih (nat_le_add_left (listLength ys) 1)

def listMap {α β : Type} (f : α → β) : List α → List β
  | [] => []
  | x :: xs => f x :: listMap f xs

theorem listMap_length {α β : Type} (f : α → β) (xs : List α) :
    listLength (listMap f xs) = listLength xs := by
  induction xs with
  | nil => rfl
  | cons _ ys ih =>
    change 1 + listLength (listMap f ys) = 1 + listLength ys
    exact congrArg (1 + ·) ih

def listAppend {α : Type} : List α → List α → List α
  | [], ys => ys
  | x :: xs, ys => x :: listAppend xs ys

theorem listAppend_length {α : Type} (xs ys : List α) :
    listLength (listAppend xs ys) = listLength xs + listLength ys := by
  induction xs with
  | nil =>
    change listLength ys = 0 + listLength ys
    exact (Nat.zero_add _).symm
  | cons _ xs ih =>
    change 1 + listLength (listAppend xs ys) = (1 + listLength xs) + listLength ys
    rw [ih, Nat.add_assoc]

end SFT.EchoContributions.NatPrelude
