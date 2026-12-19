# 4. Model mechanics

> **Draft, not verified.** The claims in this chapter are not yet backed by figures or tables from the code. See the
> status table in [README.md](README.md).

This chapter defines the model: how a match is played with urns and balls, and how the mean, variance and skewness
of each step follow from the step before.

## 4.1 Containers and symbols

The model uses four kinds of urn and two kinds of marked ball, and every ball is red or white.

| Container | What it holds | Lifetime |
| --- | --- | --- |
| Skill pool | One per team; its red balls are the team's skill | Changes only between matches |
| Match urn | One per team, drawn from the skill pool; the home team's also holds h-marked balls | One match |
| Tempo urn | One, shared by both teams | Fixed |
| Shot urn | The attacking team's remaining balls and a set of x-marked balls | One shot |

The symbols follow one pattern. $M$ and $m$ count the balls and the red balls an urn holds, $K$ and $k$ the balls
and the red balls a team draws, and $X$ and $x$ the marked balls and the red marked balls. The last column says
whether a symbol is a parameter of the model, a team's skill, or drawn during a match. The chapter holds for any
values of the parameters; chapter 8 fits them to real data.

| Symbol | Meaning | Kind |
| --- | --- | --- |
| $M_s$, $m_s$ | Balls and red balls in a skill pool | Parameter; $m_s$ is the team's skill |
| $M_u$, $m_u$ | Balls drawn from the skill pool into a match urn, and red balls among them | Parameter; $m_u$ is drawn |
| $M_t$, $m_t$ | Balls and red balls in the tempo urn | Parameters |
| $n$ | Rounds per match | Parameter |
| $N$, $N_H$, $N_A$ | Shots in a match: total, home, away | Drawn |
| $K_s$, $k_s$ | Balls each team draws to decide who shoots, and red balls among them | Parameter; $k_s$ is drawn |
| $b$ | Big-chance margin | Parameter |
| $K_a$, $k_a$ | Balls drawn by the attacking team, and red balls among them | Parameter; $k_a$ is drawn |
| $K_d$, $k_d$ | Balls drawn by the defending team, and red balls among them | Parameter; $k_d$ is drawn |
| $c$ | Red balls cancelled, $c = \min(k_a, k_d)$ | Drawn |
| $x_H$ | Red h-marked balls in the home team's match urn | Parameter, at least 1 |
| $X_o$, $x_o$ | x-marked balls and red x-marked balls for an ordinary chance | Parameters |
| $X_b$, $x_b$ | x-marked balls and red x-marked balls for a big chance | Parameters |
| $X$, $x$ | Whichever x-marked set the shot uses | – |

The subscripts $H$ and $A$ mark the home and away team, for example $m_{u,H}$ and $m_{u,A}$ for the red balls each
team draws into its match urn. The lowercase subscripts $a$ and $d$ mark the attacking and the defending team,
whichever side each is on.

## 4.2 Before the match: skill pool and match urn

Skill change is the first step of a match, and it is not random. Whoever runs the model may change the number of red
balls in each team's skill pool between matches.

Each team then fills its match urn by drawing $M_u$ balls from its skill pool without replacement. The number of red
balls $m_u$ in the match urn is hypergeometric. With $p_s = m_s / M_s$:

$$
P(m_u = j) = \frac{\binom{m_s}{j}\binom{M_s - m_s}{M_u - j}}{\binom{M_s}{M_u}}
$$

- Mean: $E[m_u] = M_u p_s$
- Variance: $\mathrm{Var}(m_u) = M_u p_s (1 - p_s) \dfrac{M_s - M_u}{M_s - 1}$
- Skewness: $\dfrac{(M_s - 2 m_s)(M_s - 2 M_u)\sqrt{M_s - 1}}{(M_s - 2)\sqrt{M_u m_s (M_s - m_s)(M_s - M_u)}}$

The home team then adds $x_H$ red h-marked balls to its match urn. Its match urn holds $M_u + x_H$ balls, of which
$m_{u,H} + x_H$ are red; the away team's holds $M_u$ balls, of which $m_{u,A}$ are red. The h-marked balls are added, not drawn, so they add exactly $x_H$ to the home team's red balls:
the mean becomes $M_u p_s + x_H$, and the variance and skewness stay as above.

The match urns stay the same for the whole match. Every ball drawn from a match urn during a round goes back before
the next round.

