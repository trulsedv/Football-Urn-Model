# Appendix B. Data and checks

> **Done.** See the status table in [README.md](README.md).

This appendix holds the evidence behind chapters 4 to 8. It starts with the averages that formulas and data are compared through (B.1). Then come the real data by game state (B.2) and a first, rough fit of the model to it (B.3). B.4 to B.6 use simulated matches, where the truth is known, to show what the fit and the inference can find out. B.7 lists the choices that were made by hand, and B.8 describes places where the fitted model does not fit reality and the cause is not known.

## B.1 The formulas over the match urns

Chapter 4 gives the formulas for each step once the step before is known. To compare them with many matches, they have to be averaged over everything that can happen before that step, above all over the match urns. This section gives those averages, and the numbers behind the figure of section 4.9.

The number of shots does not depend on the teams (section 4.4), so its formula needs no averaging. For the rest, start with the match urns given.

The home share of shots depends on how the score develops, because $q$ changes with the game state. It is found by following the match from shot to shot, as in section 4.8. For every goal difference $d$, we keep not only the probability $D_i(d)$ of being there after $i$ shots, but also the average number of home shots so far, counted only in the matches that are there. When the next shot is a home shot, the number $y$ of home shots becomes $y + 1$, so the average grows by the probability of being there. The averages of $y^2$ and $y^3$ are followed in the same way, since $(y + 1)^2 = y^2 + 2y + 1$ and $(y + 1)^3 = y^3 + 3y^2 + 3y + 1$. Added up over all goal differences, they give the averages of $y$, $y^2$ and $y^3$ after $i$ shots. Dividing by $i$, $i^2$ and $i^3$ gives those of the home share, and weighting by $P(N = i)$, for matches with at least one shot, gives those of the whole match.

The goals are followed in the same way, with $y$ as the number of home goals. The away team's goals are the home team's minus the goal difference. The probabilities of the result are given in section 4.8.

The same steps show how much of the match is spent in each game state. Shot number $i + 1$ is taken if the match has more than $i$ shots, so the expected number of shots in game state $g$ is

$$
T_g = \sum_i P(N > i) \sum_{d \text{ in } g} D_i(d)
$$

where the last sum runs over the goal differences of that game state. Of these shots, $T_g \thinspace q_g$ are the home team's on average, and each of them has the xG distribution of section 4.7 for a home shot in that game state.

These values are then averaged over the match urns. A pair of match urns has the product of the two teams' probabilities from section 4.3. The average runs over parts $r$, each with a weight $\omega_r$:

- Home share over a whole match, goals and result: one part for each pair of match urns, weighted by the pair's probability.
- xG of a home shot: three parts for each pair, one for each game state, weighted by the pair's probability times $T_g \thinspace q_g$. Match urns that give the home team more shots therefore count more, as they do when all home shots are pooled.
- xG of an away shot: the same, with $T_g (1 - q_g)$.
- Home share and xG in one game state: only the parts of that game state, where the home share's parts are weighted by the pair's probability times $T_g$. The match urns that often give the home team the lead therefore count most where the home team leads. A leading team has often drawn a good match urn, and this effect is included.

The weights are scaled to add up to 1. With $\mu_r$, $\sigma_r^2$ and $t_r$ the mean, variance and third central moment of part $r$:

- Mean: $\mu = \sum_r \omega_r \mu_r$
- Variance: the square of the standard deviation $\sigma$, $\sigma^2 = \sum_r \omega_r \big(\sigma_r^2 + (\mu_r - \mu)^2\big)$
- Skewness: $\sum_r \omega_r \big(t_r + 3(\mu_r - \mu)\sigma_r^2 + (\mu_r - \mu)^3\big) / \sigma^3$

Pairs of match urns that would tie for ever are left out, as in the rules.

The tables give the numbers. A matchup is given by the red balls in the two skill pools. Together the teams have 26 (low), 34 (middle) or 42 (high) red balls, and the home team has 6 fewer than the away team (weaker), as many (equal), or 6 more (stronger). The parameters are the example values of section 4.2.

<!-- table B.1 start -->
**Shots in a match, N**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.12 |
| Low | Equal | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.11 |
| Low | Stronger | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.11 |
| Middle | Weaker | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.12 |
| Middle | Equal | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.08 |
| Middle | Stronger | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.12 |
| High | Weaker | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.12 |
| High | Equal | 25.0 | 25.0 | 4.3 | 4.4 | 0.12 | 0.12 |
| High | Stronger | 25.0 | 24.9 | 4.3 | 4.3 | 0.12 | 0.13 |

**Home share of shots, S**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.470 | 0.469 | 0.237 | 0.236 | 0.22 | 0.22 |
| Low | Equal | 0.601 | 0.600 | 0.234 | 0.236 | -0.19 | -0.19 |
| Low | Stronger | 0.726 | 0.726 | 0.211 | 0.212 | -0.63 | -0.63 |
| Middle | Weaker | 0.467 | 0.467 | 0.230 | 0.230 | 0.16 | 0.16 |
| Middle | Equal | 0.582 | 0.581 | 0.228 | 0.229 | -0.18 | -0.18 |
| Middle | Stronger | 0.693 | 0.693 | 0.211 | 0.211 | -0.54 | -0.53 |
| High | Weaker | 0.465 | 0.467 | 0.226 | 0.226 | 0.14 | 0.13 |
| High | Equal | 0.570 | 0.572 | 0.225 | 0.224 | -0.16 | -0.18 |
| High | Stronger | 0.672 | 0.671 | 0.211 | 0.211 | -0.47 | -0.46 |

**xG of a home shot**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.154 | 0.154 | 0.154 | 0.155 | 2.32 | 2.32 |
| Low | Equal | 0.178 | 0.178 | 0.177 | 0.176 | 1.87 | 1.86 |
| Low | Stronger | 0.208 | 0.208 | 0.196 | 0.196 | 1.47 | 1.47 |
| Middle | Weaker | 0.150 | 0.150 | 0.150 | 0.150 | 2.40 | 2.40 |
| Middle | Equal | 0.172 | 0.172 | 0.171 | 0.171 | 1.97 | 1.97 |
| Middle | Stronger | 0.198 | 0.199 | 0.191 | 0.191 | 1.59 | 1.58 |
| High | Weaker | 0.145 | 0.145 | 0.145 | 0.145 | 2.51 | 2.50 |
| High | Equal | 0.165 | 0.165 | 0.165 | 0.166 | 2.10 | 2.09 |
| High | Stronger | 0.189 | 0.189 | 0.184 | 0.184 | 1.71 | 1.72 |

