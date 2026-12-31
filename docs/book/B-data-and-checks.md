# Appendix B. Data and checks

This appendix holds the evidence behind chapters 4 to 8. It starts with the averages that formulas and simulated matches are compared through (B.1). Then come the real shots by game state, which are the reason for the rules about the team in the lead (B.2). B.3 and B.4 use simulated matches, where the truth is known, to show what the fit and the inference can find out. B.5 lists the choices that were made by hand, B.6 describes places where the fitted model does not fit reality and the cause is not known, B.7 shows the xG of real shots and of the model in histograms, and B.8 follows the team that changed the most within a season.

## B.1 The formulas over the match urns

Chapter 4 gives the formulas for each step once the step before is known. To compare them with many matches, they have to be averaged over everything that can happen before that step, above all over the match urns. This section gives those averages.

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

The numbers behind the figure of section 4.9 are in [formulas_and_simulation.csv](../../results/chapter4/formulas_and_simulation.csv), with the formula and the simulation side by side. Together the two teams have 26 (low), 34 (middle) or 42 (high) red balls in their skill pools, and the home team has 6 fewer than the away team (weaker), as many (equal), or 6 more (stronger). The parameters are the example values of section 4.2.

## B.2 Shots and the game state

This section looks at how the shots in the Premier League change with the game state. It is the reason why the rules of section 4.1 treat a team in the lead differently.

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

Each group is then split by game state: the home team leads, the score is level or the away team leads. This gives 27 cells. A match can visit several cells, and the goal that changes the game state belongs to the state it ends.

The figure shows four averages in each cell. The bars are two standard errors to each side, found by drawing the cell's matches again at random 2,000 times.

![Shots per minute, home share of shots and average xG in the 27 cells](figures/B2-game-state.png)

The table shows what changes when a team takes the lead, averaged over the three levels of combined strength. The shots per minute are corrected for two other things: shots do not come equally often in every minute of a match, and there are few of them in the two minutes after a goal, while play restarts.

<!-- table B.2 lead start -->
**What changes from a level score to a lead**

| In the lead | Home team is | The leader's share of the shots | xG of the leader's shots | Shots per minute |
| --- | --- | --- | --- | --- |
| Home team | Weaker | -6 points | +0.023 | -2% |
| Home team | Equal | -10 points | +0.031 | -3% |
| Home team | Stronger | -7 points | +0.025 | -6% |
| Away team | Weaker | -5 points | +0.029 | -2% |
| Away team | Equal | -5 points | +0.028 | +1% |
| Away team | Stronger | -6 points | +0.027 | +5% |
<!-- table B.2 lead end -->

The leading team takes a smaller share of the shots, by 5 to 10 percentage points. It gets better shots: the xG is 0.023 to 0.031 higher. The number of shots hardly changes, and it goes in both directions.

The game state itself is the likely cause. The main other explanation is form: a team having a good day both leads more often and has more and better shots. Form would raise the leading team's share of the shots, but the share falls. Form would raise the xG, but hardly by this much. At a level score, the xG of a stronger team's shots is only 0.013 higher than a weaker team's, and the leading team gains about twice that. Red cards can change both the score and the shots, but the data does not show them.

The rules of section 4.1 take the game state into account in the two places where the data calls for it. The leading team draws fewer balls to decide who shoots, which gives it a smaller share of the shots. When the leading team shoots, the defending team draws fewer balls against it, so its shots are big chances more often and have a higher xG. The tempo urn is the same in every game state.

## B.3 What the fit can recover

This section tests the fitting method of chapter 7 on matches where the right answer is known. A computer played ten seasons by the rules of chapter 4, as many as the training seasons have. The three weakest teams were replaced after each season. The true parameters are the fitted ones of chapter 8, and the weight is $\lambda = 3$, so the test says what can be expected of the fit to the Premier League. Only the starting beliefs are different. Their standard deviations are 6 red balls in the first season and 4 for promoted teams, instead of 2, because one question is whether the fit can find them (B.6). As section 7.3 assumes, the xG of each shot was moved a random distance from the urn's value, within the triangle.

### The parameters

The search was run from twenty random starting points, where each parameter was between 60% and 165% of its true value. One of them never finished, as explained below. The figure shows how the error fell in the other nineteen.

![The error of nineteen searches after each move](figures/B3-searches.png)