After the match the h-marked balls are taken out, and every other ball goes back into its skill pool. Each skill pool
then holds $M_s$ balls, $m_s$ of them red, as before the match.

## 4.3 Each round: shot or not

Each of the $n$ rounds starts with one draw from the tempo urn. A red ball means a shot; a white ball ends the round.
The probability of a shot in a round is $p_t = m_t / M_t$, the same in every round, so the number of shots $N$ in a
match is binomial:

$$
P(N = j) = \binom{n}{j}\, p_t^{\,j} (1 - p_t)^{n - j}
$$

- Mean: $E[N] = n p_t$
- Variance: $\mathrm{Var}(N) = n p_t (1 - p_t)$
- Skewness: $\dfrac{1 - 2p_t}{\sqrt{n p_t (1 - p_t)}}$

## 4.4 Who shoots

When there is a shot, each team draws $K_s$ balls from its match urn without replacement. The team that draws more
red balls attacks and shoots; the other team defends.

A tie is redrawn. If both teams draw the same number of red balls, all drawn balls go back into the match urns and
both teams draw $K_s$ balls again, and this is repeated until one team draws more red balls than the other. That team
attacks.

The model takes the redraw to end. A tie repeats for ever only if both match urns hold balls of a single colour, the same in both. Only white cannot happen, because the home team's h-marked balls are red. Only red needs both teams to draw only red balls from their skill pools. That is impossible if either skill pool holds fewer than $M_u$ red balls, and otherwise so unlikely, unless both skill pools are mostly red, that the model ignores it.

The shot is a big chance if the attacking team drew at least $b$ more red balls than the defending team in the draw
that decided who attacks; otherwise it is an ordinary chance. All drawn balls then go back into the match urns.

The two draws are hypergeometric in the two match urns. With $k_{s,H}$ and $k_{s,A}$ the red balls the home and
away team draw:

$$
P(k_{s,H} = i) = \frac{\binom{m_{u,H} + x_H}{i}\binom{M_u - m_{u,H}}{K_s - i}}{\binom{M_u + x_H}{K_s}}, \qquad
P(k_{s,A} = j) = \frac{\binom{m_{u,A}}{j}\binom{M_u - m_{u,A}}{K_s - j}}{\binom{M_u}{K_s}}
$$

Only a draw that is not a tie decides the shot. Every redraw is from the full match urns, so each draw has the same
probabilities, and the outcome is that of a single draw given that it is not a tie. With the probability of a tie
$P_\text{tie} = \sum_i P(k_{s,H} = i)\,P(k_{s,A} = i)$, the probability $q$ that the home team attacks, and the
probabilities $\beta_H$ and $\beta_A$ that the shot is a home or an away big chance, are

$$
q = \frac{1}{1 - P_\text{tie}} \sum_{i > j} P(k_{s,H} = i)\,P(k_{s,A} = j)
$$

$$
\beta_H = \frac{1}{1 - P_\text{tie}} \sum_{i - j \ge b} P(k_{s,H} = i)\,P(k_{s,A} = j), \qquad
\beta_A = \frac{1}{1 - P_\text{tie}} \sum_{j - i \ge b} P(k_{s,H} = i)\,P(k_{s,A} = j)
$$

Each shot is therefore, independently of the others, a home ordinary chance with probability $q - \beta_H$, a home
big chance with probability $\beta_H$, an away ordinary chance with probability $1 - q - \beta_A$, or an away big
chance with probability $\beta_A$.

Given the $N$ shots of section 4.3, the home team's shots $N_H$ are binomial. The home share of shots is $S = N_H / N$, defined only for matches with at least one shot:

$$
P(N_H = j) = \binom{N}{j}\, q^{\,j} (1 - q)^{N - j}
$$

- Mean: $E[S] = q$
- Variance: $\mathrm{Var}(S) = q(1 - q) / N$
- Skewness: $\dfrac{1 - 2q}{\sqrt{N q (1 - q)}}$

## 4.5 The shot urn

The attacking team draws $K_a$ balls from its match urn and gets $k_a$ red balls. The defending team draws $K_d$
balls from its own match urn and gets $k_d$ red balls, then puts them back. Both draws are without replacement.

The defending team's red balls cancel the attacking team's red balls. The attacking team takes $c = \min(k_a, k_d)$
red balls out of its draw and puts the remaining $K_a - c$ balls, $k_a - c$ of them red, into the shot urn.

