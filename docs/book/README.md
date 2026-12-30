# The urn model of football

*Theory, mechanics and inference*

This folder holds the book, one file per chapter. It is the source of truth for the model: the rules, the reasoning behind them, the inference and the fit to real data.

## Chapters

| # | Chapter | File | Status |
| --- | --- | --- | --- |
| 1 | Introduction | [01-introduction.md](01-introduction.md) | Done |
| 2 | A theory of football | [02-theory.md](02-theory.md) | Done |
| 3 | From theory to model | [03-theory-to-model.md](03-theory-to-model.md) | Done |
| 4 | Model mechanics | [04-model-mechanics.md](04-model-mechanics.md) | Done |
| 5 | Inference | [05-inference.md](05-inference.md) | Done |
| 6 | Prediction | [06-prediction.md](06-prediction.md) | Done |
| 7 | Fitting method | [07-fitting-method.md](07-fitting-method.md) | Done |
| 8 | Fitting to real data | [08-fitting-to-real-data.md](08-fitting-to-real-data.md) | Done, with the validation season in place of the test season until the author's review |
| 9 | Known limitations | [09-limitations.md](09-limitations.md) | Done |
| A | Appendix: computation | [A-computation.md](A-computation.md) | Done |
| B | Appendix: data and checks | [B-data-and-checks.md](B-data-and-checks.md) | Done |
| C | Appendix: symbols | [C-symbols.md](C-symbols.md) | Done |

Done means that every claim in the chapter is backed by a figure or table that the code produced, or is stated as an assumption.

## Conventions

- The theory has no values. The formulas of chapters 4 to 7 are written in symbols and hold for any parameter values. Chapter 4 also gives example values, so that the game can be played. The fitted values come from chapter 8, and the tests in chapters 5 and 6 and in appendix B use them too.
- The theory chapters say what is computed, and appendix A says how it is computed exactly and cheaply.
- The numbers can be reproduced with the commands listed in the code map of the root README. The only exception is what appendix B.7 says was tried during development, since that code is only in the git history.
- The book is a report, not a recipe. The method is given in enough detail that a careful reader could reproduce it with some work. Every detail that can change a result is kept, and the rest is left to the code.