The table compares the results with the truth. The last column is another test: the model was fitted to 18 other sets of ten seasons, played with the same true parameters. These searches started from the truth, since the question here is how much luck in the matches moves the best fit.

<!-- table B.3 parameters start -->
**True and fitted parameters in ten simulated seasons**

| Parameter | True | Best search | 18 of the 19 searches | 18 other sets of seasons |
| --- | ---: | ---: | --- | --- |
| $m_t$ | 254 | 252 | 252 to 252 | 253 to 255 |
| $M_u$ | 1449 | 1422 | 1319 to 1450 | 1422 to 1450 |
| $x_H$ | 4 | 4 | 3 to 6 | 3 to 4 |
| $K_s$ | 1057 | 1020 | 729 to 1123 | 960 to 1135 |
| $K_L$ | 12 | 14 | 10 to 16 | 8 to 16 |
| $K_a$ | 23 | 29 | 14 to 34 | 22 to 23 |
| $K_d$ | 31 | 38 | 20 to 44 | 30 to 31 |
| $K_T$ | 3 | 3 | 2 to 3 | 3 to 3 |
| $w_o$ | 47 | 47 | 46 to 48 | 47 to 47 |
| $w_b$ | 4 | 4 | 4 to 4 | 4 to 4 |
| $\sigma$ | 0.00036 | 0.00040 | 0.00032 to 0.00062 | 0.00030 to 0.00041 |
| $\tau_1$ | 6 | 7 | 5 to 12 | 3 to 28 |
| $\mu_2$ | 603 | 604 | 592 to 609 | 594 to 606 |
| $\tau_2$ | 4 | 5 | 4 to 7 | 3 to 9 |
<!-- table B.3 parameters end -->

The best search ends close to the truth in most of the parameters. The exceptions are $K_a$ and $K_d$, which are both about a quarter too high. Its error is 325,988, slightly more than the 325,971 of the true parameters. The search has therefore not found the best fit, since the best fit to a set of matches always fits them at least as well as the truth does. A search that started from the truth itself ended at 325,959, 12 below it. In the 18 other sets, such searches ended between 1 and 88 below the truth.

A single search is not to be trusted. Eighteen of the twenty came near the truth, but none of them beat the true parameters. The best one stopped 18 above them and the others between 55 and 443 above, in places that are only the lowest nearby (section 7.8). That is often more than what luck in the matches amounts to, so the search must be run from many places and the best end point used. Even twenty places were not quite enough here, although the best end point was only 0.01% from the lowest error that was found.

The last two searches failed. In their first moves, both jumped to starting beliefs with a standard deviation of more than 80 red balls. In one of them, the next move gave beliefs so far from the shots that the inference divided zero by zero. The search should then have tried a smaller move, but it stops instead, and it ended with more than twice the error of the others. The other one became so slow and needed so much memory that the computer stopped it, since the inference must consider far more match urns when the beliefs are that wide. The fit in chapter 8 did not start this way. It searched from random places with $\lambda = 0.3$, and used $\lambda = 3$ only from the best places where those searches ended. All its searches finished close to each other, and none of them met any of these problems.

The numbers $M_u$, $K_s$ and $\sigma$ are off together, because they do nearly the same thing. A smaller match urn gives more form on the day, which makes the stronger team's advantage less certain. So does deciding who shoots with fewer balls. The draws $K_a$ and $K_d$ can also be changed together with little effect. The fit therefore says more about such groups than about each parameter in them.

The starting beliefs are found less well than the rest. In the 18 other sets, the standard deviation in the first season ended anywhere from 3 to 28 red balls, where the truth was 6. For promoted teams it ended from 3 to 9, where the truth was 4. Twenty teams that start once say little about how different teams are when they start.

The next figure shows how the error rises when one parameter is moved away from the truth and the others stay. Every curve has its lowest point close to the true value, so there is something in the data that holds each parameter in place.

![The rise of the error when one parameter is moved](figures/B3-slices.png)

The level of the league, $\mu_1$, is not in the figure, because it cannot be found. All teams were moved 100 or 200 red balls up or down, and the other parameters were fitted again. The error then ended between 67 and 389 above the lowest one, and there was no pattern in it: 100 up was the worst, and 200 up was among the best. Searches on the same seasons that start from different places differ just as much. This is why $\mu_1$ is fixed in section 7.7.

