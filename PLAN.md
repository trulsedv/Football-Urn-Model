# Plan: a repo with only what is worth reviewing

A file stays only if you should review it now, if you should review it later, or if a command makes it. The rules of the model and the fitted parameters do not change. Each step is one pull request. This file replaces `docs/milestone-plan.md` and is deleted when the last step is done.

My estimate is that the scripts shrink from 6,100 lines to about 2,500, the book from 32,000 words to about 24,000, and the figures from 18 to about 9.

## 1. Fix errors
- Delete `docs/milestone-plan.md`. It describes old rules and says that it wins over the book.
- 8.3: move the paragraph about the tempo pool back to the differences it is about.
- 8.2: home advantage gives 0.7% more red balls, but the red share only rises 0.4%.
- `simulate.py`: rewrite three functions so that the three ruff ignore comments can go.
- App: remove the words "h-marked red", which the book never uses.

## 2. Remove what is not needed
What goes, and why the book can do without it:
- The rough fit (B.3) and the test of how many skill levels are needed. The fitted parameters replace it in chapters 5 to 7. The start values of the searches and the reason for 1500 balls are kept.
- B.6. Its script already tests the inference and the predictions together, with the fitted parameters. It replaces the separate tests in 5.11 and 6.6.
- B.1 and its formulas for averages over the match urns. The fitted model can play the ten seasons many times instead, and be measured by the same code as the real matches.
- One of the two tests of the formulas, 4.9 and 6.5. The one that is left uses the simulator you review, not the second one hidden in a script.
- The two-team test in 5.9 and the averaged league in 5.10. The league figure in 5.10 and the table in 5.11 show the same more strictly.
- B.5, about noisy signals. Chapter 1 gets one number from the league test instead.
- The script for the tempo pool, which the model does not use, and the table of the earlier xG rule. A few sentences in B.7 say what was tried.

What gets shorter:
- B.2: one table and one figure that show why the game state is in the rules, instead of four large figures.
- B.4: run again with λ = 3 and the fitted parameters. This also shows whether the method can find the width of the starting beliefs, an open question in B.8.
- Weaknesses: each is described in one place, and chapter 9 only lists them.
- Appendix C also gives the name each parameter has in the code, so `parameters/README.md` can go.

The cost: chapters 5 to 7 and section 8.3 get new numbers and new text. If a conclusion changes, I stop and tell you.

## 3. Reorganize what is left
- About nine scripts, named by what they check, and one folder for what they share.
- One command runs them all. `git diff` then shows whether any number changed.
- README: a short guide with the reading order below, instead of the table of 40 files.
- Book README: a column for whether you have reviewed the chapter, instead of "Done".
- Done when a full run gives the same numbers as after step 2.

## 4. Your review
Read each chapter with the code that implements it.
1. Chapters 1 to 3.
2. Chapter 4, with `simulate.py` and `mechanics.py`.
3. Chapter 5 and appendix A, with `inference.py`.
4. Chapter 6, with `prediction.py`.
5. Chapter 7, with `fitting.py` and `comparison.py`.
6. Chapters 8 and 9 and appendix B, with `data.py` and `league.py`.

## 5. The final test
- When you are happy with section 8.5, open the 2025/26 file, check it like the other seasons, and run the test once.
- Compare the model with Elo and the fixed rates, and put the result in chapter 8.

## 6. For later
- The scripts that check the model. A wrong check would give false confidence, so read what each one compares with what. The tables and figures need less care.
- `app.py`. It only shows the game, and no result depends on it.
- The open questions in B.8.

Never worth reading: `results/`, the figure files and `uv.lock`. Commands make them.

## Questions for you
- Is there anything in the list in step 2 that you want to keep? B.5 is the one I am least sure about, since you pointed to it at the start.
- Do you use `uv run simulate` or `uv run simulate-league`? If not, both can go. The app and the scripts play matches without them.
- Can the 32 merged branches and the October files in `output/` be deleted?
- May I update your local `CLAUDE.md`? It describes the old xG rule and points to the milestone plan.
- The repo is public but has no licence. Do you want one?
