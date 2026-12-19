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

The tables give the mean, variance and skewness of the shots, the home share of shots, the xG of a shot and the goals for nine kinds of matchup. The result (section 4.7) is left out. The parameters have the example values in the first table, chosen by hand before any fit. Each of the other tables has one row for each matchup and statistic. A matchup is given only by the red balls in the two skill pools: three totals of red balls (26, 34 and 42), each with the home team 6 red balls weaker than the away team, as strong, and 6 stronger.

The shot count does not depend on the teams (section 4.3), so its values are the same for every matchup. The rows are kept so that every table has the same form, and because the values in real matches can differ between matchups.

The other values are found in two steps: first the moments given the two match urns, then an average over the match urns that the skill pools can give.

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

The pair of match urns in which both are all red is left out, since who shoots is never decided there; its probability is below $10^{-15}$ for every matchup.

<!-- table 4.8 start -->
**Example parameter values**

| Parameter | Value |
| --- | ---: |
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

**Shots in a match, N**

| Home red | Away red | Statistic | Formula |
| ---: | ---: | --- | ---: |
| 10 | 16 | Mean | 25 |
| 10 | 16 | Variance | 18.75 |
| 10 | 16 | Skewness | 0.1155 |
| 13 | 13 | Mean | 25 |
| 13 | 13 | Variance | 18.75 |
| 13 | 13 | Skewness | 0.1155 |
| 16 | 10 | Mean | 25 |
| 16 | 10 | Variance | 18.75 |
| 16 | 10 | Skewness | 0.1155 |
| 14 | 20 | Mean | 25 |
| 14 | 20 | Variance | 18.75 |
| 14 | 20 | Skewness | 0.1155 |
| 17 | 17 | Mean | 25 |
| 17 | 17 | Variance | 18.75 |
| 17 | 17 | Skewness | 0.1155 |
| 20 | 14 | Mean | 25 |
| 20 | 14 | Variance | 18.75 |
| 20 | 14 | Skewness | 0.1155 |
| 18 | 24 | Mean | 25 |
| 18 | 24 | Variance | 18.75 |
| 18 | 24 | Skewness | 0.1155 |
| 21 | 21 | Mean | 25 |
| 21 | 21 | Variance | 18.75 |
| 21 | 21 | Skewness | 0.1155 |
| 24 | 18 | Mean | 25 |
| 24 | 18 | Variance | 18.75 |
| 24 | 18 | Skewness | 0.1155 |

**Home share of shots, S**

| Home red | Away red | Statistic | Formula |
| ---: | ---: | --- | ---: |
| 10 | 16 | Mean | 0.4726 |
| 10 | 16 | Variance | 0.05167 |
| 10 | 16 | Skewness | 0.2378 |
| 13 | 13 | Mean | 0.5964 |
| 13 | 13 | Variance | 0.05082 |
| 13 | 13 | Skewness | -0.1557 |
| 16 | 10 | Mean | 0.7148 |
| 16 | 10 | Variance | 0.042 |
| 16 | 10 | Skewness | -0.5625 |
| 14 | 20 | Mean | 0.4694 |
| 14 | 20 | Variance | 0.04777 |
| 14 | 20 | Skewness | 0.1695 |
| 17 | 17 | Mean | 0.5773 |
| 17 | 17 | Variance | 0.04726 |
| 17 | 17 | Skewness | -0.1564 |
| 20 | 14 | Mean | 0.6813 |
| 20 | 14 | Variance | 0.04101 |
| 20 | 14 | Skewness | -0.4901 |
| 18 | 24 | Mean | 0.4676 |
| 18 | 24 | Variance | 0.04553 |
| 18 | 24 | Skewness | 0.1385 |
| 21 | 21 | Mean | 0.5652 |
| 21 | 21 | Variance | 0.0452 |
| 21 | 21 | Skewness | -0.1491 |
| 24 | 18 | Mean | 0.6598 |
| 24 | 18 | Variance | 0.0403 |
| 24 | 18 | Skewness | -0.442 |

**xG of a home shot**

| Home red | Away red | Statistic | Formula |
| ---: | ---: | --- | ---: |
| 10 | 16 | Mean | 0.09922 |
| 10 | 16 | Variance | 0.009587 |
| 10 | 16 | Skewness | 2.101 |
| 13 | 13 | Mean | 0.1132 |
| 13 | 13 | Variance | 0.01163 |
| 13 | 13 | Skewness | 1.768 |
| 16 | 10 | Mean | 0.1273 |
| 16 | 10 | Variance | 0.01354 |
| 16 | 10 | Skewness | 1.504 |
| 14 | 20 | Mean | 0.1169 |
| 14 | 20 | Variance | 0.01222 |
| 14 | 20 | Skewness | 1.681 |
| 17 | 17 | Mean | 0.1307 |
| 17 | 17 | Variance | 0.01404 |
| 17 | 17 | Skewness | 1.439 |
| 20 | 14 | Mean | 0.1449 |
| 20 | 14 | Variance | 0.01575 |
| 20 | 14 | Skewness | 1.23 |
| 18 | 24 | Mean | 0.133 |
| 18 | 24 | Variance | 0.01436 |
| 18 | 24 | Skewness | 1.4 |
| 21 | 21 | Mean | 0.1468 |
| 21 | 21 | Variance | 0.01598 |
| 21 | 21 | Skewness | 1.204 |
| 24 | 18 | Mean | 0.1611 |
| 24 | 18 | Variance | 0.01751 |
| 24 | 18 | Skewness | 1.028 |

