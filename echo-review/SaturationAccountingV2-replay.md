# SaturationAccountingV2 · Lean verification log

**PASS · 74 of 74 theorem names matched. Every theorem had zero axiom dependencies.**

1 January 2027 · [Zenodo v0.5.0](https://zenodo.org/records/25874030) · [Source at the recorded commit](https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/eae8e718f79cf42e17ba4e24a228b778855391aa/model/SFT/EchoContributions/SaturationAccountingV2.lean) · [Published receipt](https://zenodo.org/records/25874030/files/04_SaturationAccountingV2.receipt.json?download=1) · [Echo architecture](README.md)

This check covers compilation, kernel replay and axiom dependencies of the deposited module. It makes no claim about completeness or runtime.

## Results

| Check | Observed result |
|---|---|
| Source identity | Zenodo, the receipt SHA-256 and the Git source agree. The target was compiled unchanged. |
| Clean builds | Direct Lean and Lake each built the target and its 68 SFT imports from source. |
| Theorem inventory | Exactly 74 distinct names matched both receipt lists. These include 71 human-facing theorems, two generated equation theorems and one private generated theorem. |
| Axiom check | Lean returned `#[]` for all 154 module declarations, including all 74 theorems. |
| Dependency traversal | Starting at the 74 theorems, a separate traversal reached 418 constants through types and values. No axiom declaration or unresolved name was encountered. |
| Kernel replay | `leanchecker -v` passed on both builds. `leanchecker --fresh -v` also replayed the direct build and imports in a fresh kernel environment. |
| Export check | The theorem-scoped export contained all 74 roots and zero axiom entries. Five checker runs accepted it. |

The receipt gives a total of 154 declarations and lists 80 individual declaration names. All 80 were present. Its separate theorem list contains the full 74 names. The audit enumerated Lean’s compiled declarations first and then compared the names to the receipt.

## Input and binary fingerprints

```text
Lean (version 4.35.0, x86_64-unknown-linux-gnu, commit eb6cafb7290e8bd5f2937522d8d804f58f02bafc, Release)
Module           SFT.EchoContributions.SaturationAccountingV2
Git commit       eae8e718f79cf42e17ba4e24a228b778855391aa
SHA-256
Zenodo source    deaaf7edf1998393e65914f24c30ba80f1028d16aa375b02c6a1c591b2ff0c17
Zenodo receipt   31343c4a9fc60b703705be746bdf5ae4156ee9a0f4d8825a57490d0960379e33
NatPrelude       bbf5d064757bf20da54cd5b7edc20f8d5c4ea6869f4583aa7b32077201b4a7f2
Receipt .olean   6c147c85d335bddde2b5b8acfe760146ac6675953f9c8bab3e2efe7acfaad532
Direct .olean    6b591b8801f6aa0a58fdc26ff82df8c3377b9764762e151f43d9faace3075f36
Lake .olean      126e0e810e39f937565f5dd3322198f2483661718405aa3cde29047be58018a8
Theorem export   70bdac1694e48904322e0fbb83b661e44cd7909c3f0b3153eb36053e0ccf0228
```

The local compiled hashes differ from the receipt. Both clean builds give the same theorem names and axiom sets. The two local theorem exports are byte-for-byte identical. The Lake build reported 16 unused-variable warnings in the target and no errors.

The recorded Git tree lacks `model/SFT/EchoContributions/NatPrelude.lean`. The [recovered file](../lean/polysat/NatPrelude.lean) matches three complete copies at sequences 8573989, 8864093 and 9245890 in the [earlier public trace](https://zenodo.org/records/25848114). The same three copies were confirmed in the [Git trace at the recorded commit](https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/blob/eae8e718f79cf42e17ba4e24a228b778855391aa/papers/echo-contributions/SaturationAccountingV2.trace.json.gz). No prebuilt SFT modules were used.

## Per-theorem output

The lines below come from the separate Lean inspection module, sorted by full name. `#[]` is the empty array. The final line counts the whole module and the dependencies reachable from the theorem roots.

```text
theorem SFT.EchoContributions.SaturationAccountingV2.Core.addSat axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.boundStep axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.caseSplitUnsat axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.chainAbsorb axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.chainClosure axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.forceRead axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.identitySum axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.notLeOne axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.oneLeUnitOfVal axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.oneNotLeZero axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.scaleSat axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.succInj2 axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Core.twoStepBound axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.StepSeq.brecOn axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.addLeAddRight axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.addReorder axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.appendCons axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.coefSumAppend axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.coefSumCons axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.coefSumGeCoeff axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.divBudget axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.evalBridge axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.fireCountBound axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.lhsBudget axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.lhsEvalAppend axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.lhsEvalCons axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.lhsEvalNil axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.mapAppend axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.mapCons axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.memConsCases axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.nat_zero_le axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.notMemNil axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.predLeSelf axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.satBudgetBound axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.satPreservesValid axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.satRowBudget axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.stepSumEq axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.subLeSelf axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.succInj axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.succNeZero axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.sumNatAppend axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.sumNatCons axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.termEvalBounded axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.valb.eq_1 axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.CpSat.valbLeOne axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.addCoeffsLen axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.addCoeffsNil2 axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.addReorder axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.aggEq axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.aggLenOr axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.aggLhsEq axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.aggLoopCons axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.aggLoopNil axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.aggSumEq axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.evalBridge axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.lhsListAdd axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.lhsListNil axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.lhsListNil2 axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.mapNil axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.nat_zero_le axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.notSuccLeSelf axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.predLeSelf axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.subLeSelf axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.succInj axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.succNeZero axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.sumNatAdd axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.sumNatCons axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.sumNatNil axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.termEvalBounded axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.valb.eq_1 axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.valbLeOne axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.windowCert axioms=#[]
theorem SFT.EchoContributions.SaturationAccountingV2.Rac.windowClashNoSat axioms=#[]
theorem _private.SFT.EchoContributions.SaturationAccountingV2.0.SFT.EchoContributions.SaturationAccountingV2.CpSat.valb.match_1.eq_1 axioms=#[]
census theorems=74 declarations=154 reachable=418 axioms=0
```

## Export and replay

The export includes transitive dependencies. Its 147 theorem entries include the 74 roots. The remaining entries are dependencies. Checker totals vary with how each tool counts grouped declarations.

```text
leanexport 3.1.0    186 definitions, 147 theorems, 31 inductive groups, 0 axioms
lean4lean               checked 364 declarations
leanchecker-paranoid    Lean default kernel accepts the solution
con-leche               con-leche: accepted 364 declarations (--verified)
con-ron                 con-ron: accepted 364 declarations (--verified)
nanoda_bin              Checked 435 declarations with no errors
```

## How to repeat the check

Use a clean checkout of [the recorded revision](https://github.com/MettaMazza/SFT-v4-LEAN-VERIFIED/tree/eae8e718f79cf42e17ba4e24a228b778855391aa/model) and the pinned Lean 4.35.0 toolchain. In its `model` directory, place the linked `NatPrelude.lean` in `SFT/EchoContributions/`. Check both source hashes above. Save the inspection block below as `Verify.lean` in `model`. The inspection module is separate from the published proof.

```sh
lake build SFT.EchoContributions.SaturationAccountingV2
lake env leanchecker -v SFT.EchoContributions.SaturationAccountingV2
lake env lean -j1 -DwarningAsError=true Verify.lean > census.log
grep '^theorem ' census.log | LC_ALL=C sort
tail -1 census.log
```

To check the result against the downloaded receipt, keep its Zenodo filename and run this block in the same directory with Python 3.

```python
import json, re
from pathlib import Path

receipt = json.loads(Path("04_SaturationAccountingV2.receipt.json").read_bytes())
rows = Path("census.log").read_text().splitlines()
names = [m[1] for row in rows if (m := re.fullmatch(r"theorem (\S+) axioms=#\[\]", row))]
assert len(names) == len(set(names)) == 74
assert sorted(names) == sorted(receipt["theorems"])
assert len(receipt["theorem_axioms"]) == 74
assert sorted(names) == sorted(t["name"] for t in receipt["theorem_axioms"] if t["axioms"] == [])
print("PASS", len(names))
```

For the export, the 74 theorem names came from the compiled census. They were passed in sorted order to `leanexport` after the module name and `--`. The exported theorem names were decoded and checked for all 74 roots before running the five checkers. This export covers the theorem roots and their dependencies only.

<details>
<summary>Lean inspection module used for both builds</summary>

```lean
import SFT.EchoContributions.SaturationAccountingV2
import Lean

open Lean Elab Command

set_option maxHeartbeats 0 in
run_cmd do
  let env := (← getEnv).setExporting false
  let modName := `SFT.EchoContributions.SaturationAccountingV2
  let some i := env.header.moduleNames.findIdx? (· == modName)
    | throwError "Module missing"
  let decls := env.header.moduleData[i]!.constants
  let mut roots := #[]
  for c in decls do
    let some current := env.find? c.name
      | throwError "Unresolved declaration {c.name}"
    let ax ← collectAxioms c.name
    unless ax.isEmpty do throwError "{c.name} uses {ax}"
    if c.isTheorem then
      unless current.isTheorem && !current.isUnsafe && !current.isPartial do
        throwError "Unexpected theorem metadata for {c.name}"
      roots := roots.push c.name
      IO.println s!"theorem {c.name.toString} axioms={ax}"
    else
      IO.println s!"other {c.name.toString} axioms={ax}"
  unless roots.size == 74 && decls.size == 154 do
    throwError "Unexpected census {roots.size}/{decls.size}"
  let mut seen : NameSet := {}
  let mut pending := roots
  while !pending.isEmpty do
    let n := pending.back!
    pending := pending.pop
    if seen.contains n then continue
    seen := seen.insert n
    let some c := env.find? n
      | throwError "Missing dependency {n}"
    match c with
    | .axiomInfo _ => throwError "Axiom found at {n}"
    | _ =>
      for dep in c.getUsedConstantsAsSet do
        if !seen.contains dep then pending := pending.push dep
  IO.println s!"census theorems={roots.size} declarations={decls.size} reachable={seen.toList.length} axioms=0"
```

</details>
