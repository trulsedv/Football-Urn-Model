# Appendix B. Starting point and checks on simulated data

> **Not verified.** B.1 and B.4 are reopened with chapter 4, to include the score. B.2 and B.3 are plans. B.6 is written, but not verified. See the status table in [README.md](README.md).

This appendix holds the work that supports the fit without being part of it: the rough fit that gives the starting
point, two checks on simulated data, the averages that the comparisons in this book are built on, and how the shots in
the Premier League change with the score. Simulated matches come from the model itself, so they cannot fit it to real
football. They can show what the method recovers when the model is right by construction.

Sections B.1, B.4 and B.6 are written. For B.2 and B.3 only the plan is given, and the to-dos are in `docs/book/README.md`.

## B.1 The rough fit

The rough fit is the starting point of the search of section 7.8, and its values generate the simulated data of B.2. It chooses the parameters so that the formulas of B.4 come close to the mean, standard deviation and skewness of three Premier League seasons. Each team's final points stand in for its skill: the lowest and the highest team of a season get a fixed number of red balls, and the others are placed between them in proportion to their points.

Some parameters are fixed by design. The number of rounds is $n = 100$, and the tempo urn holds $M_t = 100$ balls. Each team draws $K_s = 6$ balls to decide who shoots, which in trials gave a good fit while keeping many skill levels.

The skill pool has $M_s = 1500$ balls. Its size decides how finely skill can be measured, since a team can only get better or worse by whole balls. Elo ratings show how fine that has to be. Rated from the results of the three seasons, the lowest and the highest team are about 400 Elo points apart, and the results are predicted best if a team's strength changes by about 7 points from one match to the next. One red ball should not be worth more than such a change, which takes at least 400 / 7, or about 60, skill levels between the lowest and the highest team. This is a rough minimum, since the results fit almost as well with any change from 0 to 12 points. The fitted teams cover about 6% of the skill pool whatever its size, so 500 balls would give about 30 levels, 1000 about 60 and 1500 about 90. The size of the pool hardly affects how well the model fits.

The rest are fitted. The tempo urn's red balls are set directly from the mean number of shots. The other parameters are changed a few balls at a time, for as long as the error falls. The error adds up the squared gaps between the model and the Premier League in three things: the home share of shots, the xG of a shot, and the share of the shots in each of ten ranges of xG. Each gap is measured in the real value's standard errors. The standard errors show how much the real values would vary with another set of matches, so uncertain values count less.

Goals are not part of the error. Understat's xG adds up to more than the goals scored in all three seasons, so the model cannot match both. The fit follows the xG, since the inference of chapter 5 reads Understat's xG. Whether that xG needs a correction first is left open.

The fit is compared with all 1,140 Premier League matches of 2023/24, 2024/25 and 2025/26, with xG from Understat. The matches are split in three by the two teams' summed final points, and in three by the home team's final points minus the away team's. Own goals count as goals, but not as shots. The rough-fit values come from the formulas of B.4, averaged over the skill pools of each group's matches. In the tables, "real" is the Premier League and "fit" the rough fit.

The figure shows the same values as the tables below it. The bars are two standard errors of the real value to each side: where the fitted value lies outside them, the gap is more than chance would usually give.

![The rough fit against the Premier League for nine groups of matches](figures/B1-rough-fit.png)

<!-- table B.1 start -->
**Rough-fit parameter values**

| Parameter | Value |
| --- | ---: |
| $M_s$ | 1500 |
| $M_u$ | 113 |
| $x_H$ | 3 |
| $n$ | 100 |
| $M_t$ | 100 |
| $m_t$ | 26 |
| $K_s$ | 6 |
| $b$ | 3 |
| $K_a$ | 30 |
| $K_d$ | 26 |
| $X_o$ | 94 |
| $x_o$ | 2 |
| $X_b$ | 21 |
| $x_b$ | 6 |
| $m_s$ of each season's lowest and highest team | 939 and 1032 |

**The nine groups of Premier League matches**

