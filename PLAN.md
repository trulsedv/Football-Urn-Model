# Plan: make the repo easier to review

The goal is that you can review the book and the code by hand without reading more than necessary. The rules of the model and the fitted parameters do not change. Each step is one pull request, and no pull request both moves code and changes what it does. This file replaces `docs/milestone-plan.md` and is deleted when the last step is done.

## 1. Fix errors and remove what is outdated
- Delete `docs/milestone-plan.md`. It describes old rules and says that it wins over the book.
- 8.3: move the paragraph about the tempo pool back to the differences it is about.
- 8.2: home advantage gives 0.7% more red balls, but the red share only rises 0.4%.
- Book README: not every number can be reproduced. The code behind the table of the earlier xG rule in B.7 is gone.
- `simulate.py`: rewrite three functions so that the three ruff ignore comments can go.
- App: remove the words "h-marked red", which the book never uses.

## 2. Reorganize the scripts, without changing any result
- Move what several chapters use into `scripts/shared/`, such as the nine groups of matches, the simulated leagues and the figure style.
- Then give each chapter its own folder. No script imports from another chapter.
- Move `simulate_league.py` out of the package, since only the scripts use it.
- Add one command that runs every script in the right order. The random draws are fixed, so `git diff` afterwards shows whether any number in `results/` or the book's tables changed.
- Done when a full run gives exactly the same results as before.

## 3. Make the README a guide to the review
- Replace the table of 40 files with the reading order below, and one line per scripts folder.
- Replace "Done" on every chapter with a column for whether you have reviewed it.

## 4. Drop the rough fit
- Use the fitted parameters in chapters 5, 6 and 7. You then follow two sets of parameters, example and fitted, instead of three.
- Give the simulated teams the spread that the real estimates have, about 604 to 622 red balls. The fitted starting beliefs are too narrow for these tests.
- Remove B.3 and B.6, after moving what is still needed: why the skill pool has 1500 balls and where the searches start.
- Run B.4 again with λ = 3, the weight the real fit uses. This also shows whether the method can find the width of the starting beliefs, one of the open questions in B.8.
- The cost: chapters 5 to 7 get new numbers and new text, and must be run again if the parameters are ever fitted again.

## 5. Remove repetition
- B.1: remove the tables that show the same numbers as the figure in 4.9. They stay in `results/`.
- Describe each weakness in one place. Chapter 9 only lists them, with a pointer.

## 6. Your review
Read each chapter with the code that implements it. The scripts only make numbers and figures, so the command from step 2 can check that those can be made again.
1. Chapters 1 to 3.
2. Chapter 4, with `simulate.py` and `mechanics.py`.
3. Chapter 5 and A.1 to A.2, with `inference.py`.
4. Chapter 6 and A.3, with `prediction.py`.
5. Chapter 7, with `fitting.py` and `comparison.py`.
6. Chapters 8 and 9 and B.7 to B.8, with `data.py` and `league.py`.

## 7. The final test
- When you are happy with section 8.5, open the 2025/26 file, check it like the other seasons, and run the test once.
- Compare the model with Elo and the fixed rates, and put the result in chapter 8.

## Questions for you
- Step 4 is the largest step. Should it be done before your review? I suggest yes, since it removes about 3,100 words and roughly 500 lines of code.
- Do you use the database that `uv run simulate-league` makes? If not, it goes in step 2.
- Can the 32 merged branches and the October files in `output/` be deleted?
- May I update your local `CLAUDE.md`? It describes the old xG rule and points to the milestone plan.
- The repo is public but has no licence. Do you want one?