**xG of an away shot**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.164 | 0.164 | 0.164 | 0.164 | 2.11 | 2.12 |
| Low | Equal | 0.143 | 0.144 | 0.142 | 0.143 | 2.56 | 2.55 |
| Low | Stronger | 0.128 | 0.128 | 0.121 | 0.121 | 3.01 | 3.00 |
| Middle | Weaker | 0.161 | 0.161 | 0.161 | 0.162 | 2.17 | 2.17 |
| Middle | Equal | 0.142 | 0.142 | 0.141 | 0.141 | 2.60 | 2.60 |
| Middle | Stronger | 0.127 | 0.127 | 0.120 | 0.120 | 3.02 | 3.02 |
| High | Weaker | 0.156 | 0.156 | 0.157 | 0.157 | 2.26 | 2.26 |
| High | Equal | 0.139 | 0.139 | 0.137 | 0.137 | 2.67 | 2.68 |
| High | Stronger | 0.126 | 0.126 | 0.118 | 0.118 | 3.07 | 3.07 |

**Home goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.80 | 1.81 | 1.88 | 1.89 | 1.59 | 1.61 |
| Low | Equal | 2.68 | 2.66 | 2.33 | 2.32 | 1.22 | 1.22 |
| Low | Stronger | 3.77 | 3.77 | 2.73 | 2.73 | 0.88 | 0.91 |
| Middle | Weaker | 1.75 | 1.75 | 1.83 | 1.83 | 1.62 | 1.60 |
| Middle | Equal | 2.50 | 2.48 | 2.24 | 2.23 | 1.31 | 1.31 |
| Middle | Stronger | 3.44 | 3.43 | 2.63 | 2.62 | 1.00 | 0.99 |
| High | Weaker | 1.69 | 1.69 | 1.77 | 1.77 | 1.64 | 1.67 |
| High | Equal | 2.35 | 2.37 | 2.15 | 2.17 | 1.37 | 1.39 |
| High | Stronger | 3.17 | 3.17 | 2.52 | 2.52 | 1.09 | 1.09 |

**Away goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 2.18 | 2.18 | 2.02 | 2.03 | 1.27 | 1.29 |
| Low | Equal | 1.43 | 1.44 | 1.61 | 1.63 | 1.61 | 1.61 |
| Low | Stronger | 0.88 | 0.87 | 1.22 | 1.21 | 1.98 | 1.99 |
| Middle | Weaker | 2.14 | 2.15 | 2.00 | 2.01 | 1.33 | 1.33 |
| Middle | Equal | 1.48 | 1.49 | 1.62 | 1.64 | 1.62 | 1.65 |
| Middle | Stronger | 0.98 | 0.97 | 1.27 | 1.27 | 1.90 | 1.91 |
| High | Weaker | 2.09 | 2.08 | 1.96 | 1.96 | 1.38 | 1.36 |
| High | Equal | 1.50 | 1.49 | 1.61 | 1.62 | 1.63 | 1.63 |
| High | Stronger | 1.04 | 1.04 | 1.29 | 1.30 | 1.85 | 1.83 |

**Probability of the result**

| Combined strength | Home team | Home win, formula | Home win, simulation | Draw, formula | Draw, simulation | Away win, formula | Away win, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.370 | 0.370 | 0.153 | 0.154 | 0.477 | 0.476 |
| Low | Equal | 0.569 | 0.569 | 0.145 | 0.143 | 0.286 | 0.288 |
| Low | Stronger | 0.755 | 0.756 | 0.106 | 0.106 | 0.139 | 0.138 |
| Middle | Weaker | 0.364 | 0.363 | 0.162 | 0.163 | 0.474 | 0.474 |
| Middle | Equal | 0.542 | 0.538 | 0.156 | 0.157 | 0.303 | 0.305 |
| Middle | Stronger | 0.712 | 0.713 | 0.123 | 0.123 | 0.165 | 0.164 |
| High | Weaker | 0.359 | 0.358 | 0.171 | 0.172 | 0.470 | 0.470 |
| High | Equal | 0.520 | 0.523 | 0.167 | 0.166 | 0.313 | 0.311 |
| High | Stronger | 0.679 | 0.677 | 0.138 | 0.138 | 0.184 | 0.185 |
<!-- table B.1 end -->

## B.2 Shots and the game state

This section looks at how the shots in the Premier League change with the game state. It is the reason why the rules of section 4.1 treat a team in the lead differently.

### Method

The data is all 3,800 matches from 2014/15 to 2023/24, with shots and xG from Understat. Chapter 8 says where they come from and how they were checked. The two seasons after these are left out, since they are kept for validation and test.

The matches are put in nine groups, with final points standing in for skill: three levels of the two teams' combined strength, and in each of them the home team is weaker, equal or stronger. The first split is by the two teams' summed final points, and the second by the home team's final points minus the away team's. Own goals count as goals, but not as shots.

<!-- table B.2 groups start -->
**The nine groups of Premier League matches**

| Combined strength | Home team | Matches | Summed points | Home minus away points |
| --- | --- | ---: | --- | --- |
| Low | Weaker | 333 | 50 to 92 | -56 to -11 |
| Low | Equal | 647 | 40 to 92 | -10 to 11 |
| Low | Stronger | 308 | 50 to 92 | 12 to 56 |
| Middle | Weaker | 487 | 93 to 115 | -82 to -11 |
| Middle | Equal | 312 | 93 to 115 | -10 to 11 |
| Middle | Stronger | 477 | 93 to 115 | 12 to 82 |
| High | Weaker | 473 | 116 to 181 | -78 to -11 |
| High | Equal | 298 | 116 to 195 | -10 to 11 |
| High | Stronger | 465 | 116 to 181 | 12 to 78 |
<!-- table B.2 groups end -->

Each group is then split by game state: the home team leads, the score is level or the away team leads. This gives 27 cells.

A match can visit several cells, so it is cut into segments, with a new one each time the game state changes. The goal that changes the game state belongs to the segment it ends.

Four quantities are measured in each cell. The shots per minute are the cell's shots divided by its minutes, in the first 90 minutes, since Understat does not say when a match ended. The home share of shots is the home team's shots divided by all shots. The xG of a home shot and of an away shot are the averages over those shots, penalties included. Long segments therefore count more than short ones in the first two.

Each mean has a standard error, which shows how much it would vary with another set of matches. The cell's matches are drawn again at random with replacement 2,000 times, and the standard error is the standard deviation of the mean over these draws.

Each quantity has a figure with a histogram for each cell. The shots per minute and the home share have one value per segment, and the xG has one per shot. Of the 10,228 segments, 341 have no whole minute among the first 90 and 267 have no shots, so they are missing from the first and the second of these.