### What one season can tell apart

The validation and the test each have one season of 380 matches. To see what that is enough for, ten leagues were played for twelve seasons each. Elo and the fixed rates were fitted on the first ten, and the urn model used the true parameters. The last two seasons of each league give twenty comparisons of the kind in section 7.9. The table also compares the true urn model with versions where one parameter is half or twice what it should be. Twice $K_s$ is left out, since that would be more balls than a match urn holds. The last three columns count the seasons where the mean of $\Delta$ was above $d$, between $-d$ and $d$, and below $-d$.

<!-- table B.3 validation start -->
**The true urn model against others, on average over twenty simulated seasons**

| Compared with | Mean of Δ | Accuracy d | Above d | Between | Below -d |
| --- | ---: | ---: | ---: | ---: | ---: |
| Elo | 0.0173 | 0.0095 | 16 | 4 | 0 |
| Fixed rates | 0.2488 | 0.0291 | 20 | 0 | 0 |
| Half $\sigma$ | 0.0161 | 0.0089 | 17 | 3 | 0 |
| Twice $\sigma$ | 0.0029 | 0.0037 | 9 | 9 | 2 |
| Half $K_s$ | 0.0052 | 0.0056 | 8 | 12 | 0 |
| Half $x_H$ | 0.0017 | 0.0034 | 4 | 16 | 0 |
| Twice $x_H$ | 0.0095 | 0.0067 | 16 | 4 | 0 |
<!-- table B.3 validation end -->

One season is usually enough to tell the urn model from Elo. With the true parameters, the mean of $\Delta$ is 0.017, and $d$ is 0.010. The urn model came out as better in 16 of the 20 seasons, and in the other four the season could not tell. Against the fixed rates there was never any doubt. These numbers are the best that can be hoped for, since real matches do not follow the rules of the urns exactly, and the real parameters are not known.

One season says little about a single parameter. In these tests, a parameter was half or twice what it should be, and the season could not see it in about half of the cases. The parameters must therefore be chosen on the training seasons, where shots and xG say far more than the results do. The validation season can only reveal large mistakes, and the choice of $\lambda$ will matter little unless it leads to very different parameters.

## B.4 How noisy the signals of skill are

This section shows how much luck there is in everything that tells us about a team's skill. One team is followed through ten simulated seasons, where its true skill is known. The estimate comes from the inference of chapter 5, with the fitted parameters. This is therefore what can be expected from the inference with real teams, if they follow the rules of the model.

The team's skill is constant in the first season, and then rises and falls twice, between 606 and 620 red balls. Over a season, that makes it anything from the 4th to the 18th best team in the league. The other teams' skill changes too, along the same kind of curves as in section 5.10.

The estimate and the true skill are compared with three signals:

- *Points* are what the team got.
- *Expected points from the match urn* are what the two match urns of a match would give on average, by the formulas of section 4.8. They include the luck of the day's form, but no luck in the match itself. Nobody can see them in real football.
- *Expected points from the shots and the estimate* remove the luck of whether a shot goes in. The real match is followed shot by shot. With the probability given by its xG, each shot could have ended the other way. Then the match would have continued differently, so the later shots no longer count. The rest of that match is filled in with what the two teams' estimates from before the match lead us to expect in the rounds left, given the score. The expected points are the average over the real match and all these alternatives.

