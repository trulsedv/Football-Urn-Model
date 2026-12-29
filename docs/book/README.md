# The urn model of football

*Theory, mechanics and inference*

This folder holds the book, one file per chapter. The book is meant to become the source of truth for the model: the
rules, the reasoning behind them, the inference and the fit to real data. The rest of the documentation should end up
following it or pointing to it.

## Chapters

| # | Chapter | File | Status |
| --- | --- | --- | --- |
| 1 | Introduction | – | Not started |
| 2 | A theory of football | – | Not started |
| 3 | From theory to model | – | Not started |
| 4 | Model mechanics | [04-model-mechanics.md](04-model-mechanics.md) | Verified |
| 5 | Inference | [05-inference.md](05-inference.md) | Draft, not verified |
| 6 | Prediction | [06-prediction.md](06-prediction.md) | Draft, not verified |
| 7 | Fitting method | [07-fitting-method.md](07-fitting-method.md) | Draft, not verified |
| 8 | Fitting to real data | [08-fitting-to-real-data.md](08-fitting-to-real-data.md) | Draft, not verified (stub: planned sections) |
| 9 | Use | – | Not started |
| 10 | Known limitations | – | Not started |
| A | Appendix: computation | [A-computation.md](A-computation.md) | Draft, not verified |
| B | Appendix: starting point and checks on simulated data | [B-starting-point-and-checks.md](B-starting-point-and-checks.md) | B.1 and B.4 verified; B.2 and B.3 are plans |
| C | Appendix: symbols | [C-symbols.md](C-symbols.md) | Draft, not verified |

Every chapter is an unverified draft until its milestone in [the milestone plan](../milestone-plan.md) is done: then
every claim in it is backed by a figure or table that the code produced, and the status here becomes Verified.

The order after chapter 4 was changed in [issue #4](https://github.com/trulsedv/football-urn-model/issues/4).
Simulated matches cannot fit the model to real football, so the parameters are fitted to real data, and that has to
come after the inference, since skill is not observed. Chapter 5 is the inference, from matches to skill, and chapter 6
the prediction, from skill to the next match: each team's shot count, the xG of a shot and the result. Chapter 7 is
the method of the fit, which scores the predictions: the error function and how to minimise it. Chapter 8 runs it on real data and reports the numbers. Appendix B holds the rough
fit of the mean, variance and skewness of each step, which is the starting point (B.1), a test on simulated data of
which parameters the fit can recover (B.2), and the check of the inference on simulated matches, run with the fitted
parameters (B.3). It also holds the averages of chapter 4's formulas over the match urns, with the numbers behind the figure of section 4.8 (B.4).

## Conventions

- **No values in the theory.** The formulas of chapters 4 to 7 are written in symbols and hold for any parameter
  values. Fitted values first appear in chapter 8. Chapter 4 also gives example values, so that the game can be played.
- **What, not how.** The theory chapters say what is computed. How it is computed exactly and cheaply is in
  appendix A.
- **Assumptions.** Each assumption is stated once, as a paragraph starting "**Assumption (name).**". Chapter 10 lists
  them all, with how each is checked.
- **Every number is reproducible.** Every number in chapter 8 and the appendix comes from a command in the repo.
  The equations of chapter 5 are checked by `uv run python scripts/check_chapter5.py`, which uses the parameters in
  `model_settings()` and so reruns when they change.
- **A report, not a recipe.** The method is given in enough detail that a careful reader could reproduce it with some
  work, and every detail that can change a result is kept, such as how shares are rounded to balls or how many
  restarts were run. Details that cannot, such as run times or the order of steps in the code, are left to the code.
- **Theory, then doing.** Chapter 7 decides how the fit works and which parameters are fixed by design; chapter 8
  only runs it, states the fixed values and reports the numbers.

## To do: Premier League data split by game state

Before the model gets a rule for the score, the Premier League data must show whether it needs one. The seasons
2014/15 to 2024/25 are used, and 2025/26 is kept for the final test. The matches are put in nine groups as in appendix
B.1, and each group is split by game state: the home team leads, the score is level or the away team leads. This gives
27 cells. Each match is cut into segments where the game state changes, and each segment belongs to one cell. The goal
that changes the game state belongs to the segment it ends, and own goals count in the score.

Four quantities are compared between the cells: the shots per minute, the home team's share of the shots, the xG of a
home shot and the xG of an away shot. Each quantity gets a figure with a histogram for each cell. A table gives the
numbers below, and the matches, segments, minutes and shots behind them. All segments are used, also the shortest, and
all shots, also penalties.

The shots per minute and the home share get a mean for each cell: all shots divided by all minutes, and all home shots
divided by all shots. Their histograms have one value per segment. A segment that ends before full time ends with a
goal, nearly always from a shot, so short segments give high rates. The variance and skewness of these values would
depend on how many short segments a cell has, so they are left out.

The shots per minute cover only the first 90 minutes, since Understat does not say when a match ended. Shots may also
come more often late in a match, when a lead is more common. Each cell therefore gets the shots per minute expected if
only the minute mattered: the average over all matches in the minutes that the cell covers.

The xG gets a mean, variance and skewness for each cell. It has one value per shot, so the length of the segments does
not matter. The histograms use bins of 0.05.

Every mean gets a standard error, to judge whether a difference between two cells can be luck. The cell's matches are
drawn at random with replacement, as many as the cell has, and the mean is calculated again. The standard error is the
standard deviation of the mean over many such draws.

The means are compared with those of the same matches played by the model, where the score changes nothing. The
model's cells still differ: a team with many red balls in its match urn leads more often, and also has more and better
shots. The sign of an effect is therefore that the difference between two game states is not the same in the Premier
League as in the model. The model's difference comes from the match-day form of the rough fit, so a small mismatch is
not enough.

The comparison should answer three questions. Do the shots per minute fall when the stronger team leads and rise when
the weaker team leads? Does the leading team's share of the shots fall, and less so for a stronger team? Does the xG
of a shot change?

## To do: revise the documentation around the book

The documentation was written before the book existed, so parts of it duplicate the book or disagree with it. Each
item below is to be decided or done as the chapters are written.

- [ ] **Decide which documentation files are needed.** With the book as the source of truth, the likely set is:
  the root README for what the project is and how to run it, the book, and at most one file of working notes. Decide
  whether `docs/design.md`, `docs/considerations.md` and `docs/data-analysis.md` survive, merge into chapters or
  become working notes.
- [ ] **One place for the rules.** The root README ("How to play") and chapter 4 both state the rules. Make the
  README a short summary that points to chapter 4, or drop the rules from it, so they cannot drift apart.
- [ ] **`docs/design.md`.** Its phase chapters (Shot, Attack/defend, xG, Goal, Result) are the material for chapter
  8, and its equations overlap chapter 4. Decide whether it becomes part of chapter 8 or stays as working notes that
  chapter 8 draws on, and remove the equations that chapter 4 now defines.
- [ ] **Fix the inference scope in `docs/considerations.md`.** The section "Future: inference" opens with "Not part
  of this project, perhaps a later one", which contradicts goal 4 in `design.md`. Rename the section (for example to
  "Inference") and replace that sentence with one saying that inference is part of this project.