The background of a cell is darker the higher its mean, on a scale of its own for each figure. An arrow points from a cell to its neighbour when the neighbour's mean is higher by more than two standard errors of the difference, $\sqrt{s_1^2 + s_2^2}$, where $s_1$ and $s_2$ are the standard errors of the two means. Cells above each other are only compared within the same combined strength, so that only one thing changes at a time. Each figure has 36 comparisons, so one or two arrows can be expected by chance.

### Findings

The home share of shots depends on both the teams and the game state. It rises when the home team is stronger, and falls when the home team leads. Of the 36 possible arrows, 33 are drawn, and every arrow between game states points away from the leading team. Averaged over the combined strength, the leading team's share is 5 to 10 percentage points lower than when the score is level. Stronger teams show no sign of losing less than weaker teams.

![Home share of shots in the 27 cells](figures/B2-home-share.png)

The number of shots hardly changes. Only 6 arrows are drawn, and two of them are between game states. Both point to a stronger home team that is behind. Two other things affect these means: shots do not come equally often in every minute of a match, and there are few shots in the two minutes after a goal, while play restarts. With both taken out, the shots per minute change by between -6% and +5% from a level score to a lead. The clearest change is the fall of 6% when a stronger home team leads.

![Shots per minute in the 27 cells](figures/B2-shots-per-minute.png)

The leading team gets better shots. In all nine groups, the xG of a home shot is clearly higher when the home team leads than when the score is level. The same holds for an away shot when the away team leads, in eight of the nine. On average the xG is 0.023 to 0.031 higher. The team that is behind gets slightly worse shots, but the difference is only clear in one group for home shots and three for away shots.

![xG of a home shot in the 27 cells](figures/B2-home-xg.png)

![xG of an away shot in the 27 cells](figures/B2-away-xg.png)

The game state itself is the likely cause. The main other explanation is form: a team having a good day both leads more often and has more and better shots. Form would raise the leading team's share of the shots, but the share falls. Form would raise the xG, but hardly by this much. At a level score, the xG of a stronger team's shots is only 0.013 higher than a weaker team's, and the leading team gains about twice that.

The mean xG of a shot also rises over the ten seasons, from 0.099 to 0.125. This does not explain the difference, since the game states are spread evenly over the seasons. Red cards can change both the score and the shots, but the data does not show them.

### Conclusion

The rules of section 4.1 take the game state into account in the two places where the data calls for it. The leading team draws fewer balls to decide who shoots, which gives it a smaller share of the shots. When the leading team shoots, the defending team draws fewer balls against it, so its shots are big chances more often and have a higher xG. The tempo urn is the same in every game state, since the changes in the number of shots are small and go in both directions. Nothing here calls for a change in how the match urns are drawn.

### Variance and skewness of the xG

The means are printed in the figures. These tables give the variance and skewness of the xG, which a fit should also reproduce. The other two quantities have none, since theirs would depend on how many short segments a cell has.

<!-- table B.2 spread start -->
**xG of a home shot**

| Combined strength | Home team | Variance, home team leads | Variance, level | Variance, away team leads | Skewness, home team leads | Skewness, level | Skewness, away team leads |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.0229 | 0.0195 | 0.0214 | 2.63 | 2.97 | 2.95 |
| Low | Equal | 0.0309 | 0.0223 | 0.0232 | 2.48 | 2.92 | 3.07 |
| Low | Stronger | 0.0278 | 0.0260 | 0.0283 | 2.33 | 2.58 | 2.83 |
| Middle | Weaker | 0.0315 | 0.0208 | 0.0231 | 2.31 | 2.95 | 3.15 |
| Middle | Equal | 0.0292 | 0.0243 | 0.0241 | 2.17 | 2.69 | 2.75 |
| Middle | Stronger | 0.0318 | 0.0263 | 0.0241 | 2.14 | 2.57 | 2.59 |
| High | Weaker | 0.0251 | 0.0240 | 0.0245 | 2.33 | 2.77 | 2.79 |
| High | Equal | 0.0316 | 0.0250 | 0.0245 | 1.93 | 2.69 | 2.61 |
| High | Stronger | 0.0332 | 0.0290 | 0.0234 | 2.13 | 2.50 | 2.68 |

**xG of an away shot**

| Combined strength | Home team | Variance, home team leads | Variance, level | Variance, away team leads | Skewness, home team leads | Skewness, level | Skewness, away team leads |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.0237 | 0.0243 | 0.0349 | 3.13 | 2.49 | 2.06 |
| Low | Equal | 0.0226 | 0.0216 | 0.0295 | 3.09 | 3.01 | 2.36 |
| Low | Stronger | 0.0197 | 0.0215 | 0.0237 | 3.24 | 2.91 | 2.40 |
| Middle | Weaker | 0.0193 | 0.0257 | 0.0291 | 2.91 | 2.55 | 2.21 |
| Middle | Equal | 0.0252 | 0.0260 | 0.0270 | 2.80 | 2.65 | 2.30 |
| Middle | Stronger | 0.0198 | 0.0208 | 0.0257 | 3.14 | 2.75 | 2.36 |
| High | Weaker | 0.0210 | 0.0286 | 0.0316 | 2.73 | 2.61 | 2.17 |
| High | Equal | 0.0217 | 0.0251 | 0.0336 | 2.77 | 2.48 | 2.07 |
| High | Stronger | 0.0232 | 0.0219 | 0.0308 | 2.83 | 2.62 | 2.15 |
<!-- table B.2 spread end -->

## B.3 The rough fit

This section chooses parameter values so that the model comes close to the Premier League. The fit is rough because each team's final points stand in for its skill. The lowest and the highest team of a season get a fixed number of red balls, and the others are placed between them in proportion to their points. The values are the starting point of the search of section 7.8, and they generate the simulated data of B.4. Only the training seasons are used, 2014/15 to 2023/24.

### What is chosen beforehand

Four numbers are set before the fit, since they decide how finely the model is divided and not what it does.

The number of rounds is $n = 900$, or ten a minute. In a match with a given average number of shots, more rounds let the number vary more, but its standard deviation can never be larger than the square root of the mean. That is 5.0 shots here. With 900 rounds the standard deviation is 1.4% below that limit, so more rounds would change almost nothing. In the Premier League it is 5.4 to 6.1, so a fit would always ask for more rounds.

The tempo urn holds $M_t = 9000$ balls. Only its red share matters. With so many balls, one ball more or less changes the number of shots by 0.1 a match. A shot urn holds $X = 100$ balls, so the xG moves in steps of 0.01.

