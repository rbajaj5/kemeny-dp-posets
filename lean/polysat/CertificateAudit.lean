import CertificateGap
import Lean

/-! Separate audit module. The proof never imports Lean's metaprogramming library. -/
open Lean Elab Command CertificateGap
open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
open SFT.Computation.DynamicProgrammingTrace

#check compatible_iff
#check check_iff
#check sat_iff_exists_check
#check decide_iff_exists_check
#check run_returns_certificate
#check observe_eq_iff
#check collision
#check no_trace_decider
#check no_certificate_decider
#check no_trace_selector
#check incompatible_prefix
#check cnfFuel_exact
#check fuel_bounds
#check two_clause_fuel

#print axioms compatible_iff
#print axioms check_iff
#print axioms sat_iff_exists_check
#print axioms decide_iff_exists_check
#print axioms run_returns_certificate
#print axioms observe_eq_iff
#print axioms collision
#print axioms no_trace_decider
#print axioms no_certificate_decider
#print axioms no_trace_selector
#print axioms incompatible_prefix
#print axioms cnfFuel_exact
#print axioms fuel_bounds
#print axioms two_clause_fuel

run_cmd do
  let env ← getEnv
  for modName in #[`SFT.EchoContributions.ResidualClauseMerging, `CertificateGap] do
    let some i := env.header.moduleNames.findIdx? (· == modName)
      | throwError "Missing module {modName}"
    let decls := env.header.moduleData[i]!.constants
    if decls.isEmpty then throwError "Empty module {modName}"
    for c in decls do
      let ax ← collectAxioms c.name
      if !ax.isEmpty then throwError "{c.name} uses axioms {ax}"
    logInfo m!"{modName}  {decls.size} declarations  {(decls.filter (·.isTheorem)).size} theorems  zero axioms"
