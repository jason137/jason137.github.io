Plan: is the market without the AI trade like the 1970s?
========================================================

| Item | Detail |
|---|---|
| Question | Strip out the AI trade: do stocks look like the 1970s after inflation? |
| Approach | Bound the answer: subtraction (floor on AI's effect) and a lagged RLS hedge (ceiling) |
| Status | Stock bounds and growth chart built and written up; the claim survives in weak form only |
| Related | Bounded-accounting test of the growth claim: `../../kalman/docs/plan.md` (Phases 1 to 4) |

Result (Nov 2022 to Oct 2026, after inflation, per year)
--------------------------------------------------------

| Rest of the market | Floor (subtraction) | Ceiling (hedge, span 60; spans 24 and 120) |
|---|---|---|
| S&P 500 without the Mag7 | +10.5% | -0.7% (0.0%, -1.0%) |
| Equal-weight S&P 500 | +8.7% | -3.6% (-2.7%, -4.0%) |
| Six sectors with little AI | +7.4% | -1.2% (+0.1%, -2.0%) |

S&P 500 +15.0%; Mag7 +28.4%; 1970s S&P at the same point -7.0%.

Growth (2023 Q1 to 2026 Q1, percent a year): GDP 2.7, without AI-related
investment 2.3; in 2025, 2.1 against 1.5. Inflation averaged 3.2, latest 2.7.
Direct effect only.

Work
----

| ID | Description | Status |
|---|---|---|
| Q1 | Subtraction: index without the Mag7, prior-month weights walked back from today's | ✅ |
| Q2 | Hedge: lagged RLS of the rest on the Mag7, returns above Treasury bills | ✅ |
| Q3 | Three definitions of the rest; hedge at three spans | ✅ |
| Q4 | One figure against the 1970s; draft post `../../stagflation.md` | ✅ |
| Q7 | Growth chart: GDP growth minus the Fed Board's AI-investment contribution (net of imports), beside inflation | ✅ |
| Q5 | Wire the post into `build/build.sh` and `index.md` (owner: Jason to approve) | Open |
| Q6 | Remove the unused `figures/stag2_misery.png` (owner: Jason) | Open |

Open: findings from scratch checks, not yet built (TODO next session)
---------------------------------------------------------------------

Central channel = wealth effect. Scratch script (not in repo) gave:

| Check | Result |
|---|---|
| Five-factor lagged RLS of the rest of the market (AI, rates, credit, dollar, commodities) | AI +3.8, credit +5.2, rates -2.3, other +1.8 points a year; with AI given first claim on shared movement, AI +10.7 |
| Split at Jan 2025 | Credit +8.8 a year in 2023-24 (AI debt about 1% of issuance, correlation with AI -0.17); +1.4 in 2025-26 (correlation +0.67) |
| Wealth effect | AI-linked wealth $8.9tn to $28.3tn; at 2 to 4 cents per dollar, 0.1 to 0.9 points of growth a year (spending range from memory, to verify) |

| ID | Description | Status |
|---|---|---|
| W1 | Build factor attribution (both orderings) and the sub-period split into the repo | Open |
| W2 | Growth chart with wealth-effect floor and ceiling bars on top of direct investment | Open |
| W3 | Verify the spending-per-dollar-of-wealth range against a cited source | Open |
| W4 | Rewrite the post around the wealth effect | Open |

Tried and dropped
-----------------

| Idea | Why dropped |
|---|---|
| Misery index (unemployment plus inflation) | Cannot be separated from AI's influence |
| Hedge ratio from NVIDIA earnings days only | Measures one-day reactions to surprises, not a multi-year effect; rotation biases it down; 16 days |
| Treating the hedge ratio as the single unknown | The Mag7's no-AI return, the basket, and the straight-line form all matter too |

Limits
------

- The bounds bracket zero; prices alone do not place the truth between them.
- Hedge span was chosen after seeing three values; all three are reported.
- The growth chart is a floor on AI's effect, like subtraction; no ceiling exists for it yet.
- The Fed file ends 2026 Q1 and does not update.

Escalation triggers
-------------------

| Trigger | Escalation |
|---|---|
| The range must be narrowed | Evidence from outside prices: profit growth after inflation outside the AI names, against the change in valuations |
| A reader objects that the Mag7 is too narrow a basket | Wider named basket (needs index weights beyond Yahoo's top ten) |
| Growth data needed past 2026 Q1 | Recompute the contributions from national-accounts series with the Fed note's formula (series IDs to be confirmed, not guessed) |
| A ceiling is wanted for growth | Wealth-effect and multiplier ranges: the full test in the kalman plan |