The skill pool has $M_s = 1500$ balls. Its size decides how finely skill can be measured, since a team can only get better or worse by whole balls. Elo ratings show how fine that has to be. Rated from the results of the ten seasons, the lowest and the highest team are about 396 Elo points apart, and the results are predicted best if a team's strength changes by about 7 points from one match to the next. One red ball should not be worth more than such a change, which takes at least 396 / 7, or 57, skill levels between the lowest and the highest team. This is uncertain, since changes from 5 to 9 points predict the results almost as well, and they would give 75 and 46 levels. In the fit below, 1500 balls give only 36 levels, so one red ball is worth about 11 Elo points. That is coarser than this argument asks for. The inference still works with it: skill can stay the same or change by a ball with some probability, and the tests in section 5.11 and appendix B.6 come out right.

### The fit

The other parameters are fitted. The tempo urn's red balls are set directly from the mean number of shots. The rest are changed for as long as an error falls. The error adds up the squared gaps between the model and the Premier League in three things:

- the average home share of shots, and the average xG of a home and an away shot, in each of the 27 cells of B.2
- the standard deviation and skewness of the same three quantities in each of the nine groups
- the share of the shots in each of ten ranges of xG

Each gap is measured in the real value's standard errors. The standard errors show how much the real values would vary with another set of matches, so uncertain values count less.

Goals are not part of the error. Understat's xG adds up to about 5% more than the goals scored from the shots, so the model cannot match both. The fit follows the xG, since the inference of chapter 5 reads Understat's xG.

The search was run from 15 starting points. The best ended with an error of 4333, and the others between 4337 and 4460. They agree on the urns that chances are drawn from, with 47 or 48 white balls in the ordinary urn and 4 in the big-chance urn. Quite different values of the rest fit almost equally well: $M_u$ ended between 1041 and 1264 and $K_s$ between 253 and 487, and the teams' share of red balls anywhere between 20% and 60%. For a rough fit this is good enough.

### How well it fits

The first figure shows the 27 cells, and the second the mean, standard deviation and skewness in the nine groups. In both, the bars are two standard errors of the real value to each side. Where the fitted value lies outside them, the gap is more than chance would usually give. The table sums up the gaps. A typical gap is the root mean square of the gaps in the nine groups or the 27 cells. A model without any flaws would have typical gaps of about 1.

![The rough fit against the Premier League in the 27 cells](figures/B3-rough-fit-cells.png)

![The rough fit against the Premier League for nine groups of matches](figures/B3-rough-fit.png)

<!-- table B.3 gaps start -->
**Typical gap between the rough fit and the Premier League, in standard errors**

| Quantity | Mean | SD | Skewness |
| --- | ---: | ---: | ---: |
| Shots in a match, N | 1.8 | 3.9 | 1.6 |
| Home share of shots, S | 2.2 | 1.2 | 1.5 |
| xG of a home shot | 2.6 | 1.8 | 2.2 |
| xG of an away shot | 2.9 | 2.1 | 2.6 |
| Home goals | 3.0 | 2.1 | 1.5 |
| Away goals | 2.0 | 0.7 | 1.8 |
| Home share of shots, 27 cells | 1.8 |  |  |
| xG of a home shot, 27 cells | 1.6 |  |  |
| xG of an away shot, 27 cells | 2.1 |  |  |
<!-- table B.3 gaps end -->

The model follows both the teams and the game state. The home share of shots changes with the teams' strength and with the lead nearly as much as in the Premier League, and the team in the lead gets better shots.

There are three clear differences. The first is that the number of shots varies more in the Premier League than in the model, where every match uses the same tempo urn.

The second is that the average xG of a shot rises with the two teams' combined strength in the Premier League, but not in the model. There it depends on the difference between the teams, and hardly on how good both are. In matches between two weak teams, the model therefore gives too high xG and too many goals.

The third is in how the shots are spread over the xG values, shown in the last table below. The real shares fall sharply at 0.13 and rise again at 0.30, with few shots between. The model falls and rises more gently. It has 5.2% of its shots between 0.15 and 0.29, against 2.8% in the Premier League, and too few just below and just above that range. This makes up almost nine tenths of the error, because the real shares are known so precisely. It is the price of two simple draws that can both give every xG.

### The values

In the tables, "real" is the Premier League and "fit" the rough fit. The fitted values come from the formulas of B.1, averaged over the skill pools of each group's matches.

<!-- table B.3 start -->
**Rough-fit parameter values**

| Parameter | Value |
| --- | ---: |
| $M_s$ | 1500 |
| $M_u$ | 1227 |
| $x_H$ | 8 |
| $n$ | 900 |
| $M_t$ | 9000 |
| $m_t$ | 254 |
| $K_s$ | 432 |
| $K_L$ | 9 |
| $X$ | 100 |
| $w_o$ | 48 |
| $w_b$ | 4 |
| $K_a$ | 17 |
| $K_d$ | 24 |
| $K_T$ | 2 |
| $m_s$ of each season's lowest and highest team | 598 and 634 |

**Shots in a match, N**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 25.2 | 25.4 | 6.0 | 5.0 | 0.67 | 0.19 |
| Low | Equal | 25.2 | 25.4 | 5.5 | 5.0 | 0.30 | 0.19 |
| Low | Stronger | 25.2 | 25.4 | 6.1 | 5.0 | 0.40 | 0.19 |
| Middle | Weaker | 25.3 | 25.4 | 5.4 | 5.0 | 0.17 | 0.19 |
| Middle | Equal | 25.0 | 25.4 | 5.8 | 5.0 | 0.35 | 0.19 |
| Middle | Stronger | 26.3 | 25.4 | 6.0 | 5.0 | 0.22 | 0.19 |
| High | Weaker | 25.1 | 25.4 | 5.6 | 5.0 | 0.22 | 0.19 |
| High | Equal | 24.9 | 25.4 | 6.0 | 5.0 | 0.50 | 0.19 |
| High | Stronger | 26.3 | 25.4 | 6.0 | 5.0 | 0.48 | 0.19 |

**Home share of shots, S**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.490 | 0.454 | 0.141 | 0.148 | -0.09 | 0.06 |
| Low | Equal | 0.554 | 0.546 | 0.136 | 0.144 | -0.01 | -0.08 |
| Low | Stronger | 0.611 | 0.638 | 0.140 | 0.142 | -0.39 | -0.23 |
| Middle | Weaker | 0.447 | 0.433 | 0.149 | 0.149 | 0.08 | 0.08 |
| Middle | Equal | 0.541 | 0.546 | 0.143 | 0.144 | -0.27 | -0.07 |
| Middle | Stronger | 0.652 | 0.655 | 0.140 | 0.143 | -0.21 | -0.25 |
| High | Weaker | 0.404 | 0.413 | 0.156 | 0.150 | 0.35 | 0.14 |
| High | Equal | 0.546 | 0.545 | 0.156 | 0.144 | -0.20 | -0.07 |
| High | Stronger | 0.688 | 0.672 | 0.141 | 0.142 | -0.56 | -0.31 |