The x-marked set for the kind of shot is added to the shot urn: $X_o$ balls, $x_o$ of them red, for an ordinary
chance, and $X_b$ balls, $x_b$ of them red, for a big chance. The shot's xG is the red share of the shot urn:

$$
\text{xG} = g(k_a, k_d) = \frac{x + k_a - c}{X + K_a - c}
$$

The two draws are hypergeometric in the two match urns. Let the attacking team's match urn hold $M_{u,a}$ balls,
$m_{u,a}$ of them red, and the defending team's $M_{u,d}$ balls, $m_{u,d}$ of them red; for the home team these are
$M_u + x_H$ and $m_{u,H} + x_H$, and for the away team $M_u$ and $m_{u,A}$. The balls from section 4.4 went back,
so both draws are from full match urns. The h-marked balls count in both draws, so home advantage helps the home
team when it defends as well as when it attacks, and this is intended:

$$
P(k_a = i) = \frac{\binom{m_{u,a}}{i}\binom{M_{u,a} - m_{u,a}}{K_a - i}}{\binom{M_{u,a}}{K_a}}, \qquad
P(k_d = j) = \frac{\binom{m_{u,d}}{j}\binom{M_{u,d} - m_{u,d}}{K_d - j}}{\binom{M_{u,d}}{K_d}}
$$

Given the kind of shot, the xG distribution is a finite sum over the two draws. With
$P(i, j) = P(k_a = i)\,P(k_d = j)$ and $x$, $X$ the x-marked set for that kind of shot:

- Distribution: $P(\text{xG} = v) = \sum_{g(i, j) = v} P(i, j)$
- Mean: $\mu = \sum_{i, j} P(i, j)\,g(i, j)$
- Variance: $\sigma^2 = \sum_{i, j} P(i, j)\,\big(g(i, j) - \mu\big)^2$
- Skewness: $\sum_{i, j} P(i, j)\,\big(g(i, j) - \mu\big)^3 / \sigma^3$

## 4.6 The goal

One ball is drawn from the shot urn, and a red ball is a goal. The x-marked balls are then taken out, and all of the
attacking team's drawn balls, the cancelled ones included, go back into its match urn. For each shot the model
records the round, the attacking team, the xG and whether it was a goal.

Given the shot's xG, the goal is a single draw that succeeds with probability xG:

- Mean: $\text{xG}$
- Variance: $\text{xG}\,(1 - \text{xG})$
- Skewness: $\dfrac{1 - 2\,\text{xG}}{\sqrt{\text{xG}\,(1 - \text{xG})}}$

A team's goals in a match add up these draws, one for each of its shots. With $\text{xG}_1, \dots, \text{xG}_{N_H}$
the xG values of the home team's shots, its goals $G_H$ have the distribution given by the coefficients of $z^g$ in a
product with one factor per shot:

$$
\sum_g P(G_H = g)\, z^g = \prod_{j=1}^{N_H} \big(1 - \text{xG}_j + \text{xG}_j\, z\big)
$$

- Mean: $E[G_H] = \sum_j \text{xG}_j$
- Variance: $\mathrm{Var}(G_H) = \sum_j \text{xG}_j (1 - \text{xG}_j)$
- Skewness: $\sum_j \text{xG}_j (1 - \text{xG}_j)(1 - 2\,\text{xG}_j) \,/\, \mathrm{Var}(G_H)^{3/2}$

The away team's goals $G_A$ are the same over its $N_A$ shots.

## 4.7 The result

The result follows from the goals of the two teams. Given the xG values of both teams' shots, every shot's goal
draw is separate, so $G_H$ and $G_A$ are independent:

$$
P(\text{home win}) = \sum_{i > j} P(G_H = i)\,P(G_A = j), \qquad
P(\text{draw}) = \sum_i P(G_H = i)\,P(G_A = i), \qquad
P(\text{away win}) = \sum_{i < j} P(G_H = i)\,P(G_A = j)
$$

## 4.8 The formulas for nine matchups

The tables give the mean, variance and skewness of the shots, the home share of shots, the xG of a shot and the goals for nine kinds of matchup: three levels of the two teams' combined strength, each with the home team weaker, as strong, and stronger. The result (section 4.7) is left out. Each table has one row for each matchup and statistic, and four columns:

