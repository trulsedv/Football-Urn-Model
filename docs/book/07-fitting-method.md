# 7. Fitting method

> **Draft, not verified.** The claims in this chapter are not yet backed by figures or tables from the code. See the
> status table in [README.md](README.md).

This chapter sets out how the parameters of chapter 4 and the drift spread of chapter 5 are fitted to real matches.
The fit chooses the parameters whose predictions of real matches score best, with each match predicted before it is
played. The chapter defines the error, says which parameters are trained and which are fixed by design, and gives
the search that minimises the error. Chapter 8 runs the method on real data.

## 7.1 Two levels

The fit works on two levels. The outer level chooses the parameters shared by all teams: the ball counts of chapter
4 and the drift spread $\sigma$ of section 5.7, the only parameter of the inference. The inner level runs the
inference of chapter 5 through every match, for the parameters being tried, and gives the error.

The teams' skills are not parameters of the fit. Each team's red balls $m_s$ come out of the inference for whatever
parameters are being tried, and so does the range they fall in. If the other parameters change, the red balls needed
to produce real-looking shots change with them, and the inferred skills move to wherever fits. The starting
distribution of section 5.8 only has to be wide enough to cover where they end up.

## 7.2 What is predicted

Each match is predicted from the skill distributions as they stand just before it, and only then used to update
them. The inference runs through the matches in time order. Before each match it widens both teams' distributions by
the drift (section 5.7), predicts the match (chapter 6), scores the prediction against what happened, and updates the
distributions with the match (section 5.6). Every prediction therefore uses only earlier matches.

Two of the predictions of chapter 6 are scored: each team's number of shots (section 6.2) and the xG of each shot
(section 6.3). Goals and results are not part of the fit. They are much noisier than shots and xG, and they are used
to tune and test the fit instead (section 7.9).

Each shot is scored against $P_H$ or $P_A$ on its own, although the shots of one match share their match urns. That
suits a score, since it asks only how well each shot was foreseen.

## 7.3 Bins

The predictions are scored on fixed bins of xG, the same for every set of parameters. The values the urns can
produce depend on the parameters (section 5.5), so two sets of parameters would otherwise be scored on different
values, and a set with finer values would spread its probability thinner and look worse for that reason alone. The bins
cover the whole range of xG, from 0 to 1, with a width chosen in chapter 8, so they depend neither on the model nor on
the data. The model's probability of a bin is the sum of $P_H(v)$ over the model values $v$ in it, and each real shot
falls into one bin.

A bin that holds no model value gets probability zero, and the score of the next section handles this without any
special rule. The shot counts need no bins of their own: each count, from 0 to $n$, is its own bin.

The bins are used only for scoring. The update after the match still uses the split of section 5.5, which matches
each observed xG to the model's own values.

## 7.4 The ranked probability score

Each prediction is scored by the ranked probability score, which compares the predicted and the observed cumulative
distribution over ordered bins. With bins $1, \dots, B$ in order, predicted probabilities $P_1, \dots, P_B$, and the
observation in bin $o$:

$$
\mathrm{RPS} = \sum_{b=1}^{B} \big(F_b - O_b\big)^2, \qquad F_b = \sum_{i \le b} P_i, \qquad
O_b = \begin{cases} 0 & b < o \\ 1 & b \ge o \end{cases}
$$

$F_b$ is the predicted probability of landing in bin $b$ or lower, and $O_b$ the same for what happened. A lower
score is better.

The score has three properties the fit needs:

- **It rewards honest probabilities.** Over many predictions, the lowest expected score goes to the distribution
  that matches how often each bin really occurs, so the fit cannot gain by being overconfident.
- **A near miss costs less than a far miss.** The bins are ordered, and probability placed next to the observed bin
  lowers the score more than probability placed far from it. A score that treats the bins as unrelated, such as the
  Brier score, gives every miss the same cost.
- **It is bounded.** A bin the model gave probability zero raises the score by a finite amount, at most $B - 1$ for
  one prediction.