**xG of a home shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.097 | 0.103 | 0.144 | 0.151 | 2.90 | 2.77 |
| Low | Equal | 0.105 | 0.109 | 0.157 | 0.158 | 2.83 | 2.60 |
| Low | Stronger | 0.116 | 0.116 | 0.165 | 0.165 | 2.53 | 2.42 |
| Middle | Weaker | 0.102 | 0.101 | 0.153 | 0.149 | 2.90 | 2.83 |
| Middle | Equal | 0.111 | 0.108 | 0.160 | 0.157 | 2.56 | 2.62 |
| Middle | Stronger | 0.122 | 0.117 | 0.169 | 0.166 | 2.38 | 2.40 |
| High | Weaker | 0.106 | 0.099 | 0.156 | 0.147 | 2.71 | 2.89 |
| High | Equal | 0.119 | 0.107 | 0.165 | 0.156 | 2.40 | 2.64 |
| High | Stronger | 0.128 | 0.117 | 0.175 | 0.167 | 2.32 | 2.38 |

**xG of an away shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.120 | 0.109 | 0.167 | 0.158 | 2.43 | 2.59 |
| Low | Equal | 0.102 | 0.103 | 0.153 | 0.151 | 2.89 | 2.78 |
| Low | Stronger | 0.095 | 0.098 | 0.145 | 0.145 | 2.98 | 2.95 |
| Middle | Weaker | 0.115 | 0.110 | 0.160 | 0.159 | 2.49 | 2.57 |
| Middle | Equal | 0.111 | 0.102 | 0.161 | 0.150 | 2.62 | 2.80 |
| Middle | Stronger | 0.097 | 0.096 | 0.145 | 0.143 | 2.87 | 3.00 |
| High | Weaker | 0.122 | 0.111 | 0.169 | 0.160 | 2.45 | 2.55 |
| High | Equal | 0.115 | 0.101 | 0.161 | 0.149 | 2.48 | 2.82 |
| High | Stronger | 0.104 | 0.095 | 0.153 | 0.141 | 2.69 | 3.06 |

**Home goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.99 | 1.19 | 0.98 | 1.10 | 0.88 | 1.00 |
| Low | Equal | 1.46 | 1.51 | 1.14 | 1.25 | 0.72 | 0.92 |
| Low | Stronger | 1.81 | 1.88 | 1.27 | 1.42 | 0.56 | 0.86 |
| Middle | Weaker | 1.04 | 1.11 | 0.99 | 1.07 | 0.92 | 1.03 |
| Middle | Equal | 1.40 | 1.50 | 1.15 | 1.24 | 0.78 | 0.92 |
| Middle | Stronger | 2.09 | 1.94 | 1.49 | 1.45 | 0.94 | 0.85 |
| High | Weaker | 1.00 | 1.04 | 1.06 | 1.03 | 1.29 | 1.06 |
| High | Equal | 1.62 | 1.48 | 1.31 | 1.24 | 0.73 | 0.92 |
| High | Stronger | 2.48 | 2.00 | 1.48 | 1.48 | 0.58 | 0.84 |

**Away goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.69 | 1.51 | 1.34 | 1.26 | 0.87 | 0.93 |
| Low | Equal | 1.12 | 1.18 | 1.08 | 1.09 | 0.77 | 0.99 |
| Low | Stronger | 0.78 | 0.90 | 0.90 | 0.95 | 1.33 | 1.10 |
| Middle | Weaker | 1.70 | 1.58 | 1.32 | 1.30 | 0.77 | 0.93 |
| Middle | Equal | 1.19 | 1.18 | 1.09 | 1.09 | 1.61 | 0.99 |
| Middle | Stronger | 0.78 | 0.84 | 0.93 | 0.93 | 1.41 | 1.14 |
| High | Weaker | 1.89 | 1.65 | 1.37 | 1.33 | 0.59 | 0.92 |
| High | Equal | 1.26 | 1.17 | 1.08 | 1.08 | 0.73 | 0.99 |
| High | Stronger | 0.79 | 0.79 | 0.90 | 0.90 | 1.41 | 1.18 |

**Share of shots by xG**

| xG | Premier League | Rough fit |
| --- | --- | --- |
| 0.00 to 0.04 | 42.7% | 44.8% |
| 0.05 to 0.09 | 30.9% | 31.3% |
| 0.10 to 0.14 | 11.3% | 8.0% |
| 0.15 to 0.19 | 1.1% | 2.3% |
| 0.20 to 0.29 | 1.7% | 2.9% |
| 0.30 to 0.39 | 4.2% | 2.9% |
| 0.40 to 0.49 | 3.0% | 2.7% |
| 0.50 to 0.59 | 2.2% | 2.2% |
| 0.60 to 0.69 | 1.1% | 1.6% |
| 0.70 to 1.00 | 1.9% | 1.5% |
<!-- table B.3 end -->

## B.4 What the fit can recover

This section tests the fitting method of chapter 7 on matches where the right answer is known. A computer played ten seasons by the rules of chapter 4, as many as the training seasons have. The three weakest teams were replaced after each season. The true parameters are the rough fit of B.3, with $\sigma = 0.001$ and starting beliefs that give the teams about the same range of skill as in the Premier League. As section 7.3 assumes, the xG of each shot was moved a random distance from the urn's value, within the triangle. The weight is $\lambda = 0.3$. Chapter 8 ends up with 3, so this test says how well the search works, and not exactly how certain the parameters of chapter 8 are.

### The parameters

The search was run from twenty random starting points, where each parameter was between 60% and 165% of its true value. The figure shows how the error fell. Most of the way is covered in the first few moves.

![The error of twenty searches after each move](figures/B4-searches.png)

The table compares the results with the truth. The standard error shows how much the fitted value would vary from one set of ten seasons to another. It is found from the equations of section 7.8, by asking how far each match on its own pulls the parameters.

<!-- table B.4 parameters start -->
**True and fitted parameters in ten simulated seasons**

