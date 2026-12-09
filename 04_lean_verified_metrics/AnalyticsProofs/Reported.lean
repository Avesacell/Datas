import AnalyticsProofs.Classification

namespace AnalyticsProofs

def logisticRegression : Confusion := ⟨208, 4, 36, 321⟩

def supportVectorMachine : Confusion := ⟨208, 4, 22, 335⟩

theorem logistic_covers_cohort : logisticRegression.total = 569 := rfl

theorem svm_covers_cohort : supportVectorMachine.total = 569 := rfl

theorem logistic_malignant_count :
    logisticRegression.truePos + logisticRegression.falseNeg = 212 := rfl

theorem logistic_meets_sensitivity_target :
    98 * (logisticRegression.truePos + logisticRegression.falseNeg)
      ≤ 100 * logisticRegression.truePos := by decide

theorem svm_fewer_false_alarms :
    supportVectorMachine.falsePos < logisticRegression.falsePos := by decide

end AnalyticsProofs
