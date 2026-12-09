namespace AnalyticsProofs

structure Confusion where
  truePos : Nat
  falseNeg : Nat
  falsePos : Nat
  trueNeg : Nat

def Confusion.total (c : Confusion) : Nat :=
  c.truePos + c.falseNeg + c.falsePos + c.trueNeg

def Confusion.add (c : Confusion) : Bool → Bool → Confusion
  | true, true => { c with truePos := c.truePos + 1 }
  | true, false => { c with falseNeg := c.falseNeg + 1 }
  | false, true => { c with falsePos := c.falsePos + 1 }
  | false, false => { c with trueNeg := c.trueNeg + 1 }

def tally : List (Bool × Bool) → Confusion
  | [] => ⟨0, 0, 0, 0⟩
  | (actual, flagged) :: rest => (tally rest).add actual flagged

theorem Confusion.total_add (c : Confusion) (actual flagged : Bool) :
    (c.add actual flagged).total = c.total + 1 := by
  cases actual <;> cases flagged <;> simp only [Confusion.add, Confusion.total] <;> omega

theorem tally_total (records : List (Bool × Bool)) :
    (tally records).total = records.length := by
  induction records with
  | nil => rfl
  | cons record rest ih =>
    cases record with
    | mk actual flagged =>
      simp only [tally, Confusion.total_add, List.length_cons, ih]

def flaggedCount (threshold : Nat) (scores : List Nat) : Nat :=
  scores.countP (fun score => decide (threshold ≤ score))

theorem flaggedCount_antitone (low high : Nat) (h : low ≤ high) (scores : List Nat) :
    flaggedCount high scores ≤ flaggedCount low scores := by
  induction scores with
  | nil => simp [flaggedCount]
  | cons score rest ih =>
    simp only [flaggedCount, List.countP_cons, decide_eq_true_eq] at ih ⊢
    split <;> split <;> omega

end AnalyticsProofs