| Parameter | True | Standard error | The 4 best searches | All 20 searches |
| --- | ---: | ---: | --- | --- |
| $m_t$ | 254 | 0.822 | 254 to 254 | 254 to 254 |
| $M_u$ | 1227 | 105 | 1221 to 1244 | 1083 to 1278 |
| $x_H$ | 8 | 1.27 | 8 to 8 | 7 to 9 |
| $K_s$ | 432 | 145 | 407 to 441 | 300 to 479 |
| $K_L$ | 9 | 1.9 | 7 to 8 | 5 to 10 |
| $K_a$ | 17 | 8.31 | 17 to 17 | 11 to 27 |
| $K_d$ | 24 | 10.1 | 24 to 24 | 17 to 36 |
| $K_T$ | 2 | 0.41 | 2 to 2 | 2 to 2 |
| $w_o$ | 48 | 0.176 | 48 to 48 | 47 to 49 |
| $w_b$ | 4 | 0.0225 | 4 to 4 | 4 to 4 |
| $\sigma$ | 0.00100 | 0.00024 | 0.00100 to 0.00104 | 0.00093 to 0.00133 |
| $\tau_1$ | 10 | 4.66 | 8 to 11 | 5 to 11 |
| $\mu_2$ | 605 | 4.3 | 605 to 607 | 595 to 611 |
| $\tau_2$ | 6 | 2.15 | 5 to 6 | 1 to 12 |
<!-- table B.4 parameters end -->

The searches find the truth. The best four ended within 2 of each other, and all their parameters are close to the true ones. The lowest error is 47,515, slightly less than the 47,516 of the true parameters, as it should be: the best fit to a set of matches always fits them a little better than the truth does.

The other sixteen ended between 4 and 53 above the lowest error, most of them with other draws $K_a$ and $K_d$. All twenty have the right number of white balls in the big-chance urn, and the right $K_T$. In the ordinary urn they are at most one ball off. A single search can end some way from the truth, but no valley is far from it.

The numbers $M_u$, $K_s$ and $K_L$ are among the least certain, and they are off together, because they do nearly the same thing. A smaller match urn gives more form on the day, which makes the stronger team's advantage less certain. So does deciding who shoots with fewer balls. The draws $K_a$ and $K_d$ can also be changed together with little effect. The fit therefore says more about such groups than about each parameter in them.

The next figure shows how the error rises when one parameter is moved away from the truth and the others stay. Every curve has its lowest point close to the true value, so there is something in the data that holds each parameter in place.

![The rise of the error when one parameter is moved](figures/B4-slices.png)

The level of the league, $\mu_1$, is the exception. If it is fitted with the others, its standard error is 404 red balls, and that of $\mu_2$ grows from 4 to 406. This is why $\mu_1$ is fixed in section 7.7.

### What one season can tell apart

The validation and the test each have one season of 380 matches. To see what that is enough for, ten leagues were played for twelve seasons each. Elo and the fixed rates were fitted on the first ten, and the urn model used the true parameters. The last two seasons of each league give twenty comparisons of the kind in section 7.9. The table also compares the true urn model with versions where one parameter is half or twice what it should be. The last three columns count the seasons where the mean of $\Delta$ was above $d$, between $-d$ and $d$, and below $-d$.

<!-- table B.4 validation start -->
**The true urn model against others, on average over twenty simulated seasons**

| Compared with | Mean of Δ | Accuracy d | Above d | Between | Below -d |
| --- | ---: | ---: | ---: | ---: | ---: |
| Elo | 0.0190 | 0.0098 | 16 | 4 | 0 |
| Fixed rates | 0.2236 | 0.0275 | 20 | 0 | 0 |
| Half $\sigma$ | 0.0026 | 0.0036 | 10 | 9 | 1 |
| Twice $\sigma$ | 0.0031 | 0.0039 | 7 | 13 | 0 |
| Half $K_s$ | 0.0059 | 0.0055 | 11 | 9 | 0 |
| Twice $K_s$ | 0.0146 | 0.0078 | 16 | 4 | 0 |
| Half $x_H$ | 0.0022 | 0.0036 | 7 | 12 | 1 |
| Twice $x_H$ | 0.0097 | 0.0070 | 13 | 7 | 0 |
<!-- table B.4 validation end -->

One season is usually enough to tell the urn model from Elo. With the true parameters, the mean of $\Delta$ is 0.019, and $d$ is 0.010. The urn model came out as better in 16 of the 20 seasons, and in the other four the season could not tell. Against the fixed rates there was never any doubt. These numbers are the best that can be hoped for, since real matches do not follow the rules of the urns exactly, and the real parameters are not known.

One season says little about a single parameter. In most of these tests, a parameter was half or twice what it should be, and the season could not see it in about half of the cases. The parameters must therefore be chosen on the training seasons, where shots and xG say far more than the results do. The validation season can only reveal large mistakes, and the choice of $\lambda$ will matter little unless it leads to very different parameters.

## B.5 How noisy the signals of skill are

This section shows how much luck there is in everything that tells us about a team's skill. One team is followed through ten simulated seasons, where its true skill is known. The estimate comes from the inference of chapter 5, with the rough-fit parameters and $\sigma = 0.001$.

The team's skill is constant in the first season, and then rises and falls twice, between 602 and 630 red balls. Over a season, that makes it anything from the 4th to the 18th best team in the league. The other teams' skill changes too, along the same kind of curves as in section 5.10.

The estimate and the true skill are compared with three signals:

- *Points* are what the team got.
- *Expected points from the match urn* are what the two match urns of a match would give on average, by the formulas of section 4.8. They include the luck of the day's form, but no luck in the match itself. Nobody can see them in real football.
- *Expected points from the shots and the estimate* remove the luck of whether a shot goes in. The real match is followed shot by shot. With the probability given by its xG, each shot could have ended the other way. Then the match would have continued differently, so the later shots no longer count. The rest of that match is filled in with what the two teams' estimates from before the match lead us to expect in the rounds left, given the score. The expected points are the average over the real match and all these alternatives.