- [ ] **`docs/considerations.md`, the rest.** Its decided choices and accepted simplifications are material for
  chapters 3 and 10, and its inference notes for chapter 5. Move them as those chapters are written.
- [ ] **`docs/data-analysis.md`.** The data and figures behind chapter 8. Decide whether chapter 8 cites it or
  absorbs it.
- [ ] **Outline, discussion notes and minutes** (`docs/report-outline.md`, `docs/discussion-notes-2026-11-12.md`,
  `docs/meeting-minutes-2026-11-12.md`, in `docs/`). These are working material for the book. Decide whether
  they stay in `docs/` as a record once the chapters exist, or move to an archive folder.
- [x] **Update the outline** (`docs/report-outline.md`). Done for the new chapter order of issue #4 and
  for the prediction chapter: chapters 3 to 10 rewritten, and "neutral urn" renamed to "tempo urn".
- [ ] **Decide how the combined equations are handled.** Chapter 4 gives each step given the outcome of the step
  before, and never combines them. Chapter 5 combines them numerically: the likelihood is a weighted sum over the
  match urns of products over the shots (sections 5.3 and 5.4). Open: whether closed-form combined equations are
  needed anywhere else, for the rough fit of appendix B.1, or whether combining
  numerically is enough everywhere. If numerically is enough, drop the list of closed forms under chapter 8 below.