| Combined strength | Home team | Matches | Summed points | Home minus away points |
| --- | --- | ---: | --- | --- |
| Low | Weaker | 142 | 37 to 95 | -62 to -11 |
| Low | Equal | 107 | 34 to 95 | -10 to 11 |
| Low | Stronger | 137 | 37 to 95 | 12 to 62 |
| Middle | Weaker | 114 | 96 to 115 | -75 to -11 |
| Middle | Equal | 164 | 96 to 115 | -10 to 11 |
| Middle | Stronger | 108 | 96 to 115 | 12 to 75 |
| High | Weaker | 136 | 116 to 159 | -65 to -11 |
| High | Equal | 99 | 117 to 180 | -10 to 11 |
| High | Stronger | 133 | 116 to 159 | 12 to 65 |

**Shots in a match, N**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 26.1 | 26.0 | 5.6 | 4.4 | 0.29 | 0.11 |
| Low | Equal | 26.2 | 26.0 | 5.6 | 4.4 | 0.56 | 0.11 |
| Low | Stronger | 26.2 | 26.0 | 6.8 | 4.4 | 0.86 | 0.11 |
| Middle | Weaker | 25.7 | 26.0 | 5.4 | 4.4 | 0.06 | 0.11 |
| Middle | Equal | 25.2 | 26.0 | 5.7 | 4.4 | -0.03 | 0.11 |
| Middle | Stronger | 26.5 | 26.0 | 6.6 | 4.4 | 0.34 | 0.11 |
| High | Weaker | 26.2 | 26.0 | 5.8 | 4.4 | 0.64 | 0.11 |
| High | Equal | 26.5 | 26.0 | 6.1 | 4.4 | 0.48 | 0.11 |
| High | Stronger | 27.0 | 26.0 | 6.2 | 4.4 | 0.21 | 0.11 |

**Home share of shots, S**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.448 | 0.470 | 0.166 | 0.148 | 0.12 | 0.06 |
| Low | Equal | 0.532 | 0.517 | 0.126 | 0.147 | -0.51 | -0.03 |
| Low | Stronger | 0.648 | 0.564 | 0.131 | 0.147 | -0.51 | -0.12 |
| Middle | Weaker | 0.480 | 0.475 | 0.165 | 0.149 | -0.26 | 0.04 |
| Middle | Equal | 0.553 | 0.517 | 0.133 | 0.148 | -0.10 | -0.03 |
| Middle | Stronger | 0.598 | 0.559 | 0.159 | 0.148 | -0.23 | -0.11 |
| High | Weaker | 0.443 | 0.472 | 0.167 | 0.148 | 0.31 | 0.05 |
| High | Equal | 0.560 | 0.516 | 0.124 | 0.148 | -0.01 | -0.03 |
| High | Stronger | 0.669 | 0.561 | 0.137 | 0.147 | -0.31 | -0.12 |

**xG of a home shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.112 | 0.114 | 0.158 | 0.154 | 2.40 | 2.33 |
| Low | Equal | 0.128 | 0.128 | 0.170 | 0.168 | 2.14 | 2.17 |
| Low | Stronger | 0.133 | 0.145 | 0.179 | 0.183 | 2.21 | 2.00 |
| Middle | Weaker | 0.119 | 0.114 | 0.167 | 0.155 | 2.42 | 2.35 |
| Middle | Equal | 0.121 | 0.127 | 0.167 | 0.167 | 2.34 | 2.20 |
| Middle | Stronger | 0.128 | 0.142 | 0.174 | 0.180 | 2.38 | 2.05 |
| High | Weaker | 0.120 | 0.112 | 0.163 | 0.152 | 2.36 | 2.39 |
| High | Equal | 0.135 | 0.125 | 0.173 | 0.165 | 2.08 | 2.24 |
| High | Stronger | 0.132 | 0.141 | 0.173 | 0.179 | 2.26 | 2.08 |

**xG of an away shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.138 | 0.133 | 0.181 | 0.172 | 2.13 | 2.12 |
| Low | Equal | 0.121 | 0.117 | 0.166 | 0.157 | 2.36 | 2.29 |
| Low | Stronger | 0.106 | 0.104 | 0.155 | 0.144 | 2.63 | 2.45 |
| Middle | Weaker | 0.132 | 0.130 | 0.169 | 0.170 | 2.10 | 2.17 |
| Middle | Equal | 0.122 | 0.116 | 0.172 | 0.156 | 2.40 | 2.32 |
| Middle | Stronger | 0.108 | 0.105 | 0.152 | 0.145 | 2.76 | 2.46 |
| High | Weaker | 0.133 | 0.130 | 0.175 | 0.169 | 2.28 | 2.19 |
| High | Equal | 0.119 | 0.115 | 0.157 | 0.155 | 2.40 | 2.36 |
| High | Stronger | 0.122 | 0.103 | 0.166 | 0.143 | 2.32 | 2.51 |