**xG of an away shot**

| Home red | Away red | Statistic | Formula |
| ---: | ---: | --- | ---: |
| 10 | 16 | Mean | 0.1108 |
| 10 | 16 | Variance | 0.01141 |
| 10 | 16 | Skewness | 1.823 |
| 13 | 13 | Mean | 0.09759 |
| 13 | 13 | Variance | 0.009429 |
| 13 | 13 | Skewness | 2.153 |
| 16 | 10 | Mean | 0.08462 |
| 16 | 10 | Variance | 0.007353 |
| 16 | 10 | Skewness | 2.595 |
| 14 | 20 | Mean | 0.1283 |
| 14 | 20 | Variance | 0.01384 |
| 14 | 20 | Skewness | 1.483 |
| 17 | 17 | Mean | 0.1147 |
| 17 | 17 | Variance | 0.01203 |
| 17 | 17 | Skewness | 1.729 |
| 20 | 14 | Mean | 0.1015 |
| 20 | 14 | Variance | 0.01012 |
| 20 | 14 | Skewness | 2.028 |
| 18 | 24 | Mean | 0.1446 |
| 18 | 24 | Variance | 0.01584 |
| 18 | 24 | Skewness | 1.238 |
| 21 | 21 | Mean | 0.1309 |
| 21 | 21 | Variance | 0.0142 |
| 21 | 21 | Skewness | 1.437 |
| 24 | 18 | Mean | 0.1176 |
| 24 | 18 | Variance | 0.01248 |
| 24 | 18 | Skewness | 1.665 |

**Home goals**

| Home red | Away red | Statistic | Formula |
| ---: | ---: | --- | ---: |
| 10 | 16 | Mean | 1.172 |
| 10 | 16 | Variance | 1.728 |
| 10 | 16 | Skewness | 1.408 |
| 13 | 13 | Mean | 1.687 |
| 13 | 13 | Variance | 2.508 |
| 13 | 13 | Skewness | 1.15 |
| 16 | 10 | Mean | 2.274 |
| 16 | 10 | Variance | 3.32 |
| 16 | 10 | Skewness | 0.95 |
| 14 | 20 | Mean | 1.372 |
| 14 | 20 | Variance | 2.095 |
| 14 | 20 | Skewness | 1.338 |
| 17 | 17 | Mean | 1.887 |
| 17 | 17 | Variance | 2.893 |
| 17 | 17 | Skewness | 1.114 |
| 20 | 14 | Mean | 2.469 |
| 20 | 14 | Variance | 3.721 |
| 20 | 14 | Skewness | 0.9331 |
| 18 | 24 | Mean | 1.555 |
| 18 | 24 | Variance | 2.439 |
| 18 | 24 | Skewness | 1.282 |
| 21 | 21 | Mean | 2.074 |
| 21 | 21 | Variance | 3.256 |
| 21 | 21 | Skewness | 1.079 |
| 24 | 18 | Mean | 2.657 |
| 24 | 18 | Variance | 4.097 |
| 24 | 18 | Skewness | 0.9128 |

**Away goals**

| Home red | Away red | Statistic | Formula |
| ---: | ---: | --- | ---: |
| 10 | 16 | Mean | 1.461 |
| 10 | 16 | Variance | 2.317 |
| 10 | 16 | Skewness | 1.298 |
| 13 | 13 | Mean | 0.9848 |
| 13 | 13 | Variance | 1.545 |
| 13 | 13 | Skewness | 1.611 |
| 16 | 10 | Mean | 0.6033 |
| 16 | 10 | Variance | 0.9092 |
| 16 | 10 | Skewness | 2.032 |
| 14 | 20 | Mean | 1.701 |
| 14 | 20 | Variance | 2.744 |
| 14 | 20 | Skewness | 1.219 |
| 17 | 17 | Mean | 1.213 |
| 17 | 17 | Variance | 1.944 |
| 17 | 17 | Skewness | 1.477 |
| 20 | 14 | Mean | 0.8091 |
| 20 | 14 | Variance | 1.259 |
| 20 | 14 | Skewness | 1.805 |
| 18 | 24 | Mean | 1.925 |
| 18 | 24 | Variance | 3.145 |
| 18 | 24 | Skewness | 1.155 |
| 21 | 21 | Mean | 1.423 |
| 21 | 21 | Variance | 2.321 |
| 21 | 21 | Skewness | 1.381 |
| 24 | 18 | Mean | 1 |
| 24 | 18 | Variance | 1.595 |
| 24 | 18 | Skewness | 1.656 |
<!-- table 4.8 end -->
