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

The tables check the formulas against simulated matches. They give the mean, variance and skewness of the shots, the home share of shots, the xG of a shot and the goals; the result (section 4.7) is left out. The parameters have the example values in the first table, chosen by hand before any fit.

There are nine matchups: three levels of the two teams' combined strength, each with the home team weaker, as strong, and stronger. A matchup is given only by the red balls in the two skill pools. Together the teams have 26, 34 or 42 red balls, and the home team has 6 fewer than the away team, as many, or 6 more.

- **Formula:** this chapter's formulas.
- **Simulation:** the same matchups, played 40,000 times each by the rules of sections 4.2 to 4.6.

Appendix B.1 compares the model with the Premier League in the same way, with parameters chosen to match it.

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

| Combined strength | Home team | Mean, formula | Mean, simulation | Variance, formula | Variance, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 25.0 | 24.9 | 18.8 | 18.7 | 0.12 | 0.12 |
| Low | Equal | 25.0 | 25.0 | 18.8 | 18.5 | 0.12 | 0.10 |
| Low | Stronger | 25.0 | 25.0 | 18.8 | 18.8 | 0.12 | 0.11 |
| Middle | Weaker | 25.0 | 25.0 | 18.8 | 18.9 | 0.12 | 0.10 |
| Middle | Equal | 25.0 | 24.9 | 18.8 | 18.6 | 0.12 | 0.14 |
| Middle | Stronger | 25.0 | 25.0 | 18.8 | 18.5 | 0.12 | 0.11 |
| High | Weaker | 25.0 | 25.0 | 18.8 | 18.7 | 0.12 | 0.13 |
| High | Equal | 25.0 | 25.0 | 18.8 | 18.6 | 0.12 | 0.12 |
| High | Stronger | 25.0 | 25.0 | 18.8 | 18.8 | 0.12 | 0.11 |

**Home share of shots, S**

| Combined strength | Home team | Mean, formula | Mean, simulation | Variance, formula | Variance, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.473 | 0.472 | 0.052 | 0.052 | 0.24 | 0.23 |
| Low | Equal | 0.596 | 0.597 | 0.051 | 0.051 | -0.16 | -0.15 |
| Low | Stronger | 0.715 | 0.715 | 0.042 | 0.042 | -0.56 | -0.57 |
| Middle | Weaker | 0.469 | 0.471 | 0.048 | 0.048 | 0.17 | 0.16 |
| Middle | Equal | 0.577 | 0.576 | 0.047 | 0.048 | -0.16 | -0.16 |
| Middle | Stronger | 0.681 | 0.681 | 0.041 | 0.041 | -0.49 | -0.48 |
| High | Weaker | 0.468 | 0.468 | 0.046 | 0.046 | 0.14 | 0.14 |
| High | Equal | 0.565 | 0.565 | 0.045 | 0.045 | -0.15 | -0.15 |
| High | Stronger | 0.660 | 0.659 | 0.040 | 0.041 | -0.44 | -0.43 |

**xG of a home shot**

| Combined strength | Home team | Mean, formula | Mean, simulation | Variance, formula | Variance, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.099 | 0.099 | 0.0096 | 0.0095 | 2.10 | 2.11 |
| Low | Equal | 0.113 | 0.113 | 0.0116 | 0.0116 | 1.77 | 1.77 |
| Low | Stronger | 0.127 | 0.127 | 0.0135 | 0.0135 | 1.50 | 1.51 |
| Middle | Weaker | 0.117 | 0.117 | 0.0122 | 0.0122 | 1.68 | 1.68 |
| Middle | Equal | 0.131 | 0.131 | 0.0140 | 0.0141 | 1.44 | 1.43 |
| Middle | Stronger | 0.145 | 0.145 | 0.0158 | 0.0157 | 1.23 | 1.23 |
| High | Weaker | 0.133 | 0.133 | 0.0144 | 0.0143 | 1.40 | 1.40 |
| High | Equal | 0.147 | 0.147 | 0.0160 | 0.0160 | 1.20 | 1.21 |
| High | Stronger | 0.161 | 0.161 | 0.0175 | 0.0175 | 1.03 | 1.03 |

**xG of an away shot**

| Combined strength | Home team | Mean, formula | Mean, simulation | Variance, formula | Variance, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.111 | 0.111 | 0.0114 | 0.0114 | 1.82 | 1.82 |
| Low | Equal | 0.098 | 0.098 | 0.0094 | 0.0094 | 2.15 | 2.16 |
| Low | Stronger | 0.085 | 0.084 | 0.0074 | 0.0073 | 2.59 | 2.61 |
| Middle | Weaker | 0.128 | 0.128 | 0.0138 | 0.0139 | 1.48 | 1.48 |
| Middle | Equal | 0.115 | 0.115 | 0.0120 | 0.0120 | 1.73 | 1.74 |
| Middle | Stronger | 0.102 | 0.101 | 0.0101 | 0.0101 | 2.03 | 2.04 |
| High | Weaker | 0.145 | 0.145 | 0.0158 | 0.0159 | 1.24 | 1.23 |
| High | Equal | 0.131 | 0.131 | 0.0142 | 0.0143 | 1.44 | 1.43 |
| High | Stronger | 0.118 | 0.118 | 0.0125 | 0.0125 | 1.66 | 1.66 |

**Home goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | Variance, formula | Variance, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.17 | 1.15 | 1.73 | 1.68 | 1.41 | 1.41 |
| Low | Equal | 1.69 | 1.68 | 2.51 | 2.49 | 1.15 | 1.15 |
| Low | Stronger | 2.27 | 2.25 | 3.32 | 3.26 | 0.95 | 0.93 |
| Middle | Weaker | 1.37 | 1.38 | 2.09 | 2.10 | 1.34 | 1.31 |
| Middle | Equal | 1.89 | 1.88 | 2.89 | 2.90 | 1.11 | 1.12 |
| Middle | Stronger | 2.47 | 2.46 | 3.72 | 3.67 | 0.93 | 0.93 |
| High | Weaker | 1.55 | 1.55 | 2.44 | 2.42 | 1.28 | 1.26 |
| High | Equal | 2.07 | 2.08 | 3.26 | 3.27 | 1.08 | 1.06 |
| High | Stronger | 2.66 | 2.65 | 4.10 | 4.06 | 0.91 | 0.92 |

**Away goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | Variance, formula | Variance, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.46 | 1.46 | 2.32 | 2.31 | 1.30 | 1.31 |
| Low | Equal | 0.98 | 0.99 | 1.54 | 1.55 | 1.61 | 1.60 |
| Low | Stronger | 0.60 | 0.60 | 0.91 | 0.91 | 2.03 | 2.03 |
| Middle | Weaker | 1.70 | 1.70 | 2.74 | 2.75 | 1.22 | 1.23 |
| Middle | Equal | 1.21 | 1.22 | 1.94 | 1.96 | 1.48 | 1.48 |
| Middle | Stronger | 0.81 | 0.82 | 1.26 | 1.27 | 1.80 | 1.79 |
| High | Weaker | 1.93 | 1.93 | 3.15 | 3.18 | 1.16 | 1.17 |
| High | Equal | 1.42 | 1.43 | 2.32 | 2.33 | 1.38 | 1.36 |
| High | Stronger | 1.00 | 1.00 | 1.60 | 1.59 | 1.66 | 1.61 |

Of the 162 simulated values, 154 are within 2 standard errors of the formula, and the largest gap is 2.8 standard errors.
<!-- table 4.8 end -->
