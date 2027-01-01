import SFT.EchoContributions.ResidualClauseMerging
import Lean
open Lean Elab Command
run_cmd do
  let env ← getEnv
  let modName := `SFT.EchoContributions.ResidualClauseMerging
  let some i := env.header.moduleNames.findIdx? (· == modName)
    | throwError "Missing module {modName}"
  for c in env.header.moduleData[i]!.constants do
    let ax ← collectAxioms c.name
    if !ax.isEmpty then throwError "{c.name} uses axioms {ax}"
    if c.isTheorem then logInfo m!"{c.name}"
