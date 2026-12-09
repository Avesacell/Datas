# Lean 4 Verified Analytics Metrics

## Question

Which properties of the metrics used in this portfolio can be proved for every possible input, rather than tested on examples?

## What is proved

| Theorem | Statement |
|---|---|
| `runningMax_length` | The running peak series has one value per price |
| `peak_le_runningMax` | The running peak never falls below its starting value |
| `price_le_runningMax` | No price exceeds its running peak, so drawdown is never positive |
| `tally_total` | Every record lands in exactly one cell of the confusion matrix |
| `flaggedCount_antitone` | Raising a decision threshold never flags more cases |

`Reported.lean` also checks the arithmetic consistency of the confusion matrix counts from the breast cancer project.

## Scope

The proofs cover these Lean definitions over natural numbers. They do not verify the Python or SQL code, and the reported counts are entered by hand from that project's results.

## Run it

```bash
lake build
```

Lean 4 only, with no Mathlib dependency.