![One team's true skill, estimate, points and expected points through ten seasons](figures/B5-signals.png)

Orange is the true skill and blue is the estimate, read on the left axis. The signals are read on the right axis. The axes are lined up so that equal heights mean equal skill: a team with that many red balls would average that many points against an average team.

Points are by far the noisiest signal. Over five matches, the team averages anything from 0 to 2.6 points per match. Not even a whole season is enough to even out the luck, as the table shows. In season 4 its skill would give 45 points on average, but it gets 57 and finishes 9th with the 13th best skill. In season 2 it gets 14 points fewer than its skill would give and finishes 13th with the 6th best.

<!-- table B.5 start -->
**The team's ten seasons**

| Season | Points | Points its skill would give | Place by points | Place by true skill |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 54 | 50 | 9 | 10 |
| 2 | 48 | 62 | 13 | 6 |
| 3 | 54 | 64 | 10 | 6 |
| 4 | 57 | 45 | 9 | 13 |
| 5 | 45 | 35 | 14 | 18 |
| 6 | 40 | 52 | 15 | 12 |
| 7 | 62 | 66 | 5 | 4 |
| 8 | 54 | 57 | 10 | 9 |
| 9 | 36 | 37 | 17 | 17 |
| 10 | 38 | 40 | 14 | 12 |
<!-- table B.5 end -->

Even the match urn is a noisy signal. In a single match, its expected points are typically 0.42 away from what the true skill would give, against 1.22 for the points. In the first season the skill never changes, and still the average over five matches moves between 0.6 and 1.6, while the changing opponents alone would only move it between 0.9 and 1.7. In this model, a run of good or bad form can be nothing but luck.

Expected points from the shots and the estimate are calmer, but late. They are typically only 0.33 away from what the true skill would give. That is not because the shots say more than the match urn, but because the estimate builds on all the earlier matches. For the same reason they fall behind when the skill changes: on average they are 0.14 too low while it rises, and 0.07 too high while it falls. The match urn has no such delay.

The estimate has the same two faults, an error and a delay. The error comes from the luck in the signals: in the first season it is on average 4 red balls too low. The delay comes from the inference being careful. A few good matches can just as well be luck, so it has to see more of them before it moves far. On average the estimate is 5 red balls too low while the skill rises, and 2 too high while it falls.

The estimate can therefore never follow the true skill exactly. A larger $\sigma$ would shorten the delay, but the estimate would then follow more of the luck. The 80% interval holds the true skill in 78% of the matches here. That is a little less than it should be, because the inference expects skill to change at random from match to match, while this team's skill keeps moving the same way for more than two seasons at a time.

## B.6 The inference with the fitted parameters

The tests in chapters 5 and 6 use the rough fit and a drift of 0.001. The fit in chapter 8 gives other parameters, and a drift of only 0.00036. This section repeats the two most important tests with the fitted parameters: whether the 80% interval holds the true skill 80% of the time, and whether the predicted probabilities are right.

As in section 5.11, 100 leagues of twenty teams play two seasons, in two ways. In one, the skill starts from the fitted starting belief and changes at random by the fitted drift, exactly as the inference assumes. In the other, it is constant in the first season and follows smooth curves in the second, between teams that are spread as much as the starting belief says.

<!-- table B.6 start -->
**Share of true skills inside the 80% interval, with the fitted parameters**

| Skill measured as | How skill changes | 1 match | 10 matches | 38 matches | 48 matches | 76 matches |
| --- | --- | --- | --- | --- | --- | --- |
| Against the league average | As the inference assumes | 81% | 82% | 81% | 83% | 82% |
| Against the league average | Constant, then curves | 81% | 90% | 92% | 90% | 90% |
| Number of red balls | As the inference assumes | 88% | 88% | 86% | 85% | 84% |
| Number of red balls | Constant, then curves | 89% | 95% | 96% | 95% | 94% |

Results that were predicted with a probability of 70% or more happened in 75.3% of the cases when skill changed as the inference assumes, and the average prediction was 74.3%. When skill followed the curves, they happened in 66.7%, and the average prediction was 71.9%.
<!-- table B.6 end -->

When skill changes as assumed, the share stays between 81% and 83% against the league average, so the inference knows how uncertain it is. For the number of red balls it is a little higher, between 84% and 88%. When skill follows curves, the interval holds the truth more often than it should.

The small drift does not make the inference too sure of itself here. The teams of the fitted model are closer to each other than those of the rough fit, and their curves move less. How real teams change is not known. If they change more than the fitted drift says, the intervals are too narrow.

The predictions are right when skill changes as assumed. When it follows curves, predictions of a clear favourite are too sure by about 5 percentage points, because the estimates lag behind.

## B.7 Choices made by hand

Most numbers in the model are fitted, but some were set by hand, and so were parts of the method. This section lists them. The first table has the choices that could change the results.

| Choice | Value | How it was made | Section |
| --- | --- | --- | --- |
| Rounds in a match, $n$ | 900 | Ten a minute. More always fits slightly better, but almost nothing is left to gain. | 7.7, B.3 |
| Balls in the tempo urn, $M_t$ | 9000 | Large enough that one ball hardly matters. Only the red share counts. | 7.7, B.3 |
| Balls in a shot urn, $X$ | 100 | The xG then moves in steps of 0.01, as in the data. | 7.7, B.3 |
| Red balls in the two urns that shot urns are drawn from | $X - 2$ in both | Both kinds of chance can then give every xG from 0.01 to 0.99. | 4.1 |
| When a shot urn is full | At the second white ball | Tried from the second to the sixth, and with one more or fewer for the ordinary urn. The second gave the lowest error. | 4.1 |
| Balls in the skill pool, $M_s$ | 1500 | One ball should be less than a team's typical change from match to match. | 7.7, B.3 |
| Level of the first season's teams, $\mu_1$ | 616 | The middle of the rough fit. The data cannot determine it. | 7.7, B.4 |
| What the error counts | Shots, the home team's share of them, and xG | Goals and results are left out, since they are mostly luck and are needed to choose $\lambda$. The first version scored the home and the away shots separately. It was changed because the home share then varied far too much on real data. | 7.5 |
| Weight of the xG, $\lambda$ | 3 | Chosen among five values with the training and the validation season. The rule for this was made after the first fits had been seen, but before the final ones. | 7.9, 8.2 |
| Tempo pool | Not used | Tried on the fitted model. It does not improve the predictions, as shown below. | 8.3 |
| Correction of the xG | None | A correction for a season is not known until the season is over. | 8.1 |
| Teams that are relegated and come back | Count as new teams | Much may have happened in the meantime. | 7.6 |
| Drift over the summer | The same as between two matches | Keeps the model simple. It has not been tested. | 5.7 |

The second table has the choices that only decide how the numbers are computed. They should not matter for the conclusions. Appendix A.2 checks the first two.

| Choice | Value | Section |
| --- | --- | --- |
| Match urns that are left out | Those with a probability below $10^{-9}$ | A.1 |
| Distance between the match urns that are used | Two thirds of a standard deviation of the draw | A.1 |
| Largest goal difference that is followed | 7, 10 or 15 | A.3 |
| Edges on the scale for xG | One for every hundredth | 7.3 |
| Where the searches start | Between 60% and 165% of the rough fit | 8.2 |
| When a search stops | When a move lowers the error by less than 1 | 7.8 |

### The tempo pool

With a tempo pool, the tempo urn is drawn from a larger pool before each match. The fewer balls are drawn, the more the urns differ from match to match, and the more the number of shots varies. The table shows what happens to the predicted results. A gain is the mean difference in log score to the model without a pool, with its accuracy $d$ (section 7.9).

<!-- table B.7 tempo pool start -->
**What a tempo pool changes**

| Balls in the tempo urn | SD of the number of shots | Gain, training seasons | Gain, validation season |
| ---: | ---: | --- | --- |
| 5000 | 5.4 | -0.0002 ± 0.0000 | -0.0001 ± 0.0001 |
| 3500 | 5.5 | -0.0003 ± 0.0000 | -0.0002 ± 0.0001 |
| 2500 | 5.8 | -0.0004 ± 0.0001 | -0.0002 ± 0.0002 |
| 2000 | 6.0 | -0.0005 ± 0.0001 | -0.0003 ± 0.0003 |

In the Premier League, the second column is 5.8.
<!-- table B.7 tempo pool end -->

A tempo urn of about 2,500 balls gives the right variation. The results are predicted slightly worse with it in the training seasons, and no better in the validation season. The parameters were not fitted again with the pool.

### The earlier rule for the xG

An earlier version of the model had another rule for how good a chance is. A ball from a separate urn decided whether the chance was big, without looking at the teams. The shooting team then drew balls from its match urn and the defending team from its own, and the difference in red balls was added to a small shot urn for an ordinary chance or a large one for a big chance.

This rule left a hole in the xG between 0.20 and 0.29. A real shot in the hole could only be read as an unusually good ordinary chance, which counted as strong evidence of a good team. A weight of 1/100 was therefore set by hand to weaken it. Evidence that jumps like this makes no sense as football, and the weight was a workaround. The present rule was made so that a higher xG always speaks for a better team, without any such weight. The table compares the two.

| | Earlier rule, $\lambda = 0.3$ | Present rule, $\lambda = 0.3$ | Present rule, $\lambda = 3$ |
| --- | ---: | ---: | ---: |
| Fitted parameters | 17 | 14 | 14 |
| Error of the fit with $\lambda = 0.3$ | 53,986 | 54,198 | |
| Typical gap (section 8.3) | 2.3 | 2.3 | 2.1 |
| Score, training seasons | -0.9698 | -0.9710 | -0.9733 |
| Gain, training seasons | | -0.0013 ± 0.0007 | -0.0036 ± 0.0019 |
| Score, validation season | -0.9816 | -0.9839 | -0.9786 |
| Gain, validation season | | -0.0023 ± 0.0022 | 0.0030 ± 0.0037 |

The present rule follows the matches as well as the earlier one, with three parameters fewer. It does not predict the results better. In the training seasons it is slightly worse, and in the validation season the two cannot be told apart. The earlier rule without the weight, fitted again, scored -0.9695 in the training seasons and -0.9767 in the validation season. The present rule was chosen because it makes sense and needs no workaround, not because it scores better.

## B.8 Where the model does not fit reality

Section 8.3 compares the fitted model with the Premier League and explains the largest differences. This section describes three observations that are not understood. They are written down for later work, and the model has not been changed because of them. The causes below are ideas and have not been tested.

### The starting beliefs are too narrow

Before its first match, every team in the first season is believed to have 616 red balls with a standard deviation of 2. Later, nine in ten of the estimates lie between 604 and 622 red balls, which is a standard deviation of 5 or 6. The model thus starts out far too sure that the teams are equal. A promoted team starts at 603, also with a standard deviation of 2. That is probably too narrow as well, although promoted teams may be more alike than the whole league. Skill drifts by only half a ball per match, so it takes the model a long time to discover that a new team is much better or worse than expected.

The starting beliefs also depend on the weight of the xG:

| λ | $\tau_1$, first season | $\mu_2$, promoted teams | $\tau_2$, promoted teams |
| ---: | ---: | ---: | ---: |
| 0.03 | 7 | 612 | 4 |
| 0.1 | 5 | 613 | 3 |
| 0.3 | 5 | 612 | 3 |
| 1 | 4 | 609 | 2 |
| 3 | 2 | 603 | 2 |

How much the teams differed at the start is a fact about football, so it should not depend much on how the errors are weighted. There are three possible causes:

- The data may say little about these widths. In the simulated seasons of B.4, with $\lambda = 0.3$, the standard errors were 4.7 for $\tau_1$ and 2.2 for $\tau_2$. The value 2 can then be partly chance.
- The model may read the xG of real shots slightly wrong. A narrow starting belief makes the model learn more slowly, which limits the damage. The more the xG counts in the error, the stronger this effect would be, and that agrees with the table.
- The error may be a poor guide to the widths. It scores every shot on its own and does not ask how well all the shots of a match fit together.

A better fitting method could be to choose the parameters that make everything that happened in the matches as probable as possible. This is called *maximum likelihood*, and it is a common way to fit starting beliefs. It needs no $\lambda$, since shots and xG get their weights from the model itself. Section 7.4 gives the reason why it was not used: a few shots that the urns can hardly give could decide the parameters. That is less of a problem with the present rule for the xG, which can give every value from 0.01 to 0.99, but the method would still be more sensitive to the places where the model is wrong. A first step would be to try different widths, with the other parameters as they are, and see which ones each method prefers on real and on simulated seasons.

### The poorest shots come from weaker teams

In the Premier League, shots with an xG below 0.02 come from teams that are weaker than for the average shot. The difference is 0.047 points per match, with a standard error of 0.006. In the model it is 0.008. The figure in section 8.3 shows this at its left edge.

The cause lies in the rules. Skill decides which of the two shot urns is used, but not how good the chance in each of them is. In the model, 99% of the shots below 0.10 are ordinary chances, so within this range the xG is only luck and says nothing more about the teams.

This may cost something, since 75% of the real shots are below 0.10. How much better the predictions could be has not been measured. To use this information, skill would also have to affect how good an ordinary chance is, and that needs a change of the rules. If the model is to be improved, this is a natural place to begin.

### Shots with an xG between 0.25 and 0.30 come from weaker teams

These shots come from teams that are weaker than for the average shot by 0.063 points per match, with a standard error of 0.018. The shots just below and just above this range show no such difference. The dip rests on 1302 shots. It was found by looking at many ranges, so it may be partly chance.

If it is real, it may come from a certain kind of shot that often gets such an xG and that weaker teams depend more on, such as shots from set pieces. The data have the situation and the body part of every shot, so this can be examined. The model should not follow the dip in any case, since a higher xG is meant to always speak for a better team (section 5.5).
