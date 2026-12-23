# Appendix B. Starting point and checks on simulated data

> **Partly verified.** B.1 and B.4 are verified. B.5 is ready for review. B.2 and B.3 are plans. See the status table in [README.md](README.md).

This appendix holds the work that supports the fit without being part of it: the rough fit that gives the starting
point, two checks on simulated data, and the averages that the comparisons in this book are built on. Simulated matches come from the model itself, so they cannot fit it to real
football. They can show what the method recovers when the model is right by construction.

Sections B.1, B.4 and B.5 are written. For B.2 and B.3 only the plan is given, and the to-dos are in `docs/book/README.md`.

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
| $M_u$ | 182 |
| $x_H$ | 5 |
| $n$ | 100 |
| $M_t$ | 100 |
| $m_t$ | 26 |
| $K_s$ | 6 |
| $b$ | 3 |
| $K_a$ | 32 |
| $K_d$ | 28 |
| $X_o$ | 64 |
| $x_o$ | 1 |
| $X_b$ | 7 |
| $x_b$ | 6 |
| $m_s$ of each season's lowest and highest team | 938 and 1029 |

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
| Low | Weaker | 0.448 | 0.472 | 0.166 | 0.131 | 0.12 | 0.04 |
| Low | Equal | 0.532 | 0.518 | 0.126 | 0.130 | -0.51 | -0.03 |
| Low | Stronger | 0.648 | 0.564 | 0.131 | 0.130 | -0.51 | -0.10 |
| Middle | Weaker | 0.480 | 0.476 | 0.165 | 0.132 | -0.26 | 0.03 |
| Middle | Equal | 0.553 | 0.518 | 0.133 | 0.130 | -0.10 | -0.03 |
| Middle | Stronger | 0.598 | 0.559 | 0.159 | 0.131 | -0.23 | -0.09 |
| High | Weaker | 0.443 | 0.473 | 0.167 | 0.131 | 0.31 | 0.04 |
| High | Equal | 0.560 | 0.517 | 0.124 | 0.131 | -0.01 | -0.03 |
| High | Stronger | 0.669 | 0.560 | 0.137 | 0.130 | -0.31 | -0.09 |

**xG of a home shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.112 | 0.108 | 0.158 | 0.148 | 2.40 | 2.11 |
| Low | Equal | 0.128 | 0.123 | 0.170 | 0.159 | 2.14 | 1.97 |
| Low | Stronger | 0.133 | 0.139 | 0.179 | 0.170 | 2.21 | 1.81 |
| Middle | Weaker | 0.119 | 0.110 | 0.167 | 0.151 | 2.42 | 2.13 |
| Middle | Equal | 0.121 | 0.123 | 0.167 | 0.160 | 2.34 | 1.99 |
| Middle | Stronger | 0.128 | 0.138 | 0.174 | 0.171 | 2.38 | 1.86 |
| High | Weaker | 0.120 | 0.109 | 0.163 | 0.151 | 2.36 | 2.18 |
| High | Equal | 0.135 | 0.123 | 0.173 | 0.161 | 2.08 | 2.04 |
| High | Stronger | 0.132 | 0.139 | 0.173 | 0.172 | 2.26 | 1.88 |

**xG of an away shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.138 | 0.127 | 0.181 | 0.161 | 2.13 | 1.93 |
| Low | Equal | 0.121 | 0.111 | 0.166 | 0.150 | 2.36 | 2.09 |
| Low | Stronger | 0.106 | 0.098 | 0.155 | 0.139 | 2.63 | 2.24 |
| Middle | Weaker | 0.132 | 0.126 | 0.169 | 0.162 | 2.10 | 1.97 |
| Middle | Equal | 0.122 | 0.112 | 0.172 | 0.151 | 2.40 | 2.11 |
| Middle | Stronger | 0.108 | 0.100 | 0.152 | 0.142 | 2.76 | 2.25 |
| High | Weaker | 0.133 | 0.127 | 0.175 | 0.164 | 2.28 | 2.00 |
| High | Equal | 0.119 | 0.112 | 0.157 | 0.153 | 2.40 | 2.15 |
| High | Stronger | 0.122 | 0.099 | 0.166 | 0.142 | 2.32 | 2.30 |