- [x] **Rerun the rough fit after the redraw rule.** Done by the rough fit of appendix B.1.
- [ ] **Notation.** Chapter 4 uses a revised set of symbols: $K$ and $k$ for drawn balls and the red among them, $X$
  and $x$ for marked balls, subscripts $s$, $a$ and $d$ for the shot, attack and defence draws, $N$ for shots, $p_t$
  for the shot probability per round, and $H$ and $A$ for home and away. Rename the symbols in the README,
  `design.md`, `considerations.md` and the code comments to match, or drop them there. Chapter 5 adds $D$, $\ell_H$,
  $\ell_A$, $L$, $\pi$, $u_r$, $w$, $G$ and $\sigma$, and appendix A adds $W$ and $\Lambda$; include them in the
  sweep. The drift kernel is $G$, so that it does not clash with $K_s$, $K_a$ and $K_d$. Appendix C lists every symbol of
  chapters 4 to 7; keep it up to date, and resolve its clashes: $G$ for both the drift and the goals, $\sigma$ and
  $\mu$ for both the drift spread or mean shot count and the xG moments of 4.5, $g$ for both the xG function of 4.5
  and the home goals of 6.4, $c$ for both the cancelled balls and a shot count in 6.2, and $b$ for both the big-chance
  margin and a bin in 7.4.

## To do: open points from chapter 5 onwards

- [x] **Rule for observed xG** (section 5.5). Decided: split between the two neighbouring values, weighted by
  distance; values outside the range count as the nearest end value.
- [ ] **The simulated check** (appendix B.3). Needs inference code: the lookup table of appendix A, the update and
  the drift. $\sigma$ is now trained with the other parameters (section 7.7), so the check only verifies it, and
  tests the assumption of independent skills of section 5.6.
- [x] **What the error function measures** (chapter 7). Decided: the ranked probability score of each team's shot
  count and each shot's xG, predicted before the match, on fixed xG bins, with a weight $\lambda$ between the two
  tuned on results (sections 7.3 to 7.5 and 7.9).
- [ ] **Code for the proper fit** (chapter 7, run in chapter 8). The predictions of chapter 6, the score, and the
  search of section 7.8 on top of the inference code. The rough fit of appendix B.1 is its starting point.
- [x] **Rerun the rough fit** (appendix B.1). Done by `scripts/chapter4_rough_fit.py`, which writes `parameters/rough_fit.json`. `model_settings()` still reads the example values.
- [ ] **Choose $M_t$** (chapter 8). It sets the step $n / M_t$ in which the mean shot count can be fitted (section
  7.7).
- [ ] **Trainability study** (appendix B.2). Simulate as many matches as the real data has from B.1's values, fit
  from several random starts, and report which parameters come back. Rerun with chapter 8's fitted values.
- [ ] **Bookmaker odds in the data** (section 7.9). The Understat data has no odds; find a source of home, draw and
  away odds for the same matches, preferably closing odds, the stronger benchmark. Chapter 8 states which odds are
  used and how the margin is removed, since that choice matters when the margin is large.
- [ ] **Chapter 7 settings left to chapter 8.** The xG bin width, the matches left out at the start, the grid for
  $\lambda$, the step and smallest step for $\sigma$, and the sizes of the three data sets.
- [ ] **Tempo pool** (chapter 10). The fixed tempo urn cannot give a shot-count variance above the mean; drawing each
  match's tempo urn from a larger pool, as in `docs/considerations.md`, could. Kept as a known limitation for now.
- [ ] **Check script for chapter 6.** Once the prediction code exists, check the predicted shot counts, xG and
  result probabilities of chapter 6 against many simulated matches, as `scripts/check_chapter5.py` does for chapter 5.
- [ ] **Mark the finishing assumption.** Section 7.9 refers to "the assumption of section 4.7", that finishing is
  chance given the xG, but section 4.7 states it as a rule without the "**Assumption**" marker. Part of marking
  chapters 3 and 4's assumptions (below); then 7.9 points to the marked paragraph.
- [ ] **Update issue #4** when pull requests #5 and #6 are merged. Its "Changes needed" and the error-function item
  are done, and its chapter table still shows the old plan; replace it with the current order, with chapter 6 as
  Prediction and appendix B.
- [ ] **Assumption list** (chapter 10). List every "**Assumption (name).**" paragraph of the book, with how each is
  checked. Chapter 5 has four: observed xG, independent skills, drift and starting distribution. Chapters 3 and 4
  should mark theirs the same way when they are revised.
- [x] **Where resolution against variance goes.** Its own section in chapter 8. It is a design trade-off, so it is
  kept apart from the mismatch section, which takes the variance gaps found by the fit and feeds chapter 10.
- [x] **xG for every two decimals.** Nearly done in the rough fit (appendix B.1): 1.3% of real shots have an xG that the model almost never gives. Set up the shot urns so that they can produce every two-decimal xG value within
  a range. Belongs with resolution against variance, and makes the rule of section 5.5 matter less.
- [ ] **xG of 0.00** (chapter 8). Real data has many shots with an xG of 0.00, which the rule of section 5.5 counts
  as the lowest model value. Check how many there are, and make the model's list of values reach close to zero.

## To do: material moved out of chapter 4

