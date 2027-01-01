import Counterexample
import Lean

/-! Independent inspection of the compiled proof. No proof module imports this file.
The traversal checks every local declaration, including private and generated ones.
For PolySatElim, replay.py compares the names reported here to the Zenodo receipt. -/
open Lean Elab Command KemenyAudit

#check kemeny_counterexample
#check no_polynomial_sweep_bound
#print axioms two_edges
#print axioms cut_zero
#print axioms pool_eq
#print axioms input_bounds
#print axioms run_block
#print axioms cut_eq_cube
#print axioms cut_semantics
#print axioms fuel_lower_bound
#print axioms kemeny_counterexample
#print axioms no_polynomial_sweep_bound

run_cmd do
  let env ← getEnv
  let target := `SFT.EchoContributions.PolySatElim
  let natModule := `SFT.EchoContributions.NatPrelude
  let localModules := #[`Examples, `Basis, `Input, `Pivot, `Cube, `Transitions, `Growth, `Counterexample]
  let mut total := 0
  for modName in #[target, natModule] ++ localModules do
    let some i := env.header.moduleNames.findIdx? (· == modName)
      | throwError "Missing module {modName}"
    let decls := env.header.moduleData[i]!.constants
    if decls.isEmpty then throwError "Empty module {modName}"
    for c in decls do
      if modName == target then
        if !(c.isTheorem && target.isPrefixOf (privateToUserName c.name)) then continue
        logInfo m!"receipt {c.name}"
      let ax ← collectAxioms c.name
      if !ax.isEmpty then throwError "{c.name} uses axioms {ax}"
    if modName == natModule && decls.size != 150 then
      throwError "Unexpected NatPrelude declaration count {decls.size}"
    if modName != target then
      logInfo m!"{modName}  {decls.size} declarations  {(decls.filter (·.isTheorem)).size} theorems  zero axioms"
    if localModules.contains modName then total := total + decls.size
  logInfo m!"Kemeny total  {total} declarations  zero axioms"
