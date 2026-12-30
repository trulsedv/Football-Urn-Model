# Milestone plan: the urn model of football

## Goal

The finished product is the book, plus code that checks every claim the book makes. The book is the main delivery,
because it is the record of what was done and found. Each milestone delivers one part of the book together with the
code that implements and checks it.

Every claim is checked on simulated data, where the true answer is known. On real Premier League data, the end goal is
to show that the model is usable: its probabilities are calibrated, and it predicts results better than fixed
league-wide result rates and about as well as Elo. The test uses one season, so it gives an indication and not a proof.
Proving an edge over bookmakers or Elo is not a goal, because it would take more seasons of xG data than exist.

## Revision, 29 December 2026

M1 and M2 are open again, because the game state, which team leads or that the score is level, is to be part of the
model. M1 was done, and M2 was written but not merged. Appendix B.6 then showed that shots in the Premier League change
with the game state: the leading team takes a smaller share of the shots, and its shots have a higher xG. The number of
shots hardly changes. The new shot urn of #14, merged the same day, also has to be carried into M2.

M1 now adds the game state to the rules of chapter 4 in two places. When the teams draw to decide who shoots, the
leading team draws a few balls fewer than the other team. Whether the shot is a big or an ordinary chance is then
decided by one ball from a new urn, the *chance urn*, where a red ball gives a big chance. If the shooting team leads,
the chance urn holds some extra red balls. The margin in the draw for who shoots no longer decides this. The number of
balls fewer, the chance urn's red balls and the extra red balls are parameters to be fitted. The tempo urn, the match
urns and the shot urn are used as before.

These rules were chosen by fitting several sets of rules roughly to the 27 cells of appendix B.6 and to the spread of
the xG values. The three sets without a split between big and ordinary chances could not give a realistic spread. The
team in the lead has often drawn a good match urn, which also raises its share of the shots and its xG, so the
comparison with the 27 cells must include this.

Chapter 4, its simulator and appendices B.1 and B.4 are redone with these rules in a new pull request. The rough fit,
and everything else chosen from data so far, is redone with only the training seasons, 2014/15 to 2023/24. This includes
the size of the skill pool, which is chosen again as part of the rough fit. In this way the validation season, 2024/25,
and the test season, 2025/26, stay unseen.

M2 is redone after M1 is merged. The inference must take the game state at each shot into account, and all its tests are
run again. This is done in #12, and #13 (appendix B.5) is then updated to match.

The later milestones follow from this. The formulas of M3 must follow the game state through the match, and any new
parameters are included in M4 and M5. The game state is a fixed part of the model, so no version without it is made or
compared.

M4, M5 and M6 are also changed to follow the note on training, validation and test, which is now section 7.9 of the book.

The way of working is changed too, so that the project moves faster. The next section describes it.

## How the work is done

The agent carries out M1 to M8 in order, without waiting for a review of each milestone and without asking the author.
It makes the choices the milestones leave open, and gives each choice and its reason in the milestone's pull request.
When a milestone is done, the agent merges its pull request and goes on to the next. If a milestone cannot be completed
as described, the pull request says what was tried and what the result was. The agent then finds the best way forward
and goes on.

Quality comes before speed. No result is cut short to save time.

Everything is kept as small as possible, so that the author has no more to review than necessary. The book holds only
what a reader needs to understand the model and trust its results, and the code only what the book and the library use.
Text, results and scripts that are no longer needed are removed.

The most important thing about the text of the book is that it is complete, consistent and without redundancies. It
follows one line of argument in a natural order: each conclusion is argued for, and what comes next builds on it.
Explanations of the mathematics give every step and no more concepts than necessary. The text is concise, proper prose,
where the first sentence of each paragraph tells the reader what to expect. The agent revises it before it is merged.

The order of chapters 4 to 8 is kept, and so is what each of them is about. The appendices have no fixed structure, and
the agent arranges them so that they make sense to read: what something builds on comes before it, so the real data by
game state (B.6 today) comes before the rough fit that is compared with it (B.1 today). This plan uses the
appendix numbers from before M1 was redone. Since then, B.4 is B.1, B.6 is B.2, B.1 is B.3, B.2 is B.4, and B.3 is
covered by chapter 5.