**Home goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.03 | 1.39 | 0.93 | 1.40 | 0.57 | 1.32 |
| Low | Equal | 1.58 | 1.72 | 1.25 | 1.58 | 0.63 | 1.21 |
| Low | Stronger | 2.05 | 2.13 | 1.12 | 1.78 | 0.21 | 1.11 |
| Middle | Weaker | 1.14 | 1.41 | 1.09 | 1.42 | 0.61 | 1.32 |
| Middle | Equal | 1.47 | 1.71 | 1.17 | 1.57 | 0.69 | 1.21 |
| Middle | Stronger | 1.99 | 2.06 | 1.36 | 1.76 | 0.39 | 1.14 |
| High | Weaker | 1.12 | 1.37 | 1.06 | 1.39 | 0.93 | 1.32 |
| High | Equal | 2.02 | 1.68 | 1.45 | 1.56 | 0.58 | 1.21 |
| High | Stronger | 2.29 | 2.05 | 1.36 | 1.74 | 0.47 | 1.12 |

**Away goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 2.05 | 1.83 | 1.43 | 1.64 | 0.94 | 1.19 |
| Low | Equal | 1.29 | 1.47 | 1.05 | 1.44 | 0.56 | 1.28 |
| Low | Stronger | 0.85 | 1.18 | 0.87 | 1.27 | 0.76 | 1.40 |
| Middle | Weaker | 1.86 | 1.78 | 1.26 | 1.62 | 0.69 | 1.21 |
| Middle | Equal | 1.19 | 1.46 | 1.04 | 1.44 | 0.76 | 1.28 |
| Middle | Stronger | 1.13 | 1.20 | 1.00 | 1.29 | 0.85 | 1.40 |
| High | Weaker | 1.82 | 1.78 | 1.33 | 1.61 | 0.87 | 1.19 |
| High | Equal | 1.22 | 1.45 | 0.99 | 1.43 | 0.67 | 1.28 |
| High | Stronger | 0.92 | 1.17 | 0.88 | 1.27 | 0.87 | 1.40 |

**Typical gap between the rough fit and the Premier League, in standard errors**

| Quantity | Mean | SD | Skewness |
| --- | ---: | ---: | ---: |
| Shots in a match, N | 1.0 | 4.2 | 1.7 |
| Home share of shots, S | 4.5 | 2.0 | 1.4 |
| xG of a home shot | 1.9 | 1.2 | 1.7 |
| xG of an away shot | 1.3 | 1.7 | 1.1 |
| Home goals | 2.4 | 6.5 | 4.1 |
| Away goals | 2.4 | 5.3 | 2.9 |

**Share of shots by xG**

| xG | Premier League | Rough fit |
| --- | --- | --- |
| 0.00 to 0.04 | 37.4% | 37.1% |
| 0.05 to 0.09 | 32.8% | 33.2% |
| 0.10 to 0.14 | 11.5% | 12.9% |
| 0.15 to 0.19 | 1.3% | 0.6% |
| 0.20 to 0.29 | 2.3% | 3.2% |
| 0.30 to 0.39 | 4.9% | 3.1% |
| 0.40 to 0.49 | 3.8% | 3.6% |
| 0.50 to 0.59 | 2.6% | 3.1% |
| 0.60 to 0.69 | 1.4% | 1.9% |
| 0.70 to 1.00 | 1.9% | 1.2% |

In the rough fit, the xG of an ordinary chance moves in steps of 1/94, or 0.011, and that of a big chance in steps of 1/21, or 0.048.
<!-- table B.1 end -->

The model spreads the shots over the xG values much like the Premier League does. The main gaps are among the big chances: the model gives too few shots between 0.3 and 0.4 and above 0.7, where penalties are, and too many between 0.2 and 0.3. The mean, standard deviation and skewness of the xG of a shot all fit fairly well.

