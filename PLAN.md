# Plan: a repo with only what is worth reviewing

A file stays only if you should review it now, if you should review it later, or if a command makes it. The rules of the model and the fitted parameters do not change. Each step is one pull request. This file replaces the earlier milestone plan and is deleted when the last step is done.

My estimate is that the scripts shrink from 6,100 lines to about 3,500, the book from 32,000 words to about 27,000, and the figures from 18 to about 11.

## 1. Fix errors, and add a licence: done

## 2. Remove what is not needed
What stays, because you use it:
- The theoretical numbers next to the simulated ones: B.1 with its tables, 4.9, the first test in 5.9, and 6.5. They show that the theory, the simulator and the inference describe the same game. 6.5 has a simulator of its own today, and will use `simulate.py` instead, so that it tests the code you review.
- B.5, which shows what is reasonable to expect from the inference. It is run again with the fitted parameters, and 5.10 points to it.

What goes, and why the book can do without it:
- The rough fit (B.3) and the test of how many skill levels are needed. The fitted parameters replace it in chapters 5 to 7. The start values of the searches and the reason for 1500 balls are kept. B.7 says that a rough fit was used during development, to make sure that the model was able to fit the data.
- B.6. Its script already tests the inference and the predictions together, with the fitted parameters. It replaces the separate tests in 5.11 and 6.6.
- The two-team test in 5.9 and the averaged league in 5.10. The league figure in 5.10 and the table in 5.11 show the same more strictly.
- The commands `uv run simulate` and `uv run simulate-league`, and the code only they use.
- The script for the tempo pool, which the model does not use, and the table of the earlier xG rule. A few sentences in B.7 say what was tried.

What gets shorter:
- B.2: one table and one figure that show why the game state is in the rules, instead of four large figures.
- B.4: run again with λ = 3 and the fitted parameters. This also shows whether the method can find the width of the starting beliefs, an open question in B.8.
- Weaknesses: each is described in one place, and chapter 9 only lists them.
- Appendix C also gives the name each parameter has in the code, so `parameters/README.md` can go.

The cost: chapters 5 to 7 and appendices B.4 and B.5 get new numbers and new text. If a conclusion changes, I stop and tell you.

## 3. Reorganize what is left
- About a dozen scripts, named by what they check, and one folder for what they share.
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

## Decided
- The local `CLAUDE.md` now has the present xG rule. Its lines about the milestone plan and the commands are updated in the steps that remove them.