Chapter 4 was cut down to the rules and the moments of each step. The parts below were taken out and belong in
other chapters. The text as it was is in commits `8bb8053` (sections 4.1 to 4.8), `e8b314f` (the table and
comments on the moments) and `a508f78` (the stacked equations), in `docs/book/04-model-mechanics.md`. The running
example (the examples in sections 4.2 to 4.5, and section 4.8) was removed later; it is in commit `2481745`.

The chapter numbers below follow the current order: the items once planned for "Fitting the structure" are
under chapter 8, and those for "Inference" under chapter 5.

- [ ] **Chapter 3, From theory to model.**
  - How the urn chain maps onto chapter 2's three layers of randomness. The skill pool is skill, the draw into the
    match urn is match-day form, and the rounds are chance within the game: the tempo urn sets how often there is a
    shot, the grab decides who creates it, the attack-versus-defence draw sets how good it is, and the shot urn
    decides whether it goes in.
  - The assumption that teams do not play differently with the score, and its consequence: every round of a match
    is identical and independent given the two match urns. Chapter 4's equations use this.
  - The tempo urn not depending on the teams, stated as a modelling choice.
  - Finishing as pure chance given the xG: no team converts better than its xG says.
- [ ] **Chapter 8, Fitting to real data.**
  - The data reason for the tempo urn: total shots per match were the one observable whose mean did not move with
    the skill proxy.
  - Resolution against variance, in full:
    - The number of balls in a container sets the resolution, and the number drawn sets the variance.
    - The match urn couples the resolution and the size of form, and $M_s$ loosens that coupling.
    - Raising the shot-urn counts together makes the xG grid finer but narrows the spread.
    - The ceilings: binomial shots, the single-ball goal draw, and the with-replacement limit on form.
    - The cost of more balls for the inference table (appendix A).
    - Why the variance decides how confident the inference is.
  - The findings so far, from three Premier League seasons, for the mismatch section:
    - Real total shots have a standard deviation of 6.0 against the model's 4.3, a variance above the mean, which
      no binomial can give.
    - The model's home share of shots varies more than the real one: 0.23 against 0.17.
  - That the model records the same quantities per shot as real data does, which is what makes the comparison
    possible.
  - What the moments in chapter 4 mean for fitting:
    - The match-urn variance is zero when $M_s = M_u$ and rises towards $M_u p_s (1 - p_s)$ as $M_s$ grows.
    - The binomial shot count has its variance below its mean; with the starting values, 25 shots, a standard
      deviation of 4.33 and a skewness of 0.12.
    - The home share's variance has two parts: noise from the limited number of shots, and how much $q$ varies
      between matches.
    - How $K_s$ and the two red shares set the probability of attacking. The table from chapter 4 had this for
      match urns of 20 balls and no home advantage; for example, red shares 0.55 against 0.45 give 0.64 with
      $K_s = 3$ and 0.77 with $K_s = 10$.
    - The xG resolution: with the starting values, each kind of shot can take 11 values, from 0.04 to 0.23 for an
      ordinary chance and from 0.32 to 0.52 for a big chance.
  - The size of the skill pool. The starting values give about 16 skill levels, too few for real teams; a larger
    pool only grows $W$ (appendix A) but changes match-day form, so it is fitted with the rest.
  - The check of the inference on simulated matches, moved from section 5.10, now appendix B.3. About twenty teams play
    thousands of matches by chapter 4's rules, each team's skill pool changing slowly along its own curve (for
    example a sine wave with its own period, amplitude and phase). The inference is run on the simulated shots alone.
    Measured: whether the centre of each distribution follows the true red balls; whether an 80% interval holds the
    truth in about 80% of matches; and how many matches a team needs before its distribution stops narrowing. It
    sets $\sigma$, tests the assumption of independent skills, and cannot show whether the model describes real
    football. The text as it was is in commit `3c787bf`.
  - The model's moments over the match urns, to compare with real matches. The stacked closed forms drafted
    earlier are in commit `a508f78`:
    - the home share of shots over the match urns, with $E[1/N]$ and the variance of $q$;
    - a team's xG per shot as a mix of ordinary and big chances, and its distribution over the match urns;
    - the per-round goal probability $\gamma$, with binomial goals given the match urns;
- [x] **Chapter 5, Inference.**
  - The likelihood of a whole match from the two skill pools: sections 5.2 to 5.4; the lookup table: appendix A.
  - The rule for assigning a continuous observed xG to one of the values the urns can produce: section 5.5.
- [x] **Chapter 6, Prediction.**
  - The probability of a result from the two skill pools: section 6.4, as a multinomial over the rounds given the
    match urns, mixed over the match urns.