Where documents disagree, the newer text applies, and the older text is corrected or removed. This plan is the newest.
What counts is when the text was written, not when the file was last changed, since a file can hold both old and new
text.

The code follows [the coding preferences](../preferences.md) as far as possible. Where they say to discuss something
first, the agent does not stop. If it has to break a preference, it chooses the simplest solution and lists it in the
summary for the review.

The rules of the model must be possible to play by hand with urns and balls. The parameter values need not be practical
to play with, so they are chosen by how well the model fits, even when that means drawing many balls.

The parameters of the model are fitted and not locked. This also applies to values that today's code and book treat as
fixed, such as the 6 balls each team draws to decide who shoots. The only exception is a parameter that the data cannot
determine, such as the number of rounds, which the fit would increase without limit. Such a parameter is fixed, and the
book and the summary say which ones are fixed and why.

Nothing is hidden from the author. Weak results, failed attempts, doubts and known errors are reported as plainly as the
good results, and so is everything that was removed or left out. The summary mentions each of them in a sentence, with a
link to the pull request that has the details.

The one thing left for after the review is the final test. Until then, chapter 8 shows the comparison of M6 on the
validation season, so the author can read the complete book and see the whole method working. It ends with a
recommendation of which hyperparameters and which design to use in the final test, for the author to agree to. If the
test season had been used before the review, changes made after seeing its result would be fitted to it, and it would no
longer show how the model predicts matches it has not seen.

The author starts with a short summary of the results, the choices made and everything that went wrong or was left out.
The book comes next, and then the code where more detail is wanted. The agent makes the changes that follow from the
review, runs the final test once and adds its result to chapter 8.

## What every milestone delivers

- **Book:** the milestone's chapter, where every claim is backed by a figure or table that the code produced.
- **Code:** the code implements those sections, its docstrings cite them, and it is listed in the code map.
- **Check:** a script, run with one command, confirms that the numbers in the chapter are the ones the code produces.
- **Status:** a chapter is marked as a draft until its milestone is done, and then as done.
- **Review:** the evidence stands next to the claims in the chapter. Every "done when" item is something you can see, not
  something you have to judge.
- **Pull request:** names, for each figure and table, the script that produced it and the command that runs it.
- **Merged:** everything is merged to main before the next milestone starts, so open work is never stacked more than
  one pull request deep.
- **Size:** the smallest version that proves the point.

## Overview

| # | Milestone | Book | What you look at when it is done |
| --- | --- | --- | --- |
| M0 | Clear the stack | – | Main holds all work; every chapter marked as a draft |
| M1 | Model mechanics (reopened) | Ch. 4, B.1, B.4, B.6 | Formula next to simulation, and the Premier League next to the rough fit, also by game state |
| M2 | Inference (reopened) | Ch. 5, A.1–A.2 | Each team's true red balls against the estimate and its band |
| M3 | Prediction | Ch. 6, A.3 | Formula against simulation for a few matchups; calibration on simulated seasons |
| M4 | Fitting method | Ch. 7, B.2 | True parameters against the fitted ones, from many starts |
| M5 | Fit to real data | Ch. 8 (fit) | Fitted parameters; model against the Premier League |
| M6 | The final test | Ch. 8 (results) | Urn model against fixed rates and Elo on held-out real results |
| M7 | The complete book | Ch. 1–3, 9, C | The book reads from start to end |
| M8 | A usable library | – | Predict a match in a few lines, from the README |

M1 to M4, except M1C and M1D, need no real data. M6 is where the project's end goal is met or not.

## M0. Clear the stack

- **Work:** merge #5, #6 and #8 in that order, as they are, without reviewing their content. Mark every chapter and
  appendix "Draft, not verified", both in the status table of `docs/book/README.md` and at the top of each chapter
  file. Close issue #4, and point issue #7 to this plan.
- **Done when:** main holds chapters 4–7, appendices A–C and the season simulator, every chapter carries the draft
  mark, main is the only branch, and no pull requests are open.

## M1. Model mechanics (chapter 4, appendices B.1, B.4 and B.6)

