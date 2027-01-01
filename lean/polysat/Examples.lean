-- Appended by replay.py after the verified release body.
-- These finite evaluations use the actual upstream definitions.
namespace KemenyAudit
open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim

def tieCNF (k : Nat) (linksFirst : Bool) : List Clause :=
  let chain := (List.range k).map fun i =>
    let x := 4 * i + 1
    let left := if i == 0 then [] else [(x - 3, false)]
    let right := if i + 1 == k then [] else [(x + 1, true)]
    left ++ [(x, true)] ++ right
  let links := (List.range k).flatMap fun i =>
    let x := 4 * i + 1
    [[(x, false), (x + 2, true)], [(x, false), (x + 3, true)]]
  if linksFirst then links ++ chain else chain ++ links

def checkGrowth (k : Nat) : Bool :=
  let cs := tieCNF k false
  let vs := varList cs
  let cut := elimAll (vs.take (3 * k - 2)) cs
  let ctrl := tieCNF k true
  listLength vs == 7 * k - 2 &&
  listLength cut == 2^k && fsize cut == k * 2^k &&
  sweepFuel vs cs == (6*k + 4) * 2^k + 15*k*k - 9*k - 1 &&
  sweepFuel (varList ctrl) ctrl == (20*k*k + 9*k - 8) &&
  polyDecide cs && polyDecide ctrl

-- Pivot-only filtering leaves this nonpivot tautology in the output.
example : elimVar 1 [[(1,true), (2,true)], [(1,false), (2,false)]] =
    [[(2,true), (2,false)]] := by decide

-- A short calculation by kernel reduction plus a larger executable comparison.
set_option maxRecDepth 8192 in
set_option maxHeartbeats 2000000 in
theorem two_edges : checkGrowth 2 = true := by decide
#print axioms two_edges
#guard (List.range 10).all fun i => checkGrowth (i + 1)
#eval (List.range 10).map fun i =>
  let cs := tieCNF (i + 1) false
  (i + 1, sweepFuel (varList cs) cs)
end KemenyAudit