**Home goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.03 | 1.33 | 0.93 | 1.29 | 0.57 | 1.16 |
| Low | Equal | 1.58 | 1.66 | 1.25 | 1.44 | 0.63 | 1.05 |
| Low | Stronger | 2.05 | 2.04 | 1.12 | 1.62 | 0.21 | 0.96 |
| Middle | Weaker | 1.14 | 1.37 | 1.09 | 1.31 | 0.61 | 1.15 |
| Middle | Equal | 1.47 | 1.66 | 1.17 | 1.44 | 0.69 | 1.04 |
| Middle | Stronger | 1.99 | 2.01 | 1.36 | 1.61 | 0.39 | 0.98 |
| High | Weaker | 1.12 | 1.35 | 1.06 | 1.29 | 0.93 | 1.15 |
| High | Equal | 2.02 | 1.66 | 1.45 | 1.44 | 0.58 | 1.05 |
| High | Stronger | 2.29 | 2.02 | 1.36 | 1.61 | 0.47 | 0.96 |

**Away goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 2.05 | 1.74 | 1.43 | 1.49 | 0.94 | 1.03 |
| Low | Equal | 1.29 | 1.39 | 1.05 | 1.32 | 0.56 | 1.13 |
| Low | Stronger | 0.85 | 1.11 | 0.87 | 1.17 | 0.76 | 1.25 |
| Middle | Weaker | 1.86 | 1.71 | 1.26 | 1.48 | 0.69 | 1.06 |
| Middle | Equal | 1.19 | 1.40 | 1.04 | 1.32 | 0.76 | 1.13 |
| Middle | Stronger | 1.13 | 1.15 | 1.00 | 1.19 | 0.85 | 1.24 |
| High | Weaker | 1.82 | 1.74 | 1.33 | 1.49 | 0.87 | 1.03 |
| High | Equal | 1.22 | 1.41 | 0.99 | 1.32 | 0.67 | 1.12 |
| High | Stronger | 0.92 | 1.13 | 0.88 | 1.18 | 0.87 | 1.24 |

**Typical gap between the rough fit and the Premier League, in standard errors**

| Quantity | Mean | SD | Skewness |
| --- | ---: | ---: | ---: |
| Shots in a match, N | 1.0 | 4.2 | 1.7 |
| Home share of shots, S | 4.5 | 2.4 | 1.5 |
| xG of a home shot | 1.7 | 1.8 | 3.4 |
| xG of an away shot | 2.1 | 2.5 | 2.4 |
| Home goals | 2.1 | 4.7 | 3.2 |
| Away goals | 2.1 | 3.8 | 2.1 |

**Share of shots by xG**

| xG | Premier League | Rough fit |
| --- | --- | --- |
| 0.00 to 0.04 | 37.4% | 38.3% |
| 0.05 to 0.09 | 32.8% | 31.8% |
| 0.10 to 0.14 | 11.5% | 12.3% |
| 0.15 to 0.19 | 1.3% | 1.3% |
| 0.20 to 0.29 | 2.3% | 1.7% |
| 0.30 to 0.39 | 4.9% | 4.3% |
| 0.40 to 0.49 | 3.8% | 4.0% |
| 0.50 to 0.59 | 2.6% | 4.0% |
| 0.60 to 0.69 | 1.4% | 1.7% |
| 0.70 to 1.00 | 1.9% | 0.5% |

Of the real shots, 1.3% have an xG that the model gives to fewer than one shot in a million.
<!-- table B.1 end -->

The model spreads the shots over the xG values much like the Premier League does. The main gap is at the top: the model gives too few shots above 0.7, where penalties are, and too many between 0.5 and 0.6. The mean xG of a shot fits fairly well, but its standard deviation and skewness are somewhat too low, for the same reason.

The big chances make this spread possible. Their marked set has only 7 balls, 6 of them red, so the balls the teams draw decide most of the xG, and it varies a lot from one big chance to the next.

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
| Low | Weaker | 0.099 | 0.099 | 0.098 | 0.098 | 2.10 | 2.11 |
| Low | Equal | 0.113 | 0.113 | 0.108 | 0.108 | 1.77 | 1.77 |
| Low | Stronger | 0.127 | 0.127 | 0.116 | 0.116 | 1.50 | 1.51 |
| Middle | Weaker | 0.117 | 0.117 | 0.111 | 0.111 | 1.68 | 1.68 |
| Middle | Equal | 0.131 | 0.131 | 0.118 | 0.119 | 1.44 | 1.43 |
| Middle | Stronger | 0.145 | 0.145 | 0.126 | 0.125 | 1.23 | 1.23 |
| High | Weaker | 0.133 | 0.133 | 0.120 | 0.120 | 1.40 | 1.40 |
| High | Equal | 0.147 | 0.147 | 0.126 | 0.126 | 1.20 | 1.21 |
| High | Stronger | 0.161 | 0.161 | 0.132 | 0.132 | 1.03 | 1.03 |

