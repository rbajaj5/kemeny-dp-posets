import SFT.EchoContributions.PolySatElim

/-!
What can be read from the concrete ResidualClauseMerging trace?

All constructors, the checker, the trace evaluator and the SAT predicate below
are upstream definitions. The negative results restrict exactly which arguments
an observer receives. In particular, the checker has access to more information.
-/

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
open SFT.Computation.DynamicProgrammingTrace

namespace CertificateGap

abbrev SAT (cs : List Clause) : Prop := ∃ b, satAll b cs

/-- With prefixes, retain the *same* compatibility condition on the two sides. -/
theorem compatible_iff (ps : List Assignment) (cs : List Clause) :
    (∃ b, (∀ a ∈ ps, Extends a b) ∧ satAll b cs) ↔
    ∃ b, (∀ a ∈ ps, Extends a b) ∧
      cnfCertificate_check (canonicalizePrefixes ps cs) b = true := by
  constructor
  · rintro ⟨b, hb, h⟩
    exact ⟨b, hb, (cnf_certificate_transport ps cs b hb).mp h⟩
  · rintro ⟨b, hb, h⟩
    exact ⟨b, hb, (cnf_certificate_transport ps cs b hb).mpr h⟩

/-- With no prefixes, verification tests precisely the supplied assignment. -/
theorem check_iff (cs : List Clause) (b : Assignment) :
    cnfCertificate_check cs b = true ↔ satAll b cs :=
  (cnf_certificate_transport [] cs b (by intro a ha; cases ha)).symm

/-- Quantifying the candidate gives a proposition about SAT. -/
theorem sat_iff_exists_check (cs : List Clause) :
    SAT cs ↔ ∃ b, cnfCertificate_check cs b = true := by
  constructor
  · rintro ⟨b, h⟩
    exact ⟨b, (check_iff cs b).mpr h⟩
  · rintro ⟨b, h⟩
    exact ⟨b, (check_iff cs b).mp h⟩

/-- A separate Boolean decider already exists in v0.3.0. This is a semantic
equivalence and makes no comparison between the two programs' costs. -/
theorem decide_iff_exists_check (cs : List Clause) :
    polyDecide cs = true ↔ ∃ b, cnfCertificate_check cs b = true :=
  (decide_iff cs).trans (sat_iff_exists_check cs)

-- The constructor's rules, tasks, actual run result, certificate and fuel.
-- Neither the summary registry nor the candidate is a field of this tuple.
abbrev TraceData := List Rule × List Task × Option Table × Table × Nat

def observe (cs : List Clause) : TraceData :=
  (cnfRulesOf cs, cnfTasksOf cs, run (cnfRulesOf cs) [] (cnfTasksOf cs),
   cnfCertificate cs, cnfFuel cs)

/-- The real run succeeds and returns the index table even on UNSAT inputs. -/
theorem run_returns_certificate (cs : List Clause) :
    run (cnfRulesOf cs) [] (cnfTasksOf cs) = some (cnfCertificate cs) :=
  cnfRun_finished cs