- **Formula:** this chapter's formulas with the example parameter values in the first table, chosen by hand before any fit. A matchup is given only by the red balls in the two skill pools.
- **Simulation:** the same matchups and parameters, played 40,000 times each by the rules of sections 4.2 to 4.6. It should agree with the formulas.
- **Premier League:** all 1,140 matches of 2023/24, 2024/25 and 2025/26, with xG from Understat. The matches are split in three by the two teams' summed final points, and in three by the home team's final points minus the away team's. Own goals count as goals, but not as shots. The example parameters are not expected to match these values.
- **Rough fit:** the formulas again, with parameters chosen to match the Premier League column (appendix B.1). Each group's values are averaged over the skill pools of its real matches, since a group holds teams of different strength.

In the model, the shot count does not depend on the teams (section 4.3), so its formula is the same for every matchup.

The other formula values are found in two steps: first the moments given the two match urns, then an average over the match urns that the skill pools can give.

**Given the match urns.** The home share of shots is binomial over the shots (section 4.4). Averaged over the number of shots, for matches with at least one shot, it has mean $q$, variance $q(1 - q)\,E[1/N]$ and third central moment $q(1 - q)(1 - 2q)\,E[1/N^2]$.

A home shot is an ordinary chance with probability $(q - \beta_H)/q$ and a big chance with probability $\beta_H/q$. Each kind has the xG distribution of section 4.5, with means $\mu_{H,o}$ and $\mu_{H,b}$. For an away shot, $1 - q$ and $\beta_A$ take the place of $q$ and $\beta_H$.

Each round gives a home goal with probability $\gamma_H$ and an away goal with probability $\gamma_A$:

$$
\gamma_H = p_t \big[(q - \beta_H)\,\mu_{H,o} + \beta_H\,\mu_{H,b}\big], \qquad
\gamma_A = p_t \big[(1 - q - \beta_A)\,\mu_{A,o} + \beta_A\,\mu_{A,b}\big]
$$

The rounds are independent given the match urns, so a team's goals are binomial over the $n$ rounds, with mean $n\gamma$, variance $n\gamma(1 - \gamma)$ and third central moment $n\gamma(1 - \gamma)(1 - 2\gamma)$.

**Over the match urns.** A pair of match urns has probability $P(m_{u,H})\,P(m_{u,A})$ from section 4.2. The average runs over parts $r$, each with a weight $\omega_r$:

- Home share and goals: one part for each pair of match urns, weighted by the pair's probability.
- xG of a home shot: two parts for each pair, ordinary and big chances, weighted by the pair's probability times $q - \beta_H$ and $\beta_H$. Match urns that give the home team more shots therefore count more, as they do when all home shots are pooled.
- xG of an away shot: the same, with $1 - q - \beta_A$ and $\beta_A$.

The weights are scaled to add up to 1. With $\mu_r$, $\sigma_r^2$ and $t_r$ the mean, variance and third central moment of part $r$:

- Mean: $\mu = \sum_r \omega_r \mu_r$
- Variance: $\sigma^2 = \sum_r \omega_r \big(\sigma_r^2 + (\mu_r - \mu)^2\big)$
- Skewness: $\sum_r \omega_r \big(t_r + 3(\mu_r - \mu)\sigma_r^2 + (\mu_r - \mu)^3\big) / \sigma^3$

The pair of match urns in which both are all red is left out, since who shoots is never decided there; its probability is below $10^{-15}$ for every matchup in the Formula column.

<!-- table 4.8 start -->
**Example parameter values**

| Parameter | Value |
| --- | --- |
| $M_s$ | 100 |
| $M_u$ | 20 |
| $x_H$ | 1 |
| $n$ | 100 |
| $M_t$ | 4 |
| $m_t$ | 1 |
| $K_s$ | 3 |
| $b$ | 2 |
| $K_a$ | 5 |
| $K_d$ | 1 |
| $X_o$ | 21 |
| $x_o$ | 1 |
| $X_b$ | 20 |
| $x_b$ | 8 |

**The nine matchups**

| Combined strength | Home team | Example $m_s$, home and away | Premier League matches | Summed points | Home minus away points |
| --- | --- | --- | --- | --- | --- |
| Low | Weaker | 10 and 16 | 142 | 37 to 95 | -62 to -11 |
| Low | Equal | 13 and 13 | 107 | 34 to 95 | -10 to 11 |
| Low | Stronger | 16 and 10 | 137 | 37 to 95 | 12 to 62 |
| Middle | Weaker | 14 and 20 | 114 | 96 to 115 | -75 to -11 |
| Middle | Equal | 17 and 17 | 164 | 96 to 115 | -10 to 11 |
| Middle | Stronger | 20 and 14 | 108 | 96 to 115 | 12 to 75 |
| High | Weaker | 18 and 24 | 136 | 116 to 159 | -65 to -11 |
| High | Equal | 21 and 21 | 99 | 117 to 180 | -10 to 11 |
| High | Stronger | 24 and 18 | 133 | 116 to 159 | 12 to 65 |