The big chances make this spread possible. Their shot urn holds only 21 balls, so each red ball in the shooting team's surplus raises the xG by almost 0.05, and the xG varies a lot from one big chance to the next.

The home share of shots fits less well. It moves less with the teams' strength in the model than in the Premier League, because the same red balls also decide the xG, which moves less with strength.

The number of shots varies more in the Premier League than in the model, where every match uses the same tempo urn. Goals vary less in the Premier League than in the model.

## B.2 Which parameters the fit can recover

A test of how much the data can tell about each parameter. Matches are simulated with the values of B.1 as the true
parameters, as many matches as the real data has, with each team's skill drifting slowly. The fit of chapter 7 is
then run on the simulated shots from several random starting points.

Measured: for each parameter, how close the fits come to its true value, and how widely they spread; and whether the
searches from different starts end in the same place, or stop in valleys and local minima. A parameter the fit
cannot recover is fixed by design in section 7.7.

Trainability can depend on where in parameter space the true values lie, so B.2 is rerun with the fitted values of
chapter 8, to check that its conclusions still hold.

## B.3 The check of the inference

A test of the inference of chapter 5, run with the parameters and $\sigma$ fitted in chapter 8. About twenty teams
play thousands of matches by chapter 4's rules, each team's skill pool changing slowly along its own curve, for
example a sine wave with its own period, amplitude and phase. The inference is run on the simulated shots alone.

Measured: how far the centre of each team's distribution lags behind its true red balls; whether an 80% interval
holds the truth in about 80% of matches; and how many matches a team needs before its distribution stops narrowing.
It verifies the fitted $\sigma$ and tests the assumption of independent skills of section 5.6. It cannot show whether
the model describes real football. The earlier text of this check is in commit `3c787bf`.

## B.4 The formulas over the match urns

Chapter 4 gives the formulas for each step once the step before is known. To compare them with many matches, they have to be averaged over everything that can happen before that step, above all over the match urns. This section gives those averages, and the numbers behind the figure of section 4.8. The rough fit of B.1 uses the same averages.

The number of shots does not depend on the teams (section 4.4), so its formula needs no averaging.

Start with the match urns given. The home share of shots is binomial over the shots (section 4.5). Averaged over the number of shots, for matches with at least one shot, it has mean $q$, variance $q(1 - q) \thinspace E[1/N]$ and third central moment $q(1 - q)(1 - 2q) \thinspace E[1/N^2]$.

A home shot is an ordinary chance with probability $(q - \beta_H)/q$ and a big chance with probability $\beta_H/q$. Each kind has the xG distribution of section 4.6, with means $\mu_{H,o}$ and $\mu_{H,b}$. For an away shot, $1 - q$ and $\beta_A$ take the place of $q$ and $\beta_H$.

Each round gives a home goal with probability $\gamma_H$ and an away goal with probability $\gamma_A$:

$$
\gamma_H = p_t \big[(q - \beta_H) \thinspace \mu_{H,o} + \beta_H \thinspace \mu_{H,b}\big], \qquad
\gamma_A = p_t \big[(1 - q - \beta_A) \thinspace \mu_{A,o} + \beta_A \thinspace \mu_{A,b}\big]
$$

The rounds are independent given the match urns, so a team's goals are binomial over the $n$ rounds, with mean $n\gamma$, variance $n\gamma(1 - \gamma)$ and third central moment $n\gamma(1 - \gamma)(1 - 2\gamma)$.

The result depends only on the goal difference. It starts at 0, and in each round it goes up by one with probability $\gamma_H$, down by one with probability $\gamma_A$, and otherwise stays the same. Adding one round at a time gives the probability of every goal difference after $n$ rounds, and with it the probabilities of a home win, a draw and an away win.

These values are then averaged over the match urns. A pair of match urns has the product of the two teams' probabilities from section 4.3. The average runs over parts $r$, each with a weight $\omega_r$:

- Home share, goals and result: one part for each pair of match urns, weighted by the pair's probability.
- xG of a home shot: two parts for each pair, ordinary and big chances, weighted by the pair's probability times $q - \beta_H$ and $\beta_H$. Match urns that give the home team more shots therefore count more, as they do when all home shots are pooled.
- xG of an away shot: the same, with $1 - q - \beta_A$ and $\beta_A$.