The last property is the reason the logarithmic score is not used. The logarithmic score, minus the log of the
probability given to what happened, is infinite for an observation the model gave probability zero, and very large
for one it gave very little. The structure of chapter 4 has known limits, such as its range of xG and the spread of
its shot counts (chapter 10). Under the logarithmic score, the few shots the structure can barely produce would steer
the parameters at the cost of fitting the common shots worse. The ranked probability score fits the parameters to
what the structure can describe, and leaves the rest to the known limitations.

## 7.5 The error

The error of one match adds the scores of its two shot counts and of its shots:

$$
E_{\text{match}} = \mathrm{RPS}(N_H) + \mathrm{RPS}(N_A) + \lambda \sum_{i=1}^{N} \mathrm{RPS}(v_i)
$$

where each $\mathrm{RPS}(v_i)$ scores shot $i$ against $P_H$ or $P_A$, by the team that took it. The home and away
counts together carry which team shot, so who shoots needs no term of its own. The two counts are scored each on its
own: given the match urns they compete for the same $n$ rounds, so they are not independent, and the sum of their
two scores is not the score of their joint distribution. The error of the fit is the sum over
the matches that count (section 7.6).

The weight $\lambda$ sets how much the xG of the shots counts against the shot counts. The two kinds of score are not
parts of one probability, so nothing in the scores themselves fixes their balance. $\lambda$ is a hyperparameter: a
setting of the fit that the error cannot choose, since the error depends on it. It is tuned on the results (section
7.9). Held-out shots and xG cannot tune it, since they would be scored by the same weighted sum, which depends on
$\lambda$ itself; the results are scored without it.

## 7.6 The starting distribution

The starting distribution of section 5.8 is a choice, not a result, and it should not pull the fit. A team's first
matches are predicted mostly from that choice, so their scores say more about the choice than about the parameters.

The error therefore leaves out each team's first matches, or the inference starts a season before the matches the
error counts. Either way, the matches the error counts are predicted from distributions the data has already shaped.
How many matches are left out is set in chapter 8.

## 7.7 What is trained and what is fixed

Most parameters are searched not as ball counts but as shares, so that each search direction changes one thing about
the model. A share is turned back into balls by rounding, within the limits the rules of chapter 4 set: a draw cannot
take more balls than its urn holds, and the others in section 4.2. Parameters that only set a resolution are fixed by
design, since the fit would push them without limit.

| Parameters | How they are fitted | Why |
| --- | --- | --- |
| $n$ | Fixed by design | The fit would push it without limit (below) |
| $M_s$ | Fixed by design | It sets the number of skill levels, and the fit would push it without limit |
| $M_t$, $m_t$ | $M_t$ fixed by design; $m_t$ trained, as the mean shot count $n p_t$ | One ball is drawn and put back, so only $p_t$ matters |
| $M_u$ | Trained directly | It sets match-day form |
| $x_H$ | Trained as the home share $x_H / M_u$ | Its effect depends on $M_u$ |
| $K_s$ | Trained directly | It sets how strongly skill decides who shoots |
| $b$ | Trained as the share $b / K_s$ | Its effect depends on $K_s$ |
| $K_a$ | Trained directly | It sets the resolution of xG, bounded by $M_u$ |
| $K_d$ | Trained as the share $K_d / K_a$ | It acts only through the attacking team's surplus of red balls |
| $X_o$, $x_o$ | Trained as the red share $x_o / X_o$ and the ratio $K_a / X_o$ | Level and sensitivity of xG |
| $X_b$, $x_b$ | The same, for a big chance | Level and sensitivity of xG |
| $\sigma$ | Trained directly | It sets how fast the inference follows a change in skill |