**Shots in a match, N**

| Combined strength | Home team | Statistic | Formula | Simulation | Premier League | Rough fit |
| --- | --- | --- | --- | --- | --- | --- |
| Low | Weaker | Mean | 25 | 24.94 | 26.07 | 26 |
| Low | Weaker | Variance | 18.75 | 18.69 | 31.05 | 19.24 |
| Low | Weaker | Skewness | 0.1155 | 0.1245 | 0.2873 | 0.1094 |
| Low | Equal | Mean | 25 | 25 | 26.16 | 26 |
| Low | Equal | Variance | 18.75 | 18.55 | 30.88 | 19.24 |
| Low | Equal | Skewness | 0.1155 | 0.1016 | 0.5598 | 0.1094 |
| Low | Stronger | Mean | 25 | 24.99 | 26.2 | 26 |
| Low | Stronger | Variance | 18.75 | 18.76 | 46.23 | 19.24 |
| Low | Stronger | Skewness | 0.1155 | 0.1089 | 0.8641 | 0.1094 |
| Middle | Weaker | Mean | 25 | 24.98 | 25.75 | 26 |
| Middle | Weaker | Variance | 18.75 | 18.87 | 29.63 | 19.24 |
| Middle | Weaker | Skewness | 0.1155 | 0.1044 | 0.05551 | 0.1094 |
| Middle | Equal | Mean | 25 | 24.94 | 25.19 | 26 |
| Middle | Equal | Variance | 18.75 | 18.64 | 32.12 | 19.24 |
| Middle | Equal | Skewness | 0.1155 | 0.1362 | -0.03313 | 0.1094 |
| Middle | Stronger | Mean | 25 | 25.01 | 26.55 | 26 |
| Middle | Stronger | Variance | 18.75 | 18.48 | 43.62 | 19.24 |
| Middle | Stronger | Skewness | 0.1155 | 0.1148 | 0.341 | 0.1094 |
| High | Weaker | Mean | 25 | 24.99 | 26.18 | 26 |
| High | Weaker | Variance | 18.75 | 18.68 | 33.64 | 19.24 |
| High | Weaker | Skewness | 0.1155 | 0.1326 | 0.6404 | 0.1094 |
| High | Equal | Mean | 25 | 24.99 | 26.54 | 26 |
| High | Equal | Variance | 18.75 | 18.6 | 37.32 | 19.24 |
| High | Equal | Skewness | 0.1155 | 0.118 | 0.4759 | 0.1094 |
| High | Stronger | Mean | 25 | 24.99 | 26.99 | 26 |
| High | Stronger | Variance | 18.75 | 18.78 | 38.41 | 19.24 |
| High | Stronger | Skewness | 0.1155 | 0.1143 | 0.2107 | 0.1094 |

**Home share of shots, S**

