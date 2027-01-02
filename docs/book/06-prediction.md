# 6. Prediction

This chapter predicts the next match. Chapter 5 went from matches to what we believe about the teams' skill, and now we go the other way: from the beliefs to how many shots each team will take, how good they will be, and how the match will end.

Chapter 4 already gives the answer when the match urns are known. Before a match they are not, so every prediction is an average over the match urns the teams may draw. Sections 6.1 to 6.4 give the formulas, and sections 6.5 and 6.6 test them on simulated matches.

## 6.1 The match urns before the match

Before the match, the beliefs about the two teams are $\pi_H$ and $\pi_A$, with the drift of section 5.7 included. The home team draws $j$ red balls into its match urn with a probability that is averaged over the skill it may have:

$$
\omega_H(j) = \sum_{s} \pi_H(s) \thinspace h(j \mid s, M_s, M_u)
$$

The probability $\omega_A(k)$ that the away team draws $k$ is found in the same way. The beliefs are independent of each other (section 5.6), and so are the draws, so a pair of match urns has the probability

$$
\omega(j, k) = \omega_H(j) \thinspace \omega_A(k)
$$

This takes in both what we do not know about the teams and their form on the day. Pairs of match urns that would tie for ever are left out, and the rest are scaled to add up to 1.

## 6.2 Number of shots

The number of shots in the whole match is the same for all teams (section 4.4), but how the shots are shared depends on the match urns and on the score. The probability that the home team takes the next shot changes when a team takes or loses the lead. The match is therefore followed from shot to shot, as in section 4.8, now with the number of home shots next to the goal difference.

Suppose first that the match urns are known. Let $C_i(d, y)$ be the probability that after $i$ shots, the home team is $d$ goals ahead and has taken $y$ of the shots. Every match starts at $C_0(0, 0) = 1$. There are four ways to get to $d$ and $y$ with the next shot: a home shot that misses, a home shot that is a goal, an away shot that misses and an away shot that is a goal. With $a_g$ and $b_g$ for the probabilities of a home and an away goal (section 4.8), this gives

$$
\begin{aligned}
C_{i+1}(d, y) = {} & \big(q_{g(d)} - a_{g(d)}\big) C_i(d, y - 1) + a_{g(d-1)} \thinspace C_i(d - 1, y - 1) \\
& + \big(1 - q_{g(d)} - b_{g(d)}\big) C_i(d, y) + b_{g(d+1)} \thinspace C_i(d + 1, y)
\end{aligned}
$$

where $g(d)$ is the game state when the home team is $d$ goals ahead. Adding up over the goal differences gives the probability of $y$ home shots in a match with $i$ shots:

$$
P(N_H = y \mid N = i, j, k) = \sum_d C_i(d, y)
$$

The away team takes the other $i - y$ shots. Weighting by the probability of each number of shots in the match gives the number of shots of each team:

$$
P(N_H = y \mid j, k) = \sum_i P(N = i) \sum_d C_i(d, y), \qquad
P(N_A = y \mid j, k) = \sum_i P(N = i) \sum_d C_i(d, i - y)
$$

Before the match, all of these are averaged over the match urns, for example

$$
P(N_H = y \mid N = i) = \sum_{j, k} \omega(j, k) \thinspace P(N_H = y \mid N = i, j, k)
$$

The same weights can be used when the number of shots is given, because the number of shots says nothing about the match urns.

## 6.3 The xG of a shot

The xG of a shot depends on which team takes it, on the match urns and on the game state. It is predicted for each team and each game state: if the home team takes a shot while the score is level, how good will it be?

The fact that the shot is taken says something about the match urns. Match urns that give the home team many shots in that game state count more, because such a shot more often comes from one of those. Let $T_g(j, k)$ be the expected number of shots in game state $g$ (appendix B.1). The expected number of home shots with xG $v$ is then $T_g(j, k) \thinspace \ell_H(v \mid g, j, k)$, with $\ell_H$ from section 5.2, and the expected number of home shots of any xG is $T_g(j, k) \thinspace q_g(j, k)$. The prediction is the share of the home shots that have xG $v$:

$$
P_H(v \mid g) = \frac{\sum_{j, k} \omega(j, k) \thinspace T_g(j, k) \thinspace \ell_H(v \mid g, j, k)}{\sum_{j, k} \omega(j, k) \thinspace T_g(j, k) \thinspace q_g(j, k)}
$$

The prediction for an away shot, $P_A(v \mid g)$, is the same with $\ell_A$ and $1 - q_g$.

## 6.4 The result

Section 4.8 gives the probabilities of a home win, a draw and an away win when the match urns are known. For a pair of skill pools with $s_H$ and $s_A$ red balls, they are averaged over the match urns the teams could draw:

$$
P(\text{home win} \mid s_H, s_A) = \sum_{j, k} h(j \mid s_H, M_s, M_u) \thinspace h(k \mid s_A, M_s, M_u) \thinspace P(\text{home win} \mid j, k)
$$

and the same for a draw and an away win. This takes in form on the day and the luck in the match, but not that we do not know the teams' skill.

That uncertainty is described by a distribution. Each pair of skill pools gives three result probabilities, and the pair itself has the probability $\pi_H(s_H) \thinspace \pi_A(s_A)$. All the pairs together show which result probabilities are possible, and how probable each of them is.

The prediction is the mean of this distribution:

$$
P(\text{home win}) = \sum_{s_H, s_A} \pi_H(s_H) \thinspace \pi_A(s_A) \thinspace P(\text{home win} \mid s_H, s_A) = \sum_{j, k} \omega(j, k) \thinspace P(\text{home win} \mid j, k)
$$

The last step puts in $\omega$ from section 6.1, so the mean can be computed without the distribution.

The figure shows the distribution for a made-up match, where the home team has 615 red balls on average and the away team 611. The beliefs are bell-shaped, with a standard deviation of 5 red balls in the left panel and 2 in the right, which is about what remains after a season (section 5.11). In each corner of the triangle, one result is certain, and it becomes less probable towards the opposite side. The triangle is split into small cells, and the colour of a cell shows how probable it is that the result probabilities lie in it.

![How uncertain the result probabilities are with wide and narrow beliefs about skill](figures/6-result-distribution.png)

<!-- distribution 6.4 start -->
The middle 80% of the distribution goes from 28% to 75% for a home win in the left panel, and from 42% to 64% in the right one. The mean is almost the same, 52% and 53%.
<!-- distribution 6.4 end -->

The cells lie along a curve because the result depends almost only on the difference in skill between the teams. Less uncertainty about skill makes the coloured part of the curve shorter.

## 6.5 Testing the formulas

The formulas are tested by letting a computer play three matchups by the rules of section 4.1, 200,000 times each. The skills are known here, so only the match urns and the luck in the match vary. The weak team has 604 red balls in its skill pool, the strong team 622, and the two equal teams have 613 each. As in chapter 5, the parameters are the fitted ones of chapter 8.

<!-- table 6.5 start -->
**Predictions from known skill, and simulated matches**

| Quantity | Weak against strong, formula | Weak against strong, simulated | Two equal teams, formula | Two equal teams, simulated | Strong against weak, formula | Strong against weak, simulated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shots, home team | 6.08 | 6.08 | 13.77 | 13.76 | 21.08 | 21.09 |
| Shots, away team | 19.32 | 19.31 | 11.63 | 11.62 | 4.32 | 4.31 |
| Shots, home team, standard deviation | 3.31 | 3.31 | 4.48 | 4.47 | 4.77 | 4.77 |
| Shots, away team, standard deviation | 4.73 | 4.73 | 4.28 | 4.28 | 2.78 | 2.78 |
| xG of home shot, level | 0.0969 | 0.0969 | 0.1034 | 0.1035 | 0.1107 | 0.1108 |
| xG of home shot, home team leads | 0.1271 | 0.1257 | 0.1352 | 0.1352 | 0.1441 | 0.1443 |
| xG of home shot, away team leads | 0.0963 | 0.0963 | 0.1025 | 0.1025 | 0.1094 | 0.1094 |
| xG of away shot, level | 0.1086 | 0.1085 | 0.1016 | 0.1016 | 0.0952 | 0.0948 |
| xG of away shot, home team leads | 0.1074 | 0.1076 | 0.1008 | 0.1006 | 0.0947 | 0.0944 |
| xG of away shot, away team leads | 0.1416 | 0.1418 | 0.1330 | 0.1327 | 0.1249 | 0.1268 |
| Home win | 0.0619 | 0.0612 | 0.4152 | 0.4146 | 0.8327 | 0.8333 |
| Draw | 0.1842 | 0.1839 | 0.3033 | 0.3049 | 0.1367 | 0.1361 |
| Away win | 0.7539 | 0.7549 | 0.2815 | 0.2804 | 0.0306 | 0.0306 |

The formula lies within two standard errors of the simulation for 38 of the 39 values, and the largest gap is 2.1 standard errors.
<!-- table 6.5 end -->

The table also shows what the rules lead to. The same team gets clearly better shots when it leads. The strong team wins 83% of its home matches against the weak one, and 75% away.

## 6.6 Testing the predictions

A prediction is an honest one if what is predicted with a probability of 40% also happens in 40% of the cases. This tests more than the formulas, since the predictions now build on what the inference has found out about the teams.

To test it, 100 leagues of twenty teams played two seasons each, the same leagues as in section 5.11. Before every match, its result was predicted from the shots of the matches before it. The predictions were then put into bins of 5 percentage points. The figure shows the leagues where skill changes as the inference assumes. It compares the average prediction in each bin with how often the outcome happened. The bars are two standard errors to each side.

![Predicted probabilities against how often the outcome happened](figures/6-calibration.png)

The dots lie on the line in all three panels. The predictions are honest, from the most certain to the least. The inference makes two simplifications that could have spoiled this: it treats the teams as independent, and it does not know that all its estimates can be too high or too low together (section 5.11). Neither leaves a visible mark on the predictions.

<!-- score 6.6 start -->
The predictions are also nearly as sharp as they can be. The probability given to what really happened is 41.6% on average, against 42.4% if the true skills had been known. These are geometric means, which fit probabilities because they punish a prediction that was almost sure and wrong.
<!-- score 6.6 end -->

<!-- favourites 6.6 start -->
Results that were predicted with a probability of 70% or more happened in 79.4% of the cases when skill changed as the inference assumes, and the average prediction was 79.9%. When skill followed the curves, they happened in 73.4%, and the average prediction was 76.0%.
<!-- favourites 6.6 end -->

The predictions are thus honest when skill changes as assumed. When it follows the curves, those of a clear favourite are too sure by two or three percentage points, because the estimates lag behind.

No draw is predicted with a probability much above 30%. That is how the model works: a draw is never the most probable result, even between equal teams.
