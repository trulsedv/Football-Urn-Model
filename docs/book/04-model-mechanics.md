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

The model takes the redraw to end. A tie repeats for ever only if both match urns hold balls of a single colour, the
same in both. Only white cannot happen, because the home team's h-marked balls are red. Only red needs each team to
draw only red balls from its skill pool; for any skill pool with far fewer red balls than the match urn holds, this
is so unlikely that the model ignores it.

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

Given the $N$ shots of section 4.3, the home team's shots $N_H$ are binomial, and the home share of shots is
$S = N_H / N$:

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

## 4.8 The formulas for one example

The table gives the values of this chapter's formulas for one example match, with the parameters of appendix B.1.
The home team has 20 red balls in its skill pool and the away team 15. For sections 4.4 and 4.5 the match urns hold
the mean number of red balls drawn from those skill pools, 4 for the home team before its h-marked balls and 3 for
the away team. The home share of shots is given for 25 shots, the mean shot count. The goals and the result are given
for home shots with xG 0.1, 0.1, 0.2 and 0.4, and away shots with xG 0.1 and 0.3.

<!-- table 4.8 start -->
| Section | Quantity | Statistic | Formula |
| --- | --- | --- | ---: |
| 4.2 | Red balls in the home match urn, h-marked included, skill pool with 20 red | Mean | 5 |
| 4.2 | Red balls in the home match urn, h-marked included, skill pool with 20 red | Variance | 2.586 |
| 4.2 | Red balls in the home match urn, h-marked included, skill pool with 20 red | Skewness | 0.2284 |
| 4.2 | Red balls in the away match urn, skill pool with 15 red | Mean | 3 |
| 4.2 | Red balls in the away match urn, skill pool with 15 red | Variance | 2.061 |
| 4.2 | Red balls in the away match urn, skill pool with 15 red | Skewness | 0.2986 |
| 4.3 | Shots in a match, N | Mean | 25 |
| 4.3 | Shots in a match, N | Variance | 18.75 |
| 4.3 | Shots in a match, N | Skewness | 0.1155 |
| 4.4 | A tie in the draw for who shoots, P_tie | Probability | 0.418 |
| 4.4 | The home team attacks, q | Probability | 0.6725 |
| 4.4 | A home big chance, beta_H | Probability | 0.1356 |
| 4.4 | An away big chance, beta_A | Probability | 0.03368 |
| 4.4 | Home share of shots, S, given 25 shots | Mean | 0.6725 |
| 4.4 | Home share of shots, S, given 25 shots | Variance | 0.008809 |
| 4.4 | Home share of shots, S, given 25 shots | Skewness | -0.1471 |
| 4.5 | xG of an ordinary chance for the home team | Mean | 0.07999 |
| 4.5 | xG of an ordinary chance for the home team | Variance | 0.001109 |
| 4.5 | xG of an ordinary chance for the home team | Skewness | 0.4508 |
| 4.5 | xG of a big chance for the home team | Mean | 0.3646 |
| 4.5 | xG of a big chance for the home team | Variance | 0.001158 |
| 4.5 | xG of a big chance for the home team | Skewness | 0.4542 |
| 4.5 | xG of an ordinary chance for the away team | Mean | 0.06208 |
| 4.5 | xG of an ordinary chance for the away team | Variance | 0.0007116 |
| 4.5 | xG of an ordinary chance for the away team | Skewness | 0.8241 |
| 4.5 | xG of a big chance for the away team | Mean | 0.3462 |
| 4.5 | xG of a big chance for the away team | Variance | 0.0007443 |
| 4.5 | xG of a big chance for the away team | Skewness | 0.7889 |
| 4.6 | Home goals, given shots with xG 0.1, 0.1, 0.2, 0.4 | Mean | 0.8 |
| 4.6 | Home goals, given shots with xG 0.1, 0.1, 0.2, 0.4 | Variance | 0.58 |
| 4.6 | Home goals, given shots with xG 0.1, 0.1, 0.2, 0.4 | Skewness | 0.652 |
| 4.6 | Away goals, given shots with xG 0.1, 0.3 | Mean | 0.4 |
| 4.6 | Away goals, given shots with xG 0.1, 0.3 | Variance | 0.3 |
| 4.6 | Away goals, given shots with xG 0.1, 0.3 | Skewness | 0.9494 |
| 4.7 | Home win | Probability | 0.4429 |
| 4.7 | Draw | Probability | 0.4 |
| 4.7 | Away win | Probability | 0.1571 |
<!-- table 4.8 end -->