| Combined strength | Home team | Statistic | Formula | Simulation | Premier League | Rough fit |
| --- | --- | --- | --- | --- | --- | --- |
| Low | Weaker | Mean | 0.4726 | 0.472 | 0.4483 | 0.4745 |
| Low | Weaker | Variance | 0.05167 | 0.05175 | 0.02761 | 0.01958 |
| Low | Weaker | Skewness | 0.2378 | 0.2295 | 0.1205 | 0.04685 |
| Low | Equal | Mean | 0.5964 | 0.597 | 0.5324 | 0.5283 |
| Low | Equal | Variance | 0.05082 | 0.05089 | 0.01576 | 0.01928 |
| Low | Equal | Skewness | -0.1557 | -0.1522 | -0.5115 | -0.04652 |
| Low | Stronger | Mean | 0.7148 | 0.7153 | 0.6477 | 0.5811 |
| Low | Stronger | Variance | 0.042 | 0.04162 | 0.01704 | 0.01898 |
| Low | Stronger | Skewness | -0.5625 | -0.5679 | -0.5116 | -0.1405 |
| Middle | Weaker | Mean | 0.4694 | 0.471 | 0.4805 | 0.4806 |
| Middle | Weaker | Variance | 0.04777 | 0.04771 | 0.02722 | 0.01984 |
| Middle | Weaker | Skewness | 0.1695 | 0.1616 | -0.2636 | 0.02783 |
| Middle | Equal | Mean | 0.5773 | 0.5761 | 0.5527 | 0.5273 |
| Middle | Equal | Variance | 0.04726 | 0.04763 | 0.01778 | 0.01919 |
| Middle | Equal | Skewness | -0.1564 | -0.1566 | -0.09595 | -0.04478 |
| Middle | Stronger | Mean | 0.6813 | 0.6807 | 0.5976 | 0.5732 |
| Middle | Stronger | Variance | 0.04101 | 0.04076 | 0.02521 | 0.01934 |
| Middle | Stronger | Skewness | -0.4901 | -0.4817 | -0.2298 | -0.1195 |
| High | Weaker | Mean | 0.4676 | 0.4676 | 0.4429 | 0.4782 |
| High | Weaker | Variance | 0.04553 | 0.04563 | 0.0279 | 0.01936 |
| High | Weaker | Skewness | 0.1385 | 0.1419 | 0.3058 | 0.03936 |
| High | Equal | Mean | 0.5652 | 0.5654 | 0.5598 | 0.526 |
| High | Equal | Variance | 0.0452 | 0.04496 | 0.01542 | 0.01911 |
| High | Equal | Skewness | -0.1491 | -0.1484 | -0.006384 | -0.04274 |
| High | Stronger | Mean | 0.6598 | 0.6587 | 0.6689 | 0.5732 |
| High | Stronger | Variance | 0.0403 | 0.04068 | 0.01879 | 0.01889 |
| High | Stronger | Skewness | -0.442 | -0.4297 | -0.3087 | -0.1252 |

**xG of a home shot**

| Combined strength | Home team | Statistic | Formula | Simulation | Premier League | Rough fit |
| --- | --- | --- | --- | --- | --- | --- |
| Low | Weaker | Mean | 0.09922 | 0.09894 | 0.1119 | 0.1098 |
| Low | Weaker | Variance | 0.009587 | 0.009529 | 0.02494 | 0.02503 |
| Low | Weaker | Skewness | 2.101 | 2.109 | 2.396 | 2.562 |
| Low | Equal | Mean | 0.1132 | 0.1131 | 0.1278 | 0.1254 |
| Low | Equal | Variance | 0.01163 | 0.01161 | 0.02888 | 0.02788 |
| Low | Equal | Skewness | 1.768 | 1.769 | 2.145 | 2.345 |
| Low | Stronger | Mean | 0.1273 | 0.127 | 0.1333 | 0.1396 |
| Low | Stronger | Variance | 0.01354 | 0.01349 | 0.03211 | 0.03026 |
| Low | Stronger | Skewness | 1.504 | 1.509 | 2.209 | 2.178 |
| Middle | Weaker | Mean | 0.1169 | 0.1169 | 0.1191 | 0.1182 |
| Middle | Weaker | Variance | 0.01222 | 0.01222 | 0.02777 | 0.02716 |
| Middle | Weaker | Skewness | 1.681 | 1.681 | 2.425 | 2.416 |
| Middle | Equal | Mean | 0.1307 | 0.131 | 0.1215 | 0.13 |
| Middle | Equal | Variance | 0.01404 | 0.0141 | 0.02781 | 0.0291 |
| Middle | Equal | Skewness | 1.439 | 1.433 | 2.339 | 2.272 |
| Middle | Stronger | Mean | 0.1449 | 0.1448 | 0.1275 | 0.1452 |
| Middle | Stronger | Variance | 0.01575 | 0.01573 | 0.03038 | 0.03184 |
| Middle | Stronger | Skewness | 1.23 | 1.231 | 2.383 | 2.095 |
| High | Weaker | Mean | 0.133 | 0.1329 | 0.1197 | 0.1227 |
| High | Weaker | Variance | 0.01436 | 0.01434 | 0.02647 | 0.0284 |
| High | Weaker | Skewness | 1.4 | 1.403 | 2.356 | 2.342 |
| High | Equal | Mean | 0.1468 | 0.1466 | 0.1352 | 0.1375 |
| High | Equal | Variance | 0.01598 | 0.01596 | 0.03 | 0.03102 |
| High | Equal | Skewness | 1.204 | 1.208 | 2.076 | 2.166 |
| High | Stronger | Mean | 0.1611 | 0.1609 | 0.1317 | 0.1511 |
| High | Stronger | Variance | 0.01751 | 0.01751 | 0.02996 | 0.03326 |
| High | Stronger | Skewness | 1.028 | 1.031 | 2.256 | 2.023 |

