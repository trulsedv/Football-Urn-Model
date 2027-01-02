# The urn model of football

*Theory, mechanics and inference*

This folder holds the book, one file per chapter. It is the source of truth for the model: the rules, the reasoning behind them, the inference and the fit to real data.

## Chapters

| # | Chapter | File | Reviewed by the author |
| --- | --- | --- | --- |
| 1 | Introduction | [01-introduction.md](01-introduction.md) | No |
| 2 | A theory of football | [02-theory.md](02-theory.md) | No |
| 3 | From theory to model | [03-theory-to-model.md](03-theory-to-model.md) | No |
| 4 | Model mechanics | [04-model-mechanics.md](04-model-mechanics.md) | No |
| 5 | Inference | [05-inference.md](05-inference.md) | No |
| 6 | Prediction | [06-prediction.md](06-prediction.md) | No |
| 7 | Fitting method | [07-fitting-method.md](07-fitting-method.md) | No |
| 8 | Fitting to real data | [08-fitting-to-real-data.md](08-fitting-to-real-data.md) | No |
| 9 | Known limitations | [09-limitations.md](09-limitations.md) | No |
| A | Appendix: computation | [A-computation.md](A-computation.md) | No |
| B | Appendix: data and checks | [B-data-and-checks.md](B-data-and-checks.md) | No |
| C | Appendix: symbols | [C-symbols.md](C-symbols.md) | No |
| D | Appendix: inference from goals | [D-inference-from-goals.md](D-inference-from-goals.md) | No |

The last column says which chapters the author has reviewed. Chapter 8 uses the validation season until the review is finished, and then the final test on the test season is added.

## Conventions

- The theory has no values. The formulas of chapters 4 to 7 are written in symbols and hold for any parameter values. Chapter 4 also gives example values, so that the game can be played. The fitted values come from chapter 8, and the tests in chapters 5 and 6 and in appendix B use them too.
- The theory chapters say what is computed, and appendix A says how it is computed exactly and cheaply.
- The numbers can be reproduced with `uv run python -m scripts.run_all`. The exceptions are what was tried during development (appendix B.5), the test with a larger match urn in section 8.2 and the earlier run mentioned in appendix B.6.
- The book is a report, not a recipe. The method is given in enough detail that a careful reader could reproduce it with some work. Every detail that can change a result is kept, and the rest is left to the code.
