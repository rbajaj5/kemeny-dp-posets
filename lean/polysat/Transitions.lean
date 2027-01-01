import Pivot
import Cube

open SFT.EchoContributions.ResidualClauseMerging SFT.EchoContributions.PolySatElim
namespace KemenyAudit

/-! Stage i starts with all choices from the first i pairs, each followed
by a selector and, unless it is the last one, a continuation. The release
puts new resolvents at the end. At stage zero the active clause is first. -/

def active (i n : Nat) : List Clause :=
  (cube i).map fun c => c ++ row i n

def splitRows (i : Nat) : List Clause :=
  (cube i).flatMap fun c =>
    [c ++ [(Y i,true), A i], c ++ [(Y i,true), B i]]

private theorem past (i : Nat) (c : Clause) (hc : c ∈ cube i)
    {v : Nat} (hv : X i ≤ v) : ∀ l ∈ c, l.1 ≠ v := by
  intro l hl
  exact Nat.ne_of_lt (Nat.lt_of_lt_of_le (cube_lt i c hc l hl) hv)

private theorem row_free (i n v : Nat) (h : v < X i) :
    ∀ l ∈ row i n, l.1 ≠ v := by
  intro l hl
  unfold X at h
  cases n <;> simp [row, X, Y] at hl <;> first
    | subst l; simp; omega
    | rcases hl with rfl | rfl <;> simp <;> omega

private theorem rest_free (i n v : Nat) (h : v < Y i) : Fresh v (rest i n) := by
  induction n generalizing i with
  | zero => simp [Fresh, rest]
  | succ n ih =>
    intro c hc l hl
    rw [rest] at hc
    rcases List.mem_cons.mp hc with rfl | hm
    · rcases List.mem_cons.mp hl with rfl | ht
      · exact Nat.ne_of_gt h
      · exact row_free (i+1) n v (by unfold Y at h; unfold X; omega) l ht
    · exact ih (i+1) (by unfold Y at *; omega) c hm l hl

private theorem links_free (i n v : Nat) (h : v < X i) : Fresh v (links i n) := by
  induction n generalizing i with
  | zero => simp [Fresh, links]
  | succ n ih =>
    intro c hc l hl
    simp only [links, List.mem_cons] at hc
    rcases hc with rfl | rfl | ht
    · simp [A] at hl
      unfold X at *
      rcases hl with rfl | rfl <;> simp <;> omega
    · simp [B] at hl
      unfold X at *
      rcases hl with rfl | rfl <;> simp <;> omega
    · exact ih (i+1) (by unfold X at *; omega) c ht l hl

private theorem active_pos (i n : Nat) : Positive (X i) (active i n) := by
  intro d hd
  obtain ⟨c,hc,rfl⟩ := List.mem_map.mp hd
  constructor
  · exact List.mem_append.mpr (.inr (.head _))
  · intro h
    rcases List.mem_append.mp h with h | h
    · exact past i c hc (Nat.le_refl _) _ h rfl
    · cases n <;> simp [row] at h

private theorem pos_split (i : Nat) : Positive (Y i) (splitRows i) := by
  intro d hd
  obtain ⟨c,hc,hd⟩ := List.mem_flatMap.mp hd
  have ht : (Y i, false) ∉ c := fun h =>
    past i c hc (show X i ≤ Y i by unfold X Y; omega) _ h rfl
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hd
  rcases hd with rfl | rfl <;> simp [ht, A, B]

private theorem flatCongr {α β : Type} (cs : List α) (f g : α → List β)
    (h : ∀ a ∈ cs, f a = g a) : cs.flatMap f = cs.flatMap g := by
  exact congrArg List.flatten (List.map_congr_left h)

private theorem split_eq (i n : Nat) :
    ((active i n).flatMap fun c => [[A i],[B i]].map fun d => dropLit (X i) c ++ d) =
      if n = 0 then cube (i+1) else splitRows i := by
  unfold active
  rw [List.flatMap_map]
  have hne : Y i ≠ X i := by unfold X Y; omega
  cases n with
  | zero =>
    rw [ite_eq_left rfl, cube]
    apply flatCongr
    intro c hc
    rw [dropRight _ _ _ (past i c hc (Nat.le_refl _))]
    simp [row, dropLit, listFilter, Nat.eqBSelf]
  | succ n =>
    rw [ite_eq_right (Nat.succ_ne_zero _), splitRows]
    apply flatCongr
    intro c hc
    rw [dropRight _ _ _ (past i c hc (Nat.le_refl _))]
    simp [row, dropLit, listFilter, Nat.eqBSelf, Nat.eqBNe _ _ hne]