**xG of an away shot**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.111 | 0.111 | 0.107 | 0.107 | 1.82 | 1.82 |
| Low | Equal | 0.098 | 0.098 | 0.097 | 0.097 | 2.15 | 2.16 |
| Low | Stronger | 0.085 | 0.084 | 0.086 | 0.085 | 2.59 | 2.61 |
| Middle | Weaker | 0.128 | 0.128 | 0.118 | 0.118 | 1.48 | 1.48 |
| Middle | Equal | 0.115 | 0.115 | 0.110 | 0.109 | 1.73 | 1.74 |
| Middle | Stronger | 0.102 | 0.101 | 0.101 | 0.100 | 2.03 | 2.04 |
| High | Weaker | 0.145 | 0.145 | 0.126 | 0.126 | 1.24 | 1.23 |
| High | Equal | 0.131 | 0.131 | 0.119 | 0.119 | 1.44 | 1.43 |
| High | Stronger | 0.118 | 0.118 | 0.112 | 0.112 | 1.66 | 1.66 |

**Home goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.17 | 1.15 | 1.31 | 1.30 | 1.41 | 1.41 |
| Low | Equal | 1.69 | 1.68 | 1.58 | 1.58 | 1.15 | 1.15 |
| Low | Stronger | 2.27 | 2.25 | 1.82 | 1.80 | 0.95 | 0.93 |
| Middle | Weaker | 1.37 | 1.38 | 1.45 | 1.45 | 1.34 | 1.31 |
| Middle | Equal | 1.89 | 1.88 | 1.70 | 1.70 | 1.11 | 1.12 |
| Middle | Stronger | 2.47 | 2.46 | 1.93 | 1.92 | 0.93 | 0.93 |
| High | Weaker | 1.55 | 1.55 | 1.56 | 1.56 | 1.28 | 1.26 |
| High | Equal | 2.07 | 2.08 | 1.80 | 1.81 | 1.08 | 1.06 |
| High | Stronger | 2.66 | 2.65 | 2.02 | 2.02 | 0.91 | 0.92 |

**Away goals**

| Combined strength | Home team | Mean, formula | Mean, simulation | SD, formula | SD, simulation | Skewness, formula | Skewness, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.46 | 1.46 | 1.52 | 1.52 | 1.30 | 1.31 |
| Low | Equal | 0.98 | 0.99 | 1.24 | 1.25 | 1.61 | 1.60 |
| Low | Stronger | 0.60 | 0.60 | 0.95 | 0.95 | 2.03 | 2.03 |
| Middle | Weaker | 1.70 | 1.70 | 1.66 | 1.66 | 1.22 | 1.23 |
| Middle | Equal | 1.21 | 1.22 | 1.39 | 1.40 | 1.48 | 1.48 |
| Middle | Stronger | 0.81 | 0.82 | 1.12 | 1.13 | 1.80 | 1.79 |
| High | Weaker | 1.93 | 1.93 | 1.77 | 1.78 | 1.16 | 1.17 |
| High | Equal | 1.42 | 1.43 | 1.52 | 1.53 | 1.38 | 1.36 |
| High | Stronger | 1.00 | 1.00 | 1.26 | 1.26 | 1.66 | 1.61 |

**Probability of the result**

