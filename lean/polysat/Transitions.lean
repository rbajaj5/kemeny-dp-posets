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

private theorem assoc0 {α : Type} (xs ys zs : List α) :
    xs ++ ys ++ zs = xs ++ (ys ++ zs) := by
  induction xs with
  | nil => rfl
  | cons x _ ih => exact congrArg (List.cons x) ih

private theorem nextX (i : Nat) : Y i < X (i+1) := Nat.le.step (Nat.le.step (Nat.le.refl))
private theorem nextY (i : Nat) : Y i < Y (i+1) := Nat.lt_succ_of_lt (nextX i)

private theorem row_free (i n v : Nat) (h : v < X i) :
    ∀ l ∈ row i n, l.1 ≠ v := by
  intro l hl
  cases hl with
  | head => exact Nat.ne_of_gt h
  | tail _ ht =>
    cases n with
    | zero => cases ht
    | succ n =>
      change l ∈ [(Y i,true)] at ht
      cases ht with
      | head => exact Nat.ne_of_gt (Nat.lt_succ_of_lt h)
      | tail _ he => cases he

private theorem rest_free (i n v : Nat) (h : v < Y i) : Fresh v (rest i n) := by
  induction n generalizing i with
  | zero => intro c hc; cases hc
  | succ n ih =>
    intro c hc l hl
    rw [rest] at hc
    cases hc with
    | head =>
      cases hl with
      | head => exact Nat.ne_of_gt h
      | tail _ ht => exact row_free (i+1) n v (Nat.lt_trans h (nextX i)) l ht
    | tail _ hm => exact ih (i+1) (Nat.lt_trans h (nextY i)) c hm l hl

private theorem links_free (i n v : Nat) (h : v < X i) : Fresh v (links i n) := by
  induction n generalizing i with
  | zero => intro c hc; cases hc
  | succ n ih =>
    intro c hc l hl
    have hA : v < (A i).1 := Nat.lt_succ_of_lt (Nat.lt_succ_of_lt h)
    have hB : v < (B i).1 := Nat.lt_succ_of_lt hA
    rw [links] at hc
    cases hc with
    | head =>
      cases hl with
      | head => exact Nat.ne_of_gt h
      | tail _ ht =>
        cases ht with
        | head => exact Nat.ne_of_gt hA
        | tail _ he => cases he
    | tail _ ht =>
      cases ht with
      | head =>
        cases hl with
        | head => exact Nat.ne_of_gt h
        | tail _ ht =>
          cases ht with
          | head => exact Nat.ne_of_gt hB
          | tail _ he => cases he
      | tail _ hr => exact ih (i+1) (Nat.lt_succ_of_lt hB) c hr l hl

private theorem active_pos (i n : Nat) : Positive (X i) (active i n) := by
  intro d hd
  obtain ⟨c,hc,rfl⟩ := memMapFrom (fun c => c ++ row i n) (cube i) d hd
  constructor
  · exact memAppendInr c _ _ (.head _)
  · intro h
    rcases memAppendOr c _ _ h with h | h
    · exact past i c hc (Nat.le_refl _) _ h rfl
    · cases h with
      | tail _ ht =>
        cases n with
        | zero => cases ht
        | succ n =>
          have aux (z : Nat) (w : Nat) (hh : (z,false) ∈ [(w,true)]) : False := by
            cases hh with
            | tail _ he => cases he
          exact aux (X i) (Y i) ht

private theorem pos_split (i : Nat) : Positive (Y i) (splitRows i) := by
  have item (c : Clause) (hc : c ∈ cube i) (z : Nat) :
      (Y i,true) ∈ c ++ [(Y i,true),(z,true)] ∧
      (Y i,false) ∉ c ++ [(Y i,true),(z,true)] := by
    refine ⟨memAppendInr _ _ _ (.head _), ?_⟩
    intro h
    rcases memAppendOr c _ _ h with h | h
    · exact past i c hc (Nat.le_succ _) _ h rfl
    · cases h with
      | tail _ ht =>
        cases ht with
        | tail _ he => cases he
  unfold Positive splitRows
  generalize he : cube i = cs
  have sub : ∀ c ∈ cs, c ∈ cube i := by rw [he]; exact fun _ h => h
  clear he
  induction cs with
  | nil => intro c hc; cases hc
  | cons c cs ih =>
    intro d hd
    change d ∈ (c ++ [(Y i,true), A i]) :: (c ++ [(Y i,true), B i]) :: _ at hd
    cases hd with
    | head => exact item c (sub c (.head _)) (4*i+3)
    | tail _ ht =>
      cases ht with
      | head => exact item c (sub c (.head _)) (4*i+4)
      | tail _ hr => exact ih (fun x hx => sub x (.tail _ hx)) _ hr

private theorem split_map (cs : List Clause) (f : Clause → Clause)
    (g : Clause → List Clause) (a b : Clause → Clause)
    (h : ∀ c ∈ cs, g (f c) = [a c, b c]) :
    (cs.map f).flatMap g = cs.flatMap (fun c => [a c, b c]) := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    change g (f c) ++ (cs.map f).flatMap g = _
    rw [h c (.head _), ih (fun x hx => h x (.tail _ hx))]
    rfl