**xG of an away shot**

| Combined strength | Home team | Statistic | Formula | Simulation | Premier League | Rough fit |
| --- | --- | --- | --- | --- | --- | --- |
| Low | Weaker | Mean | 0.1108 | 0.1108 | 0.1375 | 0.124 |
| Low | Weaker | Variance | 0.01141 | 0.01139 | 0.03262 | 0.02763 |
| Low | Weaker | Skewness | 1.823 | 1.824 | 2.129 | 2.364 |
| Low | Equal | Mean | 0.09759 | 0.09752 | 0.1213 | 0.1101 |
| Low | Equal | Variance | 0.009429 | 0.009407 | 0.02772 | 0.02522 |
| Low | Equal | Skewness | 2.153 | 2.157 | 2.364 | 2.552 |
| Low | Stronger | Mean | 0.08462 | 0.08438 | 0.1064 | 0.09534 |
| Low | Stronger | Variance | 0.007353 | 0.007307 | 0.02397 | 0.02241 |
| Low | Stronger | Skewness | 2.595 | 2.608 | 2.628 | 2.794 |
| Middle | Weaker | Mean | 0.1283 | 0.1283 | 0.1322 | 0.1295 |
| Middle | Weaker | Variance | 0.01384 | 0.01385 | 0.02868 | 0.0292 |
| Middle | Weaker | Skewness | 1.483 | 1.483 | 2.102 | 2.272 |
| Middle | Equal | Mean | 0.1147 | 0.1146 | 0.1224 | 0.1149 |
| Middle | Equal | Variance | 0.01203 | 0.01199 | 0.0297 | 0.02648 |
| Middle | Equal | Skewness | 1.729 | 1.736 | 2.404 | 2.466 |
| Middle | Stronger | Mean | 0.1015 | 0.1013 | 0.1077 | 0.1037 |
| Middle | Stronger | Variance | 0.01012 | 0.01007 | 0.02317 | 0.02457 |
| Middle | Stronger | Skewness | 2.028 | 2.035 | 2.76 | 2.623 |
| High | Weaker | Mean | 0.1446 | 0.1449 | 0.1326 | 0.1356 |
| High | Weaker | Variance | 0.01584 | 0.01589 | 0.03056 | 0.03068 |
| High | Weaker | Skewness | 1.238 | 1.234 | 2.284 | 2.187 |
| High | Equal | Mean | 0.1309 | 0.1312 | 0.1188 | 0.1224 |
| High | Equal | Variance | 0.0142 | 0.01427 | 0.02475 | 0.02845 |
| High | Equal | Skewness | 1.437 | 1.433 | 2.397 | 2.343 |
| High | Stronger | Mean | 0.1176 | 0.1178 | 0.1218 | 0.1084 |
| High | Stronger | Variance | 0.01248 | 0.0125 | 0.02763 | 0.02588 |
| High | Stronger | Skewness | 1.665 | 1.664 | 2.322 | 2.533 |

**Home goals**