The weights are scaled to add up to 1. With $\mu_r$, $\sigma_r^2$ and $t_r$ the mean, variance and third central moment of part $r$:

- Mean: $\mu = \sum_r \omega_r \mu_r$
- Variance: the square of the standard deviation $\sigma$, $\sigma^2 = \sum_r \omega_r \big(\sigma_r^2 + (\mu_r - \mu)^2\big)$
- Skewness: $\sum_r \omega_r \big(t_r + 3(\mu_r - \mu)\sigma_r^2 + (\mu_r - \mu)^3\big) / \sigma^3$

Pairs of match urns that would tie for ever are left out, and the simulation fills the match urns again if it draws such a pair. With the parameters used here, that can only happen when both are all red, which has a probability below $10^{-15}$ in every matchup.

The tables give the numbers. A matchup is given by the red balls in the two skill pools. Together the teams have 26 (low), 34 (middle) or 42 (high) red balls, and the home team has 6 fewer than the away team (weaker), as many (equal), or 6 more (stronger). The parameters are the example values of section 4.2.

<!-- table B.4 start -->
**Shots in a match, N**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 25.0 | 24.9 | 4.3 | 4.3 | 0.12 | 0.12 |
| Low | Equal | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.10 |
| Low | Stronger | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.11 |
| Middle | Weaker | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.10 |
| Middle | Equal | 25.0 | 24.9 | 4.3 | 4.3 | 0.12 | 0.14 |
| Middle | Stronger | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.11 |
| High | Weaker | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.13 |
| High | Equal | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.12 |
| High | Stronger | 25.0 | 25.0 | 4.3 | 4.3 | 0.12 | 0.11 |

**Home share of shots, S**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.473 | 0.472 | 0.227 | 0.227 | 0.24 | 0.23 |
| Low | Equal | 0.596 | 0.597 | 0.225 | 0.226 | -0.16 | -0.15 |
| Low | Stronger | 0.715 | 0.715 | 0.205 | 0.204 | -0.56 | -0.57 |
| Middle | Weaker | 0.469 | 0.471 | 0.219 | 0.218 | 0.17 | 0.16 |
| Middle | Equal | 0.577 | 0.576 | 0.217 | 0.218 | -0.16 | -0.16 |
| Middle | Stronger | 0.681 | 0.681 | 0.203 | 0.202 | -0.49 | -0.48 |
| High | Weaker | 0.468 | 0.468 | 0.213 | 0.214 | 0.14 | 0.14 |
| High | Equal | 0.565 | 0.565 | 0.213 | 0.212 | -0.15 | -0.15 |
| High | Stronger | 0.660 | 0.659 | 0.201 | 0.202 | -0.44 | -0.43 |

**xG of a home shot**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.112 | 0.111 | 0.125 | 0.124 | 2.21 | 2.22 |
| Low | Equal | 0.129 | 0.128 | 0.138 | 0.138 | 1.86 | 1.86 |
| Low | Stronger | 0.146 | 0.145 | 0.149 | 0.149 | 1.58 | 1.59 |
| Middle | Weaker | 0.133 | 0.133 | 0.141 | 0.141 | 1.77 | 1.77 |
| Middle | Equal | 0.150 | 0.150 | 0.152 | 0.152 | 1.52 | 1.51 |
| Middle | Stronger | 0.167 | 0.167 | 0.162 | 0.161 | 1.30 | 1.30 |
| High | Weaker | 0.152 | 0.152 | 0.153 | 0.153 | 1.48 | 1.48 |
| High | Equal | 0.169 | 0.169 | 0.162 | 0.162 | 1.28 | 1.28 |
| High | Stronger | 0.187 | 0.186 | 0.171 | 0.171 | 1.09 | 1.10 |