| Combined strength | Home team | Home win, formula | Home win, simulation | Draw, formula | Draw, simulation | Away win, formula | Away win, simulation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.352 | 0.348 | 0.203 | 0.203 | 0.445 | 0.449 |
| Low | Equal | 0.528 | 0.527 | 0.194 | 0.195 | 0.278 | 0.279 |
| Low | Stronger | 0.698 | 0.697 | 0.157 | 0.156 | 0.146 | 0.147 |
| Middle | Weaker | 0.361 | 0.364 | 0.178 | 0.176 | 0.461 | 0.459 |
| Middle | Equal | 0.523 | 0.523 | 0.172 | 0.174 | 0.304 | 0.303 |
| Middle | Stronger | 0.681 | 0.680 | 0.144 | 0.147 | 0.175 | 0.174 |
| High | Weaker | 0.367 | 0.365 | 0.161 | 0.161 | 0.472 | 0.474 |
| High | Equal | 0.520 | 0.521 | 0.157 | 0.154 | 0.324 | 0.325 |
| High | Stronger | 0.668 | 0.668 | 0.134 | 0.135 | 0.198 | 0.197 |
<!-- table B.4 end -->

## B.5 How noisy the signals of skill are

This section shows how much luck there is in everything that tells us about a team's skill. One team is followed through ten simulated seasons, where its true skill is known. The estimate comes from the inference of chapter 5, with the rough-fit parameters and $\sigma = 0.002$.

The team's skill is constant in the first season, and then rises and falls twice. It goes between 1024 and 948 red balls, which is about 3rd and 17th place among the other nineteen teams. Their skill changes too, along the same kind of curves as in section 5.10.

The estimate and the true skill are compared with three signals:

- **Points** are what the team got.
- **Expected points from the match urn** are what the two match urns of a match would give on average, by the formulas of B.4. They include the luck of the day's form, but no luck in the match itself. Nobody can see them in real football.
- **Expected points from the shots and the estimate** remove the luck of whether a shot goes in. The real match is followed shot by shot. With the probability given by its xG, each shot could have ended the other way. Then the match would have continued differently, so the later shots no longer count. The rest of that match is filled in with the goals that the two teams' estimates from before the match lead us to expect, Poisson distributed over the time left. The expected points are the average over the real match and all these alternatives.

![One team's true skill, estimate, points and expected points through ten seasons](figures/B5-signals.png)

Orange is the true skill and blue is the estimate, read on the left axis. The signals are read on the right axis. The axes are lined up so that equal heights mean equal skill: a team with that many red balls would average that many points against an average team.

Points are by far the noisiest signal. Over five matches, the team averages anything from 0 to 3 points per match. Not even a whole season is enough to even out the luck, as the table shows. In season 3 the team has the third best skill but finishes eighth, and in season 10 it has the twelfth best and finishes fifth.

<!-- table B.5 start -->
**The team's ten seasons**

| Season | Points | Points its skill would give | Place by points | Place by true skill |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 66 | 53 | 7 | 9 |
| 2 | 54 | 62 | 10 | 6 |
| 3 | 59 | 64 | 8 | 3 |
| 4 | 49 | 49 | 13 | 13 |
| 5 | 46 | 41 | 13 | 18 |
| 6 | 64 | 54 | 7 | 10 |
| 7 | 81 | 65 | 1 | 2 |
| 8 | 67 | 58 | 5 | 9 |
| 9 | 44 | 42 | 16 | 17 |
| 10 | 60 | 46 | 5 | 12 |
<!-- table B.5 end -->

Even the match urn is a noisy signal. In a single match, its expected points are typically 0.64 away from what the true skill would give, against 1.35 for the points. In the first season the skill never changes, and still the average over five matches moves between 0.9 and 2.2, while the changing opponents alone would only move it between 1.1 and 1.7. In this model, a run of good or bad form can be nothing but luck.

Expected points from the shots and the estimate are calmer, but late. They are typically only 0.36 away from what the true skill would give. That is not because the shots say more than the match urn, but because the estimate builds on all the earlier matches. For the same reason they fall behind when the skill changes: on average they are 0.06 too low while it rises, and 0.10 too high while it falls. The match urn has no such delay.

The estimate has the same two faults, an error and a delay. The error comes from the luck in the signals: in the first season it is on average 21 red balls too high, because the team happens to draw good match urns. The delay comes from the inference being careful. A few good matches can just as well be luck, so it has to see more of them before it moves far. On average the estimate is 8 red balls too low while the skill rises, and 10 too high while it falls.

The estimate can therefore never follow the true skill exactly. A larger $\sigma$ would shorten the delay, but the estimate would then follow more of the luck. The 80% interval holds the true skill in 73% of the matches here. That is less than it should be, because the inference expects skill to change at random from match to match, while this team's skill keeps moving the same way for more than two seasons at a time.
