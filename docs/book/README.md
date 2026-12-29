# The urn model of football

*Theory, mechanics and inference*

This folder holds the book, one file per chapter. It is the source of truth for the model: the rules, the reasoning behind them, the inference and the fit to real data.

## Chapters

| # | Chapter | File | Status |
| --- | --- | --- | --- |
| 1 | Introduction | – | Not started |
| 2 | A theory of football | – | Not started |
| 3 | From theory to model | – | Not started |
| 4 | Model mechanics | [04-model-mechanics.md](04-model-mechanics.md) | Done |
| 5 | Inference | [05-inference.md](05-inference.md) | Draft, from before the game state |
| 6 | Prediction | [06-prediction.md](06-prediction.md) | Draft, from before the game state |
| 7 | Fitting method | [07-fitting-method.md](07-fitting-method.md) | Draft, from before the game state |
| 8 | Fitting to real data | [08-fitting-to-real-data.md](08-fitting-to-real-data.md) | Draft (stub: planned sections) |
| 9 | Known limitations | – | Not started |
| A | Appendix: computation | [A-computation.md](A-computation.md) | Draft, from before the game state |
| B | Appendix: data and checks | [B-data-and-checks.md](B-data-and-checks.md) | B.1 to B.3 done |
| C | Appendix: symbols | [C-symbols.md](C-symbols.md) | Draft |

Every chapter is a draft until its milestone in [the milestone plan](../milestone-plan.md) is done. Then every claim in it is backed by a figure or table that the code produced, and the status here becomes Done.

## Conventions

- **No values in the theory.** The formulas of chapters 4 to 7 are written in symbols and hold for any parameter values. Chapter 4 also gives example values, so that the game can be played. Fitted values first appear in chapter 8.
- **What, not how.** The theory chapters say what is computed. Appendix A says how it is computed exactly and cheaply.
- **Every number is reproducible.** Every number in the book comes from a command listed in the code map of the root README.
- **A report, not a recipe.** The method is given in enough detail that a careful reader could reproduce it with some work. Every detail that can change a result is kept, and the rest is left to the code.