**xG of an away shot**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.126 | 0.126 | 0.136 | 0.136 | 1.92 | 1.92 |
| Low | Equal | 0.110 | 0.110 | 0.124 | 0.123 | 2.26 | 2.27 |
| Low | Stronger | 0.094 | 0.094 | 0.109 | 0.108 | 2.73 | 2.74 |
| Middle | Weaker | 0.147 | 0.147 | 0.151 | 0.151 | 1.56 | 1.56 |
| Middle | Equal | 0.130 | 0.130 | 0.140 | 0.140 | 1.82 | 1.83 |
| Middle | Stronger | 0.114 | 0.114 | 0.128 | 0.128 | 2.13 | 2.14 |
| High | Weaker | 0.166 | 0.167 | 0.162 | 0.162 | 1.31 | 1.31 |
| High | Equal | 0.150 | 0.150 | 0.152 | 0.153 | 1.52 | 1.51 |
| High | Stronger | 0.134 | 0.134 | 0.142 | 0.142 | 1.75 | 1.75 |

**Home goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.32 | 1.30 | 1.44 | 1.42 | 1.40 | 1.41 |
| Low | Equal | 1.92 | 1.91 | 1.74 | 1.74 | 1.14 | 1.13 |
| Low | Stronger | 2.60 | 2.59 | 2.02 | 2.01 | 0.94 | 0.91 |
| Middle | Weaker | 1.56 | 1.57 | 1.60 | 1.59 | 1.33 | 1.29 |
| Middle | Equal | 2.16 | 2.16 | 1.89 | 1.90 | 1.10 | 1.12 |
| Middle | Stronger | 2.85 | 2.84 | 2.15 | 2.13 | 0.92 | 0.90 |
| High | Weaker | 1.78 | 1.77 | 1.73 | 1.73 | 1.27 | 1.25 |
| High | Equal | 2.39 | 2.40 | 2.01 | 2.02 | 1.07 | 1.06 |
| High | Stronger | 3.08 | 3.07 | 2.26 | 2.26 | 0.90 | 0.91 |

**Away goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.66 | 1.65 | 1.68 | 1.68 | 1.29 | 1.31 |
| Low | Equal | 1.11 | 1.11 | 1.36 | 1.36 | 1.61 | 1.58 |
| Low | Stronger | 0.67 | 0.67 | 1.03 | 1.03 | 2.03 | 2.00 |
| Middle | Weaker | 1.95 | 1.94 | 1.84 | 1.85 | 1.21 | 1.21 |
| Middle | Equal | 1.38 | 1.38 | 1.54 | 1.55 | 1.47 | 1.46 |
| Middle | Stronger | 0.91 | 0.92 | 1.23 | 1.23 | 1.80 | 1.79 |
| High | Weaker | 2.21 | 2.21 | 1.98 | 1.99 | 1.14 | 1.17 |
| High | Equal | 1.63 | 1.64 | 1.69 | 1.70 | 1.37 | 1.35 |
| High | Stronger | 1.14 | 1.14 | 1.39 | 1.39 | 1.65 | 1.59 |

**Probability of the result**

| Combined strength | Home team | Home win, formula | Home win, simulation | Draw, formula | Draw, simulation | Away win, formula | Away win, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.361 | 0.356 | 0.181 | 0.183 | 0.458 | 0.460 |
| Low | Equal | 0.545 | 0.544 | 0.172 | 0.171 | 0.283 | 0.285 |
| Low | Stronger | 0.719 | 0.718 | 0.136 | 0.136 | 0.145 | 0.146 |
| Middle | Weaker | 0.369 | 0.373 | 0.158 | 0.156 | 0.473 | 0.471 |
| Middle | Equal | 0.538 | 0.538 | 0.152 | 0.152 | 0.310 | 0.310 |
| Middle | Stronger | 0.700 | 0.699 | 0.125 | 0.126 | 0.175 | 0.175 |
| High | Weaker | 0.375 | 0.374 | 0.141 | 0.141 | 0.484 | 0.485 |
| High | Equal | 0.533 | 0.533 | 0.138 | 0.135 | 0.329 | 0.332 |
| High | Stronger | 0.687 | 0.685 | 0.116 | 0.117 | 0.198 | 0.198 |
<!-- table B.4 end -->

## B.6 Shots and the score

This section looks at how the shots in the Premier League change with the score, to see whether the model should take the score into account.

### Method

The data is all 3,800 matches from 2014/15 to 2023/24, with shots and xG from Understat. Understat is down, so they come from the archive worldfootballR_data, which has these ten seasons complete. In every match, the goals among the shots, own goals included, add up to the final score.

