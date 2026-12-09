namespace AnalyticsProofs

def runningMax : Nat → List Nat → List Nat
  | _, [] => []
  | peak, price :: rest => max peak price :: runningMax (max peak price) rest

theorem runningMax_length (peak : Nat) (prices : List Nat) :
    (runningMax peak prices).length = prices.length := by
  induction prices generalizing peak with
  | nil => rfl
  | cons price rest ih => simp [runningMax, ih]

theorem peak_le_runningMax (peak : Nat) (prices : List Nat) :
    ∀ m ∈ runningMax peak prices, peak ≤ m := by
  induction prices generalizing peak with
  | nil =>
    intro m hm
    simp [runningMax] at hm
  | cons price rest ih =>
    intro m hm
    simp only [runningMax, List.mem_cons] at hm
    cases hm with
    | inl h => omega
    | inr h =>
      have := ih (max peak price) m h
      omega

theorem price_le_runningMax (peak : Nat) (prices : List Nat) :
    ∀ pair ∈ prices.zip (runningMax peak prices), pair.1 ≤ pair.2 := by
  induction prices generalizing peak with
  | nil =>
    intro pair h
    simp [runningMax] at h
  | cons price rest ih =>
    intro pair h
    simp only [runningMax, List.zip_cons_cons, List.mem_cons] at h
    cases h with
    | inl h =>
      subst h
      exact Nat.le_max_right peak price
    | inr h => exact ih (max peak price) pair h

end AnalyticsProofs