private theorem split_eq (i n : Nat) :
    ((active i n).flatMap fun c => [[A i],[B i]].map fun d => dropLit (X i) c ++ d) =
      if n = 0 then cube (i+1) else splitRows i := by
  unfold active
  cases n with
  | zero =>
    rw [ite_eq_left rfl, cube]
    apply split_map
    intro c hc
    have hd : dropLit (X i) (row i 0) = [] := by
      change listFilter _ [(X i,true)] = []
      rw [listFilter, Nat.eqBSelf]
      rfl
    rw [dropRight _ _ _ (past i c hc (Nat.le_refl _)), hd, List.map_cons, List.map_cons, assoc0, assoc0]
    rfl
  | succ n =>
    rw [ite_eq_right (by intro h; cases h), splitRows]
    apply split_map
    intro c hc
    have hd : dropLit (X i) (row i (n+1)) = [(Y i,true)] := by
      have hne : Y i ≠ X i := Nat.ne_of_gt (Nat.lt_succ_self _)
      change listFilter _ [(X i,true),(Y i,true)] = _
      rw [listFilter, Nat.eqBSelf, listFilter, Nat.eqBNe _ _ hne]
      rfl
    rw [dropRight _ _ _ (past i c hc (Nat.le_refl _)), hd, List.map_cons, List.map_cons, assoc0, assoc0]
    rfl

private theorem join_map (cs : List Clause) (a b f g : Clause → Clause)
    (h : ∀ c ∈ cs, f (a c) = g (c ++ [A i]) ∧ f (b c) = g (c ++ [B i])) :
    ((cs.flatMap fun c => [a c,b c]).flatMap fun d => [f d]) =
      (cs.flatMap fun c => [c ++ [A i],c ++ [B i]]).map g := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    change f (a c) :: f (b c) :: ((cs.flatMap fun d => [a d,b d]).flatMap fun d => [f d]) =
      g (c ++ [A i]) :: g (c ++ [B i]) :: (cs.flatMap fun c => [c ++ [A i],c ++ [B i]]).map g
    rw [(h c (.head _)).1, (h c (.head _)).2, ih (fun x hx => h x (.tail _ hx))]

private theorem join_eq (i n : Nat) :
    ((splitRows i).flatMap fun c => [row (i+1) n].map fun d => dropLit (Y i) c ++ d) =
      active (i+1) n := by
  unfold active splitRows
  rw [cube]
  apply join_map (i := i) (f := fun d => dropLit (Y i) d ++ row (i+1) n)
  intro c hc
  have h := past i c hc (show X i ≤ Y i from Nat.le_succ _)
  have hd (z : Nat) (hz : Y i < z) :
      dropLit (Y i) (c ++ [(Y i,true),(z,true)]) = c ++ [(z,true)] := by
    rw [dropRight _ _ _ h]
    unfold dropLit
    rw [listFilter, Nat.eqBSelf, listFilter, Nat.eqBNe _ _ (Nat.ne_of_gt hz)]
    rfl
  exact ⟨congrArg (· ++ row (i+1) n) (hd _ (Nat.lt_succ_self (Y i))),
    congrArg (· ++ row (i+1) n) (hd _ (Nat.lt_succ_of_lt (Nat.lt_succ_self (Y i))))⟩

private theorem elimX (i n : Nat) (p q : List Clause) (e : p ++ q = active i n) :
    elimVar (X i) (p ++ rest i n ++ links i (n+1) ++ q) =
      (rest i n ++ links (i+1) n) ++ (if n = 0 then cube (i+1) else splitRows i) := by
  have hpq : Positive (X i) (p ++ q) := by rw [e]; exact active_pos i n
  have hn : Fresh (X i) [[A i], [B i]] := by
    intro c hc l hl
    have ha : X i < (A i).1 := Nat.lt_succ_of_lt (Nat.lt_succ_self _)
    cases hc with
    | head =>
      cases hl with
      | head => exact Nat.ne_of_gt ha
      | tail _ h => cases h
    | tail _ ht =>
      cases ht with
      | head =>
        cases hl with
        | head => exact Nat.ne_of_gt (Nat.lt_succ_of_lt ha)
        | tail _ h => cases h
      | tail _ h => cases h
  have h := pivot (X i) p q (rest i n) (links (i+1) n) [[A i], [B i]]
    (fun c hc => hpq c (memAppendInl _ _ _ hc))
    (fun c hc => hpq c (memAppendInr _ _ _ hc))
    (rest_free _ _ _ (Nat.lt_succ_self _))
    (links_free _ _ _ (Nat.lt_trans (Nat.lt_succ_self _) (nextX i))) hn
  rw [e, split_eq, assoc0 (p ++ rest i n) _ (links (i+1) n)] at h
  exact h

private theorem elimY (i n : Nat) :
    elimVar (Y i) ((rest i (n+1) ++ links (i+1) (n+1)) ++ splitRows i) =
      (rest (i+1) n ++ links (i+1) (n+1)) ++ active (i+1) n := by
  have hf : Fresh (Y i) (rest (i+1) n ++ links (i+1) (n+1)) := by
    intro c hc
    rcases memAppendOr (rest (i+1) n) _ _ hc with h | h
    · exact rest_free _ _ _ (nextY i) c h
    · exact links_free _ _ _ (nextX i) c h
  have hn : Fresh (Y i) [row (i+1) n] := by
    intro c hc
    cases hc with
    | head => exact row_free _ _ _ (nextX i)
    | tail _ h => cases h
  have h := pivot (Y i) [] (splitRows i) [] (rest (i+1) n ++ links (i+1) (n+1))
    [row (i+1) n] (by intro c hc; cases hc) (pos_split i) (by intro c hc; cases hc) hf hn
  rw [List.nil_append (splitRows i), join_eq] at h
  exact h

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
    rfl
  | succ n ih =>
    rw [pivots, elimAll, elimAll, elimAll, repeatPivot, elimX i (n+1) p q e,
      ite_eq_right (by intro h; cases h), elimY, show i+(n+1)+1 = i+1+n+1 by rw [Nat.add_right_comm i 1 n]; rfl]
    exact ih (i+1) [] (active (i+1) n) (List.nil_append _)

end KemenyAudit
