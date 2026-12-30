# 6. Prediction

> **Done.** See the status table in [README.md](README.md).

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

Section 4.8 gives the probabilities of a home win, a draw and an away win when the match urns are known. Before the match, they are averaged over the match urns:

$$
P(\text{home win}) = \sum_{j, k} \omega(j, k) \thinspace P(\text{home win} \mid j, k)
$$

and the same for a draw and an away win.

## 6.5 Testing the formulas

The formulas are tested by letting a computer play three matchups by the rules of section 4.1, two million times each. The skills are known here, so only the match urns and the luck in the match vary. The weak team has 633 red balls in its skill pool, the strong team 707, and the two equal teams have 670 each. As in chapter 5, the parameters are those of the rough fit of appendix B.3.

<!-- table 6.5 start -->
**Predictions from known skill, and simulated matches**

| Quantity | Weak against strong, formula | Weak against strong, simulated | Two equal teams, formula | Two equal teams, simulated | Strong against weak, formula | Strong against weak, simulated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shots, home team | 7.14 | 7.14 | 13.88 | 13.88 | 20.28 | 20.28 |
| Shots, away team | 18.26 | 18.26 | 11.52 | 11.52 | 5.12 | 5.11 |
| Shots, home team, standard deviation | 3.55 | 3.55 | 4.46 | 4.46 | 4.78 | 4.79 |
| Shots, away team, standard deviation | 4.72 | 4.72 | 4.24 | 4.24 | 3.04 | 3.04 |
| xG of home shot, level | 0.0935 | 0.0936 | 0.1084 | 0.1084 | 0.1278 | 0.1279 |
| xG of home shot, home team leads | 0.1207 | 0.1207 | 0.1378 | 0.1379 | 0.1595 | 0.1595 |
| xG of home shot, away team leads | 0.0916 | 0.0917 | 0.1053 | 0.1053 | 0.1231 | 0.1229 |
| xG of away shot, level | 0.1206 | 0.1206 | 0.1029 | 0.1029 | 0.0892 | 0.0892 |
| xG of away shot, home team leads | 0.1165 | 0.1166 | 0.1002 | 0.1002 | 0.0877 | 0.0878 |
| xG of away shot, away team leads | 0.1515 | 0.1515 | 0.1315 | 0.1314 | 0.1157 | 0.1157 |
| Home win | 0.0807 | 0.0808 | 0.4432 | 0.4430 | 0.8468 | 0.8465 |
| Draw | 0.1769 | 0.1773 | 0.2742 | 0.2744 | 0.1180 | 0.1183 |
| Away win | 0.7424 | 0.7419 | 0.2826 | 0.2826 | 0.0352 | 0.0351 |

The formula lies within two standard errors of the simulation for 37 of the 39 values, and the largest gap is 3.1 standard errors.
<!-- table 6.5 end -->

The table also shows what the rules lead to. The same team gets clearly better shots when it leads. The strong team wins 85% of its home matches against the weak one, and 74% away.

## 6.6 Testing the predictions

A prediction is an honest one if what is predicted with a probability of 40% also happens in 40% of the cases. This tests more than the formulas, since the predictions now build on what the inference has found out about the teams.

To test it, 100 leagues of twenty teams played two seasons each, with skill changing at random between the matches as in section 5.11. Before every match, its result was predicted from the shots of the matches before it. The predictions were then put into bins of 5 percentage points. The figure compares the average prediction in each bin with how often the outcome happened. The bars are two standard errors to each side.

![Predicted probabilities against how often the outcome happened](figures/6-calibration.png)

The dots lie on the line in all three panels. The predictions are honest, from the most certain to the least. The inference makes two simplifications that could have spoiled this: it treats the teams as independent, and it does not know that all its estimates can be too high or too low together (section 5.11). Neither leaves a visible mark on the predictions.

<!-- score 6.6 start -->
The predictions are also nearly as sharp as they can be. The probability given to what really happened is 41.5% on average, against 42.6% if the true skills had been known. These are geometric means, which fit probabilities because they punish a prediction that was almost sure and wrong.
<!-- score 6.6 end -->

No draw is predicted with a probability above 30%. That is how the model works: a draw is never the most probable result, even between equal teams.

Like the tests of chapter 5, this one uses the rough fit and a drift of 0.002. Appendix B.6 repeats it with the fitted parameters.
