import SFT.EchoContributions.PolySatElim

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
namespace KemenyAudit

/-! Pair i has a selector X, a continuation Y, and two ballot bits A and B.
The generator in Examples.lean and these definitions index pairs from zero. -/

def X (i : Nat) := 4*i + 1
def Y (i : Nat) := 4*i + 2
def A (i : Nat) : Literal := (4*i + 3, true)
def B (i : Nat) : Literal := (4*i + 4, true)

/-- All clauses choosing one ballot literal per pair, in generation order. -/
def cube : Nat → List Clause
  | 0 => [[]]
  | i+1 => (cube i).flatMap fun c => [c ++ [A i], c ++ [B i]]

def Fresh (v : Nat) (cs : List Clause) : Prop := ∀ c ∈ cs, ∀ l ∈ c, l.1 ≠ v
def Positive (v : Nat) (cs : List Clause) : Prop :=
  ∀ c ∈ cs, (v,true) ∈ c ∧ (v,false) ∉ c

/-- An active chain row, with n further rows remaining. -/
def row (i n : Nat) : Clause :=
  (X i, true) :: (if n = 0 then [] else [(Y i,true)])

def rest (i : Nat) : Nat → List Clause
  | 0 => []
  | n+1 => ((Y i,false) :: row (i+1) n) :: rest (i+1) n

def links (i : Nat) : Nat → List Clause
  | 0 => []
  | n+1 => [(X i,false), A i] :: [(X i,false), B i] :: links (i+1) n

def pivots (i : Nat) : Nat → List Nat
  | 0 => [X i]
  | n+1 => X i :: Y i :: Y i :: pivots (i+1) n

end KemenyAudit