| Combined strength | Home team | Statistic | Formula | Simulation | Premier League | Rough fit |
| --- | --- | --- | --- | --- | --- | --- |
| Low | Weaker | Mean | 1.172 | 1.154 | 1.028 | 1.354 |
| Low | Weaker | Variance | 1.728 | 1.682 | 0.8724 | 1.739 |
| Low | Weaker | Skewness | 1.408 | 1.413 | 0.5663 | 1.174 |
| Low | Equal | Mean | 1.687 | 1.677 | 1.579 | 1.722 |
| Low | Equal | Variance | 2.508 | 2.49 | 1.571 | 2.224 |
| Low | Equal | Skewness | 1.15 | 1.155 | 0.6315 | 1.04 |
| Low | Stronger | Mean | 2.274 | 2.254 | 2.051 | 2.109 |
| Low | Stronger | Variance | 3.32 | 3.257 | 1.26 | 2.757 |
| Low | Stronger | Skewness | 0.95 | 0.9319 | 0.2091 | 0.9455 |
| Middle | Weaker | Mean | 1.372 | 1.378 | 1.14 | 1.477 |
| Middle | Weaker | Variance | 2.095 | 2.1 | 1.191 | 1.924 |
| Middle | Weaker | Skewness | 1.338 | 1.313 | 0.6111 | 1.136 |
| Middle | Equal | Mean | 1.887 | 1.884 | 1.47 | 1.782 |
| Middle | Equal | Variance | 2.893 | 2.896 | 1.371 | 2.307 |
| Middle | Equal | Skewness | 1.114 | 1.116 | 0.6887 | 1.024 |
| Middle | Stronger | Mean | 2.469 | 2.464 | 1.991 | 2.164 |
| Middle | Stronger | Variance | 3.721 | 3.669 | 1.843 | 2.864 |
| Middle | Stronger | Skewness | 0.9331 | 0.9267 | 0.3944 | 0.9472 |
| High | Weaker | Mean | 1.555 | 1.55 | 1.118 | 1.525 |
| High | Weaker | Variance | 2.439 | 2.42 | 1.133 | 1.98 |
| High | Weaker | Skewness | 1.282 | 1.259 | 0.9349 | 1.117 |
| High | Equal | Mean | 2.074 | 2.083 | 2.02 | 1.88 |
| High | Equal | Variance | 3.256 | 3.272 | 2.101 | 2.446 |
| High | Equal | Skewness | 1.079 | 1.064 | 0.5819 | 1.002 |
| High | Stronger | Mean | 2.657 | 2.649 | 2.293 | 2.251 |
| High | Stronger | Variance | 4.097 | 4.062 | 1.861 | 2.954 |
| High | Stronger | Skewness | 0.9128 | 0.9227 | 0.4733 | 0.9165 |

**Away goals**

| Combined strength | Home team | Statistic | Formula | Simulation | Premier League | Rough fit |
| --- | --- | --- | --- | --- | --- | --- |
| Low | Weaker | Mean | 1.461 | 1.458 | 2.049 | 1.695 |
| Low | Weaker | Variance | 2.317 | 2.309 | 2.047 | 2.222 |
| Low | Weaker | Skewness | 1.298 | 1.314 | 0.9379 | 1.065 |
| Low | Equal | Mean | 0.9848 | 0.9888 | 1.29 | 1.351 |
| Low | Equal | Variance | 1.545 | 1.554 | 1.103 | 1.738 |
| Low | Equal | Skewness | 1.611 | 1.605 | 0.5633 | 1.178 |
| Low | Stronger | Mean | 0.6033 | 0.6025 | 0.854 | 1.038 |
| Low | Stronger | Variance | 0.9092 | 0.9101 | 0.7524 | 1.32 |
| Low | Stronger | Skewness | 2.032 | 2.026 | 0.7557 | 1.334 |
| Middle | Weaker | Mean | 1.701 | 1.699 | 1.86 | 1.749 |
| Middle | Weaker | Variance | 2.744 | 2.749 | 1.577 | 2.319 |
| Middle | Weaker | Skewness | 1.219 | 1.233 | 0.6911 | 1.063 |
| Middle | Equal | Mean | 1.213 | 1.217 | 1.189 | 1.412 |
| Middle | Equal | Variance | 1.944 | 1.958 | 1.08 | 1.822 |
| Middle | Equal | Skewness | 1.477 | 1.481 | 0.7574 | 1.154 |
| Middle | Stronger | Mean | 0.8091 | 0.8151 | 1.13 | 1.151 |
| Middle | Stronger | Variance | 1.259 | 1.27 | 1.002 | 1.487 |
| Middle | Stronger | Skewness | 1.805 | 1.787 | 0.8468 | 1.284 |
| High | Weaker | Mean | 1.925 | 1.927 | 1.824 | 1.84 |
| High | Weaker | Variance | 3.145 | 3.185 | 1.763 | 2.42 |
| High | Weaker | Skewness | 1.155 | 1.169 | 0.8722 | 1.024 |
| High | Equal | Mean | 1.423 | 1.431 | 1.222 | 1.509 |
| High | Equal | Variance | 2.321 | 2.327 | 0.9809 | 1.959 |
| High | Equal | Skewness | 1.381 | 1.357 | 0.6672 | 1.124 |
| High | Stronger | Mean | 1 | 1 | 0.9248 | 1.203 |
| High | Stronger | Variance | 1.595 | 1.589 | 0.7763 | 1.551 |
| High | Stronger | Skewness | 1.656 | 1.61 | 0.8722 | 1.255 |

Of the 162 simulated values, 154 are within 2 standard errors of the formula, and the largest gap is 2.8 standard errors.
<!-- table 4.8 end -->