The evidence is two sets of tables, one table for each observable step of chapter 4 (shots, home share of shots, xG of a shot, goals), with its mean, standard deviation and skewness (and for M1A and M1B also the probabilities of the result) for nine kinds of matchup: three levels of the two teams' combined strength, each with the home team weaker, as strong and stronger. Section 4.8 shows the formulas (M1A) next to the simulation (M1B) in a figure, with the numbers in appendix B.4. Both use example parameters, and the two should agree. Appendix B.1 puts the Premier League (M1C) next to the formulas with the rough-fit parameters (M1D), and the two should roughly match.

Appendix B.1 uses the same data as appendix B.6, and also compares the rough fit with the 27 cells, where the matches
are split by which team leads. Appendix B.6 shows only real data, without the model, and its conclusion is updated to
the new rules.

- **M1A, formulas:** chapter 4's formulas, combined over the match urns that each matchup's skill pools can give,
  for the example parameters in `parameters/example.json`.
- **M1B, simulation:** the simulator plays the same example parameters many times. Done when the simulated column matches the
  formula column within the simulation's own wobble.
- **M1C, Premier League data:** the real values of the same quantities, with the matches grouped into the nine matchups
  by the teams' final points. The data is that of appendix B.6: the training seasons, 2014/15 to 2023/24, from the
  archive.
- **M1D, rough fit:** parameters chosen so the model's mean, spread and skew roughly match the Premier League. The
  parameter choices are settled here: how much the game state changes, the skill pool size and shot urns that can give
  nearly every xG of real shots. Done when the rough-fit column is filled, the rough fit is shown next to the 27 cells,
  and B.1's values come from one command and are written to `parameters/rough_fit.json`.

## M2. Inference (chapter 5, appendix A.1–A.2)

The inference is a calculation, not a random process, so the check is whether it finds a truth that was planted in
simulated matches.

- **M2A, a tiny case:** two teams and a handful of simulated matches. Done when a figure shows the estimates moving the
  right way towards the planted skills.
- **M2B, a full season:** twenty teams whose red balls change over the season, from the season simulator. Done when a
  figure per team shows the true red balls as a line and the estimate with its uncertainty band, and the true line
  mostly sits inside the band.

## M3. Prediction (chapter 6, appendix A.3)

- **M3A, formula against simulation:** for a few matchups, such as strong against weak and two even teams, the
  formulas give expected shots, xG and the chances of home win, draw and away win, from given skills. Each matchup is
  simulated about a million times with the same skills. Done when a table shows formula and simulation side by side,
  agreeing within the simulation's wobble.
- **M3B, calibration on simulated seasons:** as in M2B, but before each match the outcome is also predicted from the
  current skill estimates. The predictions are put into bins (for example all home wins predicted at 40–45%), and each
  bin is compared with how often that outcome happened. Simulated seasons are run until the bins hold enough matches.
  This checks the averaging over each team's skill distribution, and whether the uncertainty bands of M2B are the right
  width: bands too narrow give predictions that are too sure. Nothing is tuned here; the drift σ is the one the
  simulation used. Done when a figure shows predicted against observed for every bin, close to the diagonal.

## M4. Fitting method (chapter 7, appendix B.2)

- **Work:** chapter 7's error function and search, run on simulated data with known parameters, about the size of the
  real Premier League data, from many random starting points.
- **Done when:** a table shows, for each parameter, the true value next to the spread of the fitted values across the
  starts. A tight spread means the parameter can be trained; a wide spread means the data cannot pin it down, and it
  is fixed instead. A figure shows the error falling as the search runs, and a figure shows the error rising as each
  parameter is moved away from the truth. The error at the fitted parameters is about the error at the true ones.
  The study also reports what the validation season can tell apart, and the accuracy $d$ of the test in M6.

## M5. Fit to real data (chapter 8, first part)

- **Work:** the search of M4 on the real Premier League seasons, giving the actual parameters, including σ. The
  parameters are fitted on the training seasons, and the validation season chooses λ. The handling of shots with an xG
  of 0.00 is settled here.