private theorem map_keys {α : Type} (f : String → α) (i : Nat) (xs ys : List Clause)
    (h : listLength xs = listLength ys) :
    (registryGo i xs).map (fun p => f p.1) =
    (registryGo i ys).map (fun p => f p.1) := by
  induction xs generalizing i ys with
  | nil =>
    cases ys with
    | nil => rfl
    | cons y ys =>
      rw [listLength_nil, listLength_cons', Nat.add_comm] at h
      cases h
  | cons x xs ih =>
    cases ys with
    | nil =>
      rw [listLength_cons', listLength_nil, Nat.add_comm] at h
      cases h
    | cons y ys =>
      rw [listLength_cons', listLength_cons', Nat.add_comm 1 (listLength xs),
        Nat.add_comm 1 (listLength ys)] at h
      exact congrArg (List.cons (f (encNat i))) (ih (i+1) ys (Nat.succ.inj h))

/-- The entire tuple distinguishes two summary lists exactly when their
clause counts differ. This concerns the concrete constructor only. -/
theorem observe_eq_iff (xs ys : List Clause) :
    observe xs = observe ys ↔ listLength xs = listLength ys := by
  constructor
  · intro h
    have hc : listLength (cnfCertificate xs) = listLength (cnfCertificate ys) :=
      congrArg (fun t : TraceData => listLength t.2.2.2.1) h
    rw [cnfCertificate_size, cnfCertificate_size] at hc
    exact hc
  · intro h
    have hr : cnfRulesOf xs = cnfRulesOf ys :=
      map_keys (fun k => (k, ([] : List String), k)) 0 xs ys h
    have hc : cnfRowsOf xs = cnfRowsOf ys :=
      map_keys (fun k => (k, k)) 0 xs ys h
    unfold observe cnfCertificate cnfFuel cnfTasksOf
    rw [hr, hc]

def positive : Clause := [(0, true)]
def negative : Clause := [(0, false)]
def yesCNF : List Clause := [positive, [(1, true)]]
def noCNF : List Clause := [positive, negative]

private theorem no_model : ¬ SAT noCNF := by
  intro h
  have bad : false = true := (decide_iff noCNF).mpr h
  cases bad

/-- Both inputs also survive a genuine canonicalization pass at the empty
assignment. The same candidate is accepted for one and rejected for the other. -/
theorem collision :
    pendingCanonicalize [] yesCNF = yesCNF ∧ pendingCanonicalize [] noCNF = noCNF ∧
    observe yesCNF = observe noCNF ∧ SAT yesCNF ∧ ¬ SAT noCNF ∧
    cnfCertificate_check yesCNF [(0,true),(1,true)] = true ∧
    cnfCertificate_check noCNF [(0,true),(1,true)] = false :=
  ⟨rfl, rfl, (observe_eq_iff _ _).mpr rfl,
    (sat_iff_exists_check _).mpr ⟨[(0,true),(1,true)], rfl⟩, no_model, rfl, rfl⟩

/-- No postprocessing of these data alone can decide SAT, even with no time limit. -/
theorem no_trace_decider :
    ¬ ∃ readout : TraceData → Bool, ∀ cs, readout (observe cs) = true ↔ SAT cs := by
  rintro ⟨readout, correct⟩
  obtain ⟨_, _, heq, hy, hn, _⟩ := collision
  have accept := (correct yesCNF).mpr hy
  rw [heq] at accept
  exact hn ((correct noCNF).mp accept)

/-- In particular, even a successful terminal table is insufficient by itself. -/
theorem no_certificate_decider :
    ¬ ∃ readout : Table → Bool, ∀ cs, readout (cnfCertificate cs) = true ↔ SAT cs := by
  rintro ⟨readout, correct⟩
  exact no_trace_decider ⟨fun t => readout t.2.2.2.1, correct⟩

/-- Even if the checker gets the original clauses, the tuple alone cannot
supply a single candidate that works for every satisfiable formula. -/
theorem no_trace_selector :
    ¬ ∃ pick : TraceData → Assignment, ∀ cs, SAT cs →
      cnfCertificate_check cs (pick (observe cs)) = true := by
  rintro ⟨pick, succeeds⟩
  have hp := succeeds [positive] ((sat_iff_exists_check _).mpr ⟨[(0,true)], rfl⟩)
  have hn := succeeds [negative] ((sat_iff_exists_check _).mpr ⟨[(0,false)], rfl⟩)
  rw [(observe_eq_iff [negative] [positive]).mpr rfl] at hn
  apply no_model
  refine ⟨pick (observe [positive]), ?_⟩
  intro c hc
  cases hc with
  | head => exact (check_iff _ _).mp hp _ (.head _)
  | tail _ h =>
    cases h with
    | head => exact (check_iff _ _).mp hn _ (.head _)
    | tail _ empty => cases empty

/-- Forgetting prefix compatibility can make an UNSAT input appear to pass.
The prefix discharges x, then an incompatible assignment satisfies ¬x. -/
theorem incompatible_prefix :
    ¬ SAT noCNF ∧ ¬ Extends [(0,true)] [(0,false)] ∧
    canonicalizePrefixes [[(0,true)]] noCNF = [negative] ∧
    cnfCertificate_check (canonicalizePrefixes [[(0,true)]] noCNF) [(0,false)] = true := by
  refine ⟨no_model, ?_, rfl, rfl⟩
  intro h
  have bad : some false = some true := h 0 true rfl
  cases bad

/-- The sum of the successive table lengths starting with an empty table. -/
def triangle : Nat → Nat
  | 0 => 0
  | n+1 => n + triangle n

private theorem runFuel_exact (ts : List Task) (rs : List Rule) (tab : Table) :
    runFuel ts rs tab =
      listLength ts * (2 + ruleScanCost rs + listLength tab) + triangle (listLength ts) := by
  induction ts generalizing tab with
  | nil => rw [runFuel_nil, listLength_nil, Nat.zero_mul]; rfl
  | cons t ts ih =>
    rw [runFuel_cons, ih, listAppend_length1, listLength_cons', Nat.add_comm 1,
      ← Nat.add_assoc (2 + ruleScanCost rs) (listLength tab) 1,
      Nat.mul_succ, Nat.succ_mul, triangle]
    let u := 2 + ruleScanCost rs + listLength tab
    let m := listLength ts
    change u + (m * u + m + triangle m) = (m * u + u) + (m + triangle m)
    rw [Nat.add_assoc (m * u) m, ← Nat.add_assoc u, Nat.add_comm u (m * u)]

/-- Exact value of the defined counter, independent of literal content. -/
theorem cnfFuel_exact (cs : List Clause) :
    let n := listLength cs
    cnfFuel cs = n * (2 + n) + triangle n := by
  unfold cnfFuel
  rw [runFuel_exact, cnfTasksOf_length, cnfRuleScanCost_eq, listLength_nil, Nat.add_zero]

/-- The smaller expression in the source comment omits the table charge.
The larger, formally proved bound holds on the same inputs. -/
theorem fuel_bounds (cs : List Clause) (h : 2 ≤ listLength cs) :
    let n := listLength cs
    n * (2 + n) < cnfFuel cs ∧ cnfFuel cs ≤ 2 * n + 2 * (n * n) := by
  refine ⟨?_, cnfFuel_bound cs⟩
  rw [cnfFuel_exact]
  apply Nat.lt_add_of_pos_right
  cases he : listLength cs with
  | zero => rw [he] at h; cases h
  | succ n =>
    rw [he] at h
    exact Nat.lt_of_lt_of_le (Nat.le_of_succ_le_succ h) (Nat.le_add_right n (triangle n))

theorem two_clause_fuel : cnfFuel yesCNF = 9 ∧ cnfFuel noCNF = 9 := ⟨rfl, rfl⟩

end CertificateGap