![One team's true skill, estimate, points and expected points through ten seasons](figures/B4-signals.png)

Orange is the true skill and blue is the estimate, read on the left axis. The signals are read on the right axis. The axes are lined up so that equal heights mean equal skill: a team with that many red balls would average that many points against an average team.

Points are by far the noisiest signal. Over five matches, the team averages anything from 0 to 3 points per match. Not even a whole season is enough to even out the luck, as the table shows. In season 3 its skill would give 65 points on average, but it gets 76 and wins the league with the 6th best skill. In season 7 it gets 7 points fewer than its skill would give and finishes 9th with the 4th best.

<!-- table B.4 start -->
**The team's ten seasons**

| Season | Points | Points its skill would give | Place by points | Place by true skill |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 54 | 49 | 10 | 10 |
| 2 | 55 | 63 | 10 | 6 |
| 3 | 76 | 65 | 1 | 6 |
| 4 | 56 | 44 | 12 | 13 |
| 5 | 41 | 33 | 14 | 18 |
| 6 | 51 | 52 | 10 | 11 |
| 7 | 60 | 67 | 9 | 4 |
| 8 | 56 | 57 | 10 | 9 |
| 9 | 36 | 35 | 16 | 17 |
| 10 | 49 | 39 | 12 | 12 |
<!-- table B.4 end -->

Even the match urn is a noisy signal. In a single match, its expected points are typically 0.37 away from what the true skill would give, against 1.18 for the points. Averaged over five matches in the first season, when the skill never changes, it still goes from 0.3 too low to 0.4 too high. In this model, a run of good or bad form can be nothing but luck.

Expected points from the shots and the estimate are calmer, but late. They are typically only 0.31 away from what the true skill would give. That is not because the shots say more than the match urn, but because the estimate builds on all the earlier matches. For the same reason they fall behind when the skill changes: on average they are 0.12 too low while it rises, and 0.09 too high while it falls. The match urn has no such delay.

The estimate has the same two faults, an error and a delay. The error comes from the luck in the signals: in the first season, after the first five matches, it still goes from 2 red balls too low to 1 too high. The delay comes from the inference being careful. A few good matches can just as well be luck, so it has to see more of them before it moves far. On average the estimate is 2.5 red balls too low while the skill rises, and 0.9 too high while it falls. Both are small against the 14 red balls between the team's best and its worst.

The estimate can therefore never follow the true skill exactly. A larger $\sigma$ would shorten the delay, but the estimate would then follow more of the luck. The 80% interval holds the true skill in 65% of the matches here, which is too few. One reason is that the inference expects skill to change at random from match to match, while this team's skill keeps moving the same way for more than two seasons at a time. Another is chance, since an estimate that is off stays off for many matches, and this is only one team. Section 5.11 has the same test with many teams.

## B.5 Choices made by hand

Most numbers in the model are fitted, but some were set by hand, and so were parts of the method. This section lists them. The first table has the choices that could change the results.

| Choice | Value | How it was made | Section |
| --- | --- | --- | --- |
| Rounds in a match, $n$ | 900 | Ten a minute. More always fits slightly better, but almost nothing is left to gain. | 7.7 |
| Balls in the tempo urn, $M_t$ | 9000 | Large enough that one ball hardly matters: it changes the number of shots by 0.1 a match. Only the red share counts. | 7.7 |
| Balls in a shot urn, $X$ | 100 | The xG then moves in steps of 0.01, as in the data. | 7.7 |
| Red balls in the two urns that shot urns are drawn from | $X - 2$ in both | Both kinds of chance can then give every xG from 0.01 to 0.99. | 4.1 |
| When a shot urn is full | At the second white ball | Tried from the second to the sixth, and with one more or fewer for the ordinary urn. The second gave the lowest error. | 4.1 |
| Balls in the skill pool, $M_s$ | 1500 | One ball should not be worth more than a team's typical change from match to match. See below. | 7.7 |
| Level of the first season's teams, $\mu_1$ | 616 | The middle of an early, rough fit. The data cannot determine it. | 7.7, B.3 |
| What the error counts | Shots, the home team's share of them, and xG | Goals and results are left out, since they are mostly luck and are needed to choose $\lambda$. The first version scored the home and the away shots separately. It was changed because the home share then varied far too much on real data. | 7.5 |
| Weight of the xG, $\lambda$ | 3 | Chosen among five values with the training and the validation season. The rule for this was made after the first fits had been seen, but before the final ones. | 7.9, 8.2 |
| Tempo pool | Not used | Tried on the fitted model. It does not improve the predictions. See below. | 8.3 |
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
| Where the searches start | Between 60% and 165% of the values in the rough fit. See below. | 8.2 |
| When a search stops | When a move lowers the error by less than 1 | 7.8 |

### Tried during development

Some pieces of work are not part of the model, but decided something about it. Their code is only in the git history, so the numbers here cannot be reproduced with the scripts.

One is a rough fit, which was made to see whether the model was able to fit the data at all. Each team's final points stood in for its skill, and the parameters were changed until the average shots and xG in the 27 cells of B.2, and the spread of the xG, came as close to the Premier League as possible. The model could follow both the teams and the game state, and its typical gap (section 8.3) was 2.3, against 2.1 for the present fit. Two things remain from it: the level $\mu_1 = 616$, and the values that the searches of section 8.2 start around.

The size of the skill pool was judged from Elo ratings of the training seasons. The lowest and the highest team are about 396 Elo points apart, and the results are predicted best if a team's strength changes by about 7 points from one match to the next. That calls for at least 57 levels of skill between the lowest and the highest team. With 1500 balls there are fewer. Nine in ten of the estimates lie within 18 red balls (appendix B.6). The skill pool is thus coarser than this argument asks for. The inference still works with it, since skill can stay the same or change by a ball with some probability, and the test in section 5.11 comes out right.

Another is a *tempo pool*, from which the tempo urn is drawn before each match, so that some matches have more shots than others. A tempo urn of about 2,500 balls gives the number of shots the same variation as in the Premier League. The results are then predicted slightly worse in the training seasons and no better in the validation season, so the pool was left out. The other parameters were not fitted again with it.

The last is an earlier rule for how good a chance is. A ball from a separate urn decided whether the chance was big, without looking at the teams, and the difference in red balls between the two teams' draws was then added to a small or a large shot urn. This rule left a hole in the xG between 0.20 and 0.29. A real shot in the hole could only be read as an unusually good ordinary chance, which counted as strong evidence of a good team, and a weight of 1/100 had to be set by hand to weaken it. Evidence that jumps like this makes no sense as football, and the weight was a workaround. The present rule needs no such weight, and a higher xG always speaks for a better team. It follows the matches as well as the earlier one with 14 fitted parameters instead of 17. It does not predict better: with the same $\lambda = 0.3$ it is slightly worse in the training seasons, by 0.0013 with an accuracy of 0.0007, and the validation season cannot tell the two apart. It was chosen because it makes sense, not because it scores better.

## B.6 Where the model does not fit reality

Section 8.3 compares the fitted model with the Premier League and explains the largest differences. This section describes three observations that are not understood. They are written down for later work, and the model has not been changed because of them. The causes below are ideas and have not been tested. Two ideas about form, also for future work, come last.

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

- The data say little about these widths, so chance may be part of it. This is the case in the simulated seasons of B.3. A true value of 4 for promoted teams was fitted as 3 in four of 18 sets, but never as 2. An earlier run of the same test, with other random draws, gave 2 in four of 18 sets, so it does happen. For the first season chance is a weaker explanation: with a true value of 6, no set gave less than 3 in either run.
- The model may read the xG of real shots slightly wrong. A narrow starting belief makes the model learn more slowly, which limits the damage. The more the xG counts in the error, the stronger this effect would be, and that agrees with the table.
- The error may be a poor guide to the widths. It scores every shot on its own and does not ask how well all the shots of a match fit together.

A better fitting method could be to choose the parameters that make everything that happened in the matches as probable as possible. This is called *maximum likelihood*, and it is a common way to fit starting beliefs. It needs no $\lambda$, since shots and xG get their weights from the model itself. Section 7.4 gives the reason why it was not used: a few shots that the urns can hardly give could decide the parameters. That is less of a problem with the present rule for the xG, which can give every value from 0.01 to 0.99, but the method would still be more sensitive to the places where the model is wrong. A first step would be to try different widths, with the other parameters as they are, and see which ones each method prefers on real and on simulated seasons.

### The poorest shots come from weaker teams

In the Premier League, shots with an xG below 0.02 come from teams that are weaker than for the average shot. The difference is 0.047 points per match, with a standard error of 0.006. In the model it is 0.008. The figure in section 8.3 shows this at its left edge.

The cause lies in the rules. Skill decides whether a shot is an ordinary or a big chance, but not how good a chance of each kind is. In the model, 99% of the shots below 0.10 are ordinary chances, so within this range the xG is only luck and says nothing more about the teams.

This may cost something, since 75% of the real shots are below 0.10. How much better the predictions could be has not been measured. To use this information, skill would also have to affect how good an ordinary chance is, and that needs a change of the rules. If the model is to be improved, this is a natural place to begin.

One idea for future work is to let both teams draw balls from their match urns to decide the colours of a fixed share of the shot urn. The rest would be filled as now. The difference in skill would then also affect how good each kind of chance is, not just how likely it is. This probably complicates the model more than it is worth, and it would need a new fit, but it has the potential to fit the data better with enough training data.

### Shots with an xG between 0.25 and 0.30 come from weaker teams

These shots come from teams that are weaker than for the average shot by 0.063 points per match, with a standard error of 0.018. The shots just below and just above this range show no such difference. The dip rests on 1302 shots. It was found by looking at many ranges, so it may be partly chance.

If it is real, it may come from a certain kind of shot that often gets such an xG and that weaker teams depend more on, such as shots from set pieces. The data have the situation and the body part of every shot, so this can be examined. The model should not follow the dip in any case, since a higher xG is meant to always speak for a better team (section 5.5).

### Two ideas about form

One idea is to remove the match urn and let the teams draw straight from their skill pools. The draws during a match are so random that the data may say too little about the difference between the match urn and the skill pool for the match urn to be needed for good results. The model would then be simpler, but it would have no form on the day.

The opposite idea is to add a *form pool* between the skill pool and the match urn. Before each match, a part of the balls in the form pool would be exchanged with balls from the skill pool, and the match urn would then be drawn from the form pool. Over about five matches, for example, the whole form pool would probably have been exchanged. Form would then vary around the skill over time, instead of starting afresh in every match. This would make the model more complicated, and it would probably need much more data than there is now to show a significantly better fit.

## B.7 The xG of the shots in the 27 cells

Section 8.3 compares averages. The figures below show the whole distribution of the xG in each of the 27 cells of B.2, with the fitted model on top. The rows are the nine groups of matches, by the two teams' combined strength and by whether the home team is weaker, equal or stronger. Each bar covers 0.05 of the xG scale.

The scale is logarithmic, so that the few shots with a high xG can be seen: each line is ten times the one below it. Shares below 0.1% fall outside. In the smallest cells a single shot is more than that, so the low bars there are mostly chance.

The shares of the fitted model come from the same calculation as in section 8.3. In each cell, a certain share of its shots are big chances, and this share decides the whole distribution (section 4.7).

![The xG of a home shot in the 27 cells, in the Premier League and the fitted model](figures/B7-home-xg.png)

![The xG of an away shot in the 27 cells, in the Premier League and the fitted model](figures/B7-away-xg.png)

The model has the right overall shape in every cell. Most shots are poor, and there is a long and nearly flat tail that is thicker for the team in the lead. The spread is also right. Over all shots, the standard deviation of the xG is 0.161 in the Premier League and 0.159 in the model, and the skewness is 2.6 in both.

The details differ in the same way in nearly all the cells. The Premier League has a dip between 0.15 and 0.25, with 1.6% of the shots, where the model has 4.0%. The ordinary and the big chances of real football are thus more clearly apart than in the model, where the two kinds overlap. The model also has too many shots between 0.65 and 0.75, and too few between 0.75 and 0.80. That peak is mostly penalties, which always have an xG of 0.761 and are 1.1% of all shots. The model has no rule for penalties.

## B.8 The team that changed the most within a season

Appendix B.4 compares the signals of skill for a simulated team. This section does the same for a real one: the team whose estimate moved the furthest within a season, measured from its lowest to its highest value. A team's first season in the data, or after promotion, is left out. The estimate then moves mostly because the model is learning about a new team. That leaves 170 seasons, and `results/chapter8/changes.csv` lists them all.

The typical change is 4 or 5 red balls. The largest is 10, for Tottenham in 2024/25. The figure shows that season and the one before. The season after is the test season, which stays closed for now. The estimate is the one from before each match, and the points are from the match itself. The signals and the axes are the same as in B.4, but the true skill and the match urns are missing, since nobody can see them in real football.

![Tottenham's estimate, points and expected points in 2023/24 and 2024/25](figures/B8-changed-most.png)

The estimate rises to 616 red balls after seven matches, and falls to 606 before the last one. The two 80% intervals, from 613 to 618 and from 604 to 609, do not overlap, so the model is fairly sure that the team became weaker. Still, the largest of 170 changes has probably had some help from luck.

The points fell much more than the estimate. Tottenham got 66 points in the first of these seasons and 38 in the second, while the expected points from the shots and the estimate fell only from 56 to 54. The team was thus lucky in the first season and very unlucky in the second, if the model is right. In the last ten matches it got 0.4 points per match, where the shots and the estimate say 1.2. The expected points may be too high there, since they build on an estimate that follows a change with a delay (B.4).