The matches are put in nine groups as in B.1, with final points standing in for skill: three levels of the two teams' combined strength, and in each of them the home team is weaker, equal or stronger. Each group is then split by game state: the home team leads, the score is level or the away team leads. This gives 27 cells.

A match can visit several cells, so it is cut into segments, with a new one each time the game state changes. The goal that changes the game state belongs to the segment it ends.

Four quantities are measured in each cell. The shots per minute are the cell's shots divided by its minutes, in the first 90 minutes, since Understat does not say when a match ended. The home share of shots is the home team's shots divided by all shots. The xG of a home shot and of an away shot are the averages over those shots, penalties included. Long segments therefore count more than short ones in the first two.

Each mean has a standard error, which shows how much it would vary with another set of matches. The cell's matches are drawn again at random with replacement 2,000 times, and the standard error is the standard deviation of the mean over these draws.

Each quantity has a figure with a histogram for each cell. The shots per minute and the home share have one value per segment, and the xG has one per shot. Of the 10,228 segments, 341 have no whole minute among the first 90 and 267 have no shots, so they are missing from the first and the second of these.

The background of a cell is darker the higher its mean, on a scale of its own for each figure. An arrow points from a cell to its neighbour when the neighbour's mean is higher by more than two standard errors of the difference, $\sqrt{s_1^2 + s_2^2}$, where $s_1$ and $s_2$ are the standard errors of the two means. Cells above each other are only compared within the same combined strength, so that only one thing changes at a time. Each figure has 36 comparisons, so one or two arrows can be expected by chance.

### Findings

**The home share of shots depends on both the teams and the score.** It rises when the home team is stronger, and falls when the home team leads. Of the 36 possible arrows, 33 are drawn, and every arrow between game states points away from the leading team. Averaged over the combined strength, the leading team's share is 5 to 10 percentage points lower than when the score is level. Stronger teams show no sign of losing less than weaker teams.

![Home share of shots in the 27 cells](figures/B6-home-share.png)

**The number of shots hardly changes.** Only 6 arrows are drawn, and two of them are between game states. Both point to a stronger home team that is behind. Two other things affect these means: shots do not come equally often in every minute of a match, and there are few shots in the two minutes after a goal, while play restarts. With both taken out, the shots per minute change by between -6% and +5% from a level score to a lead. The clearest change is the fall of 6% when a stronger home team leads.

![Shots per minute in the 27 cells](figures/B6-shots-per-minute.png)

**The leading team gets better shots.** In all nine groups, the xG of a home shot is clearly higher when the home team leads than when the score is level. The same holds for an away shot when the away team leads, in eight of the nine. On average the xG is 0.023 to 0.031 higher. The team that is behind gets slightly worse shots, but the difference is only clear in one group for home shots and three for away shots.

![xG of a home shot in the 27 cells](figures/B6-home-xg.png)

![xG of an away shot in the 27 cells](figures/B6-away-xg.png)

**The score itself is the likely cause.** The main other explanation is form: a team having a good day both leads more often and has more and better shots. Form would raise the leading team's share of the shots, but the share falls. Form would raise the xG, but hardly by this much. At a level score, the xG of a stronger team's shots is only 0.013 higher than a weaker team's, and the leading team gains about twice that.

The mean xG of a shot also rises over the ten seasons, from 0.099 to 0.125. This does not explain the difference, since the game states are spread evenly over the seasons. Red cards can change both the score and the shots, but the data does not show them.

### Conclusion

The model should take the score into account, in two of its mechanics. The draw that decides who shoots (section 4.5) should give the leading team a smaller share of the shots, and the shot urn (section 4.6) should give its shots a higher xG. The tempo urn can stay as it is, since the changes in the number of shots are small and go in both directions. Nothing here calls for a change in how the match urns are drawn. Whether the new mechanics make the predictions better has to be tested.

### Variance and skewness of the xG

The means are printed in the figures. These tables give the variance and skewness of the xG, which the new mechanics should also reproduce. The other two quantities have none, since theirs would depend on how many short segments a cell has.

<!-- table B.6 start -->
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
<!-- table B.6 end -->