- **Data:** Understat is down, so its shots come from copies made by others. These are the known ones:
  - [worldfootballR_data](https://github.com/JaseZiv/worldfootballR_data), the archive used today: 2014/15 to 2023/24,
    and the first half of 2024/25.
  - [xGTables](https://www.xgtables.io/understat-data/): 2017/18 to 2025/26, for example
    `https://www.xgtables.io/history/epl/2024/shots.csv` for 2024/25. It is used for the validation and test seasons.
  - [scraping-understat-dataset](https://github.com/douglasbc/scraping-understat-dataset): 2014/15 to 2021/22, as a
    spare. Its files have not been opened yet.
- **Consistency:** two things are checked before the copies are used. They must be the same: they are compared shot by
  shot for all the matches that are in both, and the goals, own goals included, must add up to the final scores.
  Understat's xG must also mean the same in every season: penalties and other shots of the same type from the same
  distance should have about the same xG. If a check fails, or a site cannot be reached, the agent finds the best
  solution that keeps the data consistent. The 2025/26 file is not opened before the final test, when it gets the same
  checks.
- **Sources in the book:** chapter 8 and the summary say clearly that the data comes from copies of Understat, which
  copy each season comes from, and what the checks showed.
- **Done when:** the fitted parameters are reported with their spread across the starts, and the M1 table, now with
  the fitted model as a column, matches the Premier League at least as well as the rough fit of M1D.

## M6. The final test (chapter 8, last section)

- **Book:** the test on results, comparing three prediction models: fixed league-wide result rates, Elo, and the urn
  model.
- **Code:** the two simpler models, then predictions for the test season, 2025/26, each made only from what came
  before the match. Everything is first run on the validation season, 2024/25.
- **Calibration:** for each model, every home, draw and away probability goes into a bin, and the share of those events
  that happened is compared with the bin.
- **Comparison with fixed rates and Elo:** the mean difference in log score per match and its accuracy $d$, as defined
  in the note on training, validation and test, which is now section 7.9 of the book.
- **Done when:** a calibration figure shows that the calibration holds, and a table shows the mean difference, $d$ and
  the conclusion, once against fixed rates and once against Elo. Before the review this is for the validation season,
  and after it for the test season.

## M7. The complete book

- **Book:** chapters 1–3 (introduction, theory, from theory to model), with what the model is for given in the
  introduction. There is no chapter on use. Known limitations becomes chapter 9, with the list of assumptions.
  Appendix C final. The material in `docs/design.md`, `docs/considerations.md` and the other old docs is either moved
  into the book or removed.
- **Done when:** every chapter is marked as done and no old document duplicates the book.
- **Note:** chapters 1–3 are built on the author's ideas in the old docs. Where these leave a gap, the summary for the
  review says so.

## M8. A usable library

- **Work:** the code cleaned up into a library that is easy to use, as the base for the app planned after the book.
- **Done when:** the package installs, and an example in the README that predicts a match in a few lines runs as
  written.

## Risks and open questions

| Risk | Consequence | Value of acting | Cost |
| --- | --- | --- | --- |
| Run time | Measured in M2: the inference over ten seasons takes about 5 seconds for one set of parameters, on one processor core. The predictions and the scoring come on top, and are measured in M4. | High | Low |
| Skill pool size | Set to 1500 balls, about 90 skill levels for the fitted teams, where Elo ratings suggested at least about 60 (appendix B.1). It is chosen again in M1D, since those ratings used the validation and test seasons. More levels make the lookup table larger and every step slower; the cost is measured in M2. | Medium | Medium |
| Shape of the xG distribution | Largely solved in M1D by including the shape in the rough fit: 1.3% of real shots have an xG the model almost never gives. Too few shots get an xG above 0.7, and the home share of shots fits somewhat worse than without the shape (appendix B.1). The fit of M5 has to weigh the two. | Medium | Medium |
| Final test too weak | One test season may be too short to tell the urn model from fixed rates or Elo, even if it is better. Worked out on simulated seasons in M4. | High | Low |
| Late review | A wrong choice early on is not found until everything is built on it, and may have to be redone. Each choice is listed in the summary, so it can be found quickly. | High | Low |