private theorem join_eq (i n : Nat) :
    ((splitRows i).flatMap fun c => [row (i+1) n].map fun d => dropLit (Y i) c ++ d) =
      active (i+1) n := by
  unfold active splitRows
  rw [List.flatMap_assoc, cube, List.map_flatMap]
  apply flatCongr
  intro c hc
  have h := past i c hc (show X i ≤ Y i by unfold X Y; omega)
  have ha : 4*i + 3 ≠ Y i := by unfold Y; omega
  have hb : 4*i + 4 ≠ Y i := by unfold Y; omega
  simp only [List.flatMap_cons, List.map_cons, List.map_nil, List.flatMap_nil,
    dropRight _ _ _ h]
  simp [dropLit, listFilter, Nat.eqBSelf, A, B, Nat.eqBNe _ _ ha, Nat.eqBNe _ _ hb]

private theorem elimX (i n : Nat) (p q : List Clause) (e : p ++ q = active i n) :
    elimVar (X i) (p ++ rest i n ++ links i (n+1) ++ q) =
      (rest i n ++ links (i+1) n) ++ (if n = 0 then cube (i+1) else splitRows i) := by
  have hpq : Positive (X i) (p ++ q) := by rw [e]; exact active_pos i n
  have hn : Fresh (X i) [[A i], [B i]] := by simp [Fresh, X, A, B]
  have h := pivot (X i) p q (rest i n) (links (i+1) n) [[A i], [B i]]
    (fun c hc => hpq c (List.mem_append.mpr (.inl hc)))
    (fun c hc => hpq c (List.mem_append.mpr (.inr hc)))
    (rest_free _ _ _ (by unfold X Y; omega)) (links_free _ _ _ (by unfold X; omega)) hn
  rw [e, split_eq] at h
  simpa only [List.append_assoc, links, List.map_cons, List.map_nil, List.cons_append,
    List.nil_append] using h

private theorem elimY (i n : Nat) :
    elimVar (Y i) ((rest i (n+1) ++ links (i+1) (n+1)) ++ splitRows i) =
      (rest (i+1) n ++ links (i+1) (n+1)) ++ active (i+1) n := by
  have hf : Fresh (Y i) (rest (i+1) n ++ links (i+1) (n+1)) := by
    intro c hc
    rcases List.mem_append.mp hc with h | h
    · exact rest_free _ _ _ (by unfold Y; omega) c h
    · exact links_free _ _ _ (by unfold X Y; omega) c h
  have hn : Fresh (Y i) [row (i+1) n] := by
    intro c hc
    obtain rfl := List.mem_singleton.mp hc
    exact row_free _ _ _ (by unfold X Y; omega)
  have h := pivot (Y i) [] (splitRows i) [] (rest (i+1) n ++ links (i+1) (n+1))
    [row (i+1) n] (by simp [Positive]) (pos_split i) (by simp [Fresh]) hf hn
  simp only [List.nil_append, join_eq] at h
  simpa only [rest, List.map_cons, List.map_nil, List.cons_append, List.nil_append,
    List.append_assoc] using h

/-- The pool repeats every continuation variable. Its second turn is idle. -/
theorem repeatPivot (v : Nat) (cs : List Clause) :
    elimVar v (elimVar v cs) = elimVar v cs :=
  skipPivot _ _ (noV_elimVar v cs)

/-- Run the chain in the actual pool order, allowing the active clauses at
either end. There are i completed selectors and n+1 still to process. -/
theorem run_block (i n : Nat) (p q : List Clause) (e : p ++ q = active i n) :
    elimAll (pivots i n) (p ++ rest i n ++ links i (n+1) ++ q) = cube (i+n+1) := by
  induction n generalizing i p q with
  | zero =>
    rw [pivots, elimAll, elimX i 0 p q e, elimAll]
    simp [rest, links]
  | succ n ih =>
    rw [pivots, elimAll, elimAll, elimAll, repeatPivot, elimX i (n+1) p q e,
      ite_eq_right (Nat.succ_ne_zero _), elimY, show i+(n+1)+1 = i+1+n+1 by omega]
    simpa only [List.nil_append] using ih (i+1) [] (active (i+1) n) (List.nil_append _)

end KemenyAudit