**The rounds.** With the mean shot count $\mu = n p_t$ held fixed, the variance of the shot count is
$\mu (1 - \mu / n)$, which grows with $n$ towards the ceiling $\mu$. Real shot counts vary more than their mean, so the
fit would push $n$ towards infinity and $p_t$ towards zero. The rounds are kept, since the game is played round by
round, and fixed at a value chosen in chapter 8; near the ceiling, a larger value changes the shot counts little. The size
of the tempo urn $M_t$ does not change the spread, but it sets how finely the mean shot count can be fitted: $m_t$
moves in whole balls, so $\mu$ moves in steps of $n / M_t$.

**The skill pool.** A larger skill pool gives more skill levels, and slightly more match-day form, since the match
urn is drawn from it without replacement. Both make the fit a little better, so it would grow without limit. Fixing
it also bounds the rest: $M_u$ cannot exceed $M_s$, and $K_s$, $K_a$ and $K_d$ cannot exceed $M_u$.

**The shot urns.** The red share a shot urn begins with sets the lowest xG. Its size matters too, unlike the tempo
urn's, because each red ball in the attacking team's surplus raises the xG by one ball's share of the urn: the ratio
of the attacking team's draw to the urn's size sets how much a team's skill moves the xG. Searched as red balls and
all balls, a level and a sensitivity are mixed in every step, and the error forms long valleys along which many
combinations score nearly the same. Searched as the red share and the ratio, they are separate directions. With both
fixed, $K_a$ mostly sets how fine the xG values are, which the fixed bins of section 7.3 do not reward for its own
sake.

Some links remain. The margin share removes most of the dependence of $b$ on $K_s$ but not all, since more draws also
make the difference in red balls less noisy. A strong who-shoots draw with little match-day form can look a little
like a weak draw with more form, though $M_u$ also affects the xG, which should tell them apart.

Appendix B.2 tests, on simulated data, which of these parameters the data can pin down. A parameter it cannot recover
is fixed by design as well.

## 7.8 The search

The error is minimised by a search over whole steps, since most parameters are ball counts and the error has no
gradient. Each try rebuilds the tables of appendix A and runs the inference through every match.

The search starts from the rough fit of appendix B.1. In each round, every parameter of the table in section 7.7 is
tried one step up and one step down. The best single step is kept, unless moving every parameter that improved at
once lowers the error more, in which case that combined step is kept. A step of a share is the smallest change that
moves a ball. When no step lowers the error, the step for $\sigma$ is made smaller and the search goes on; it stops
when no step lowers the error and the step for $\sigma$ is at its smallest size.

A search by single steps stops wherever no single step helps, even if two parameters moved together would. The
search is therefore run from several starting points. If they end in the same place, local minima do not matter in
practice. If they do not, diagonal steps, in which two parameters move together, are added for the pairs of section
7.7 that are still linked.

## 7.9 Tuning and testing on results

The matches are split in time order into three sets: one to train on, one to tune the weight $\lambda$, and one held
out for the final test. The inference runs through all three in order, so the skills keep updating, but the
parameters are fitted on the first set alone.

**Tuning.** For each value of $\lambda$ on a grid, the parameters are fitted on the training set. Each match of the
tuning set is then predicted as a result, home win, draw or away win, from the skill distributions before it
(section 6.4), and scored by the ranked probability score over those three ordered outcomes. The value of $\lambda$
with the lowest total score is kept.

**Testing.** The fitted model predicts the results of the held-out set, scored the same way, and is compared with two
baselines on the same matches:

- **Bookmaker odds.** One over each of the three odds, scaled so the three add up to one, which removes the
  bookmaker's margin. This is a strong benchmark; coming close to it is already a good result.
- **League averages.** The share of home wins, draws and away wins in the training set, the same for every match.
  This shows whether the model beats guessing.

A single match says little, since a result is mostly chance. The comparison is the difference in mean score per
match over the held-out set, with its standard error, so that a real difference can be told from noise.

Goals and results are used only here. The fit itself is on shots and xG, so the test also checks the assumption of
section 4.7 that finishing is chance given the xG: if it holds, a model that predicts xG well also predicts results
well.
