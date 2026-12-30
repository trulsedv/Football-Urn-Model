# Plan: a repo with only what is worth reviewing

A file stays only if you should review it now, if you should review it later, or if a command makes it. The rules of the model and the fitted parameters do not change. Each step is one pull request. This file replaces the earlier milestone plan and is deleted when the last step is done.

My estimate is that the scripts shrink from 6,100 lines to about 3,500, the book from 32,000 words to about 27,000, and the figures from 18 to about 11.

## 1. Fix errors, and add a licence: done

## 2. Remove what is not needed: done
The sections of appendix B have new numbers, since two of them are gone: B.3 is what the fit can recover (was B.4), B.4 the noisy signals (was B.5), B.5 the choices made by hand (was B.7), and B.6 the open questions (was B.8).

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
- The open questions in B.6.

Never worth reading: `results/`, the figure files and `uv.lock`. Commands make them.

## Decided
- The local `CLAUDE.md` is updated together with the steps.
