# Appendix B. Starting point and checks on simulated data

> **Draft, not verified.** The claims in this chapter are not yet backed by figures or tables from the code. See the
> status table in [README.md](README.md).

This appendix holds the work that supports the fit without being part of it: the rough fit that gives the starting
point, two checks on simulated data, and the averages that the comparisons in this book are built on. Simulated matches come from the model itself, so they cannot fit it to real
football. They can show what the method recovers when the model is right by construction.

Sections B.1 and B.4 are written. For B.2 and B.3 only the plan is given, and the to-dos are in `docs/book/README.md`.

## B.1 The rough fit

The rough fit is the starting point of the search of section 7.8, and its values generate the simulated data of B.2. It chooses the parameters so that the formulas of B.4 come close to the mean, standard deviation and skewness of three Premier League seasons. Each team's final points stand in for its skill: the lowest and the highest team of a season get a fixed number of red balls, and the others are placed between them in proportion to their points.

Some parameters are fixed by design. The skill pool has $M_s = 500$ balls. The fitted teams differ by only about 6% of the skill pool, so a pool of 100 balls would give them about 6 skill levels, while 500 balls give about 30. The shot urn always holds 100 balls before any are removed: $X_o + K_a = X_b + K_a = 100$. One red ball is then worth 0.01 xG, and with $x_o = 1$ and $x_b$ at most one above the highest ordinary xG in hundredths, the urns can give every two-decimal xG within their range. The number of rounds is $n = 100$. Each team draws $K_s = 6$ balls to decide who shoots. In trials, a larger $K_s$ fitted about as well, but needed a larger match urn and gave fewer skill levels.

The rest are fitted. The tempo urn is set directly from the mean number of shots. The other parameters are changed a few balls at a time, for as long as the error falls. The error adds up the squared gaps between the model and the Premier League in the home share of shots and the xG of a shot, each gap measured in the real value's standard errors. The standard errors show how much the real values would vary with another set of matches, so uncertain values count less.

Goals are not part of the error. Understat's xG adds up to more than the goals scored in all three seasons, so the model cannot match both. The fit follows the xG, since the inference of chapter 5 reads Understat's xG. Whether that xG needs a correction first is left open.

The fit is compared with all 1,140 Premier League matches of 2023/24, 2024/25 and 2025/26, with xG from Understat. The matches are split in three by the two teams' summed final points, and in three by the home team's final points minus the away team's. Own goals count as goals, but not as shots. The rough-fit values come from the formulas of B.4, averaged over the skill pools of each group's matches. In the tables, "real" is the Premier League and "fit" the rough fit.

The figure shows the same values as the tables below it. The bars are two standard errors of the real value to each side: where the fitted value lies outside them, the gap is more than chance would usually give.

![The rough fit against the Premier League for nine groups of matches](figures/B1-rough-fit.png)

<!-- table B.1 start -->
**Rough-fit parameter values**

| Parameter | Value |
| --- | ---: |
| $M_s$ | 500 |
| $M_u$ | 118 |
| $x_H$ | 2 |
| $n$ | 100 |
| $M_t$ | 100 |
| $m_t$ | 26 |
| $K_s$ | 6 |
| $b$ | 3 |
| $K_a$ | 47 |
| $K_d$ | 27 |
| $X_o$ | 53 |
| $x_o$ | 1 |
| $X_b$ | 53 |
| $x_b$ | 49 |
| $m_s$ of each season's lowest and highest team | 99 and 129 |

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
| Low | Weaker | 0.448 | 0.474 | 0.166 | 0.142 | 0.12 | 0.05 |
| Low | Equal | 0.532 | 0.529 | 0.126 | 0.141 | -0.51 | -0.05 |
| Low | Stronger | 0.648 | 0.584 | 0.131 | 0.140 | -0.51 | -0.15 |
| Middle | Weaker | 0.480 | 0.481 | 0.165 | 0.143 | -0.26 | 0.03 |
| Middle | Equal | 0.553 | 0.528 | 0.133 | 0.141 | -0.10 | -0.05 |
| Middle | Stronger | 0.598 | 0.575 | 0.159 | 0.141 | -0.23 | -0.13 |
| High | Weaker | 0.443 | 0.478 | 0.167 | 0.141 | 0.31 | 0.04 |
| High | Equal | 0.560 | 0.527 | 0.124 | 0.141 | -0.01 | -0.05 |
| High | Stronger | 0.669 | 0.575 | 0.137 | 0.140 | -0.31 | -0.13 |

**xG of a home shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.112 | 0.109 | 0.158 | 0.157 | 2.40 | 2.51 |
| Low | Equal | 0.128 | 0.125 | 0.170 | 0.166 | 2.14 | 2.29 |
| Low | Stronger | 0.133 | 0.140 | 0.179 | 0.173 | 2.21 | 2.12 |
| Middle | Weaker | 0.119 | 0.118 | 0.167 | 0.164 | 2.42 | 2.36 |
| Middle | Equal | 0.121 | 0.130 | 0.167 | 0.169 | 2.34 | 2.22 |
| Middle | Stronger | 0.128 | 0.145 | 0.174 | 0.177 | 2.38 | 2.04 |
| High | Weaker | 0.120 | 0.122 | 0.163 | 0.167 | 2.36 | 2.30 |
| High | Equal | 0.135 | 0.137 | 0.173 | 0.175 | 2.08 | 2.12 |
| High | Stronger | 0.132 | 0.151 | 0.173 | 0.181 | 2.26 | 1.97 |

**xG of an away shot**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 0.138 | 0.124 | 0.181 | 0.165 | 2.13 | 2.31 |
| Low | Equal | 0.121 | 0.110 | 0.166 | 0.158 | 2.36 | 2.50 |
| Low | Stronger | 0.106 | 0.094 | 0.155 | 0.149 | 2.63 | 2.75 |
| Middle | Weaker | 0.132 | 0.129 | 0.169 | 0.170 | 2.10 | 2.23 |
| Middle | Equal | 0.122 | 0.114 | 0.172 | 0.161 | 2.40 | 2.42 |
| Middle | Stronger | 0.108 | 0.103 | 0.152 | 0.156 | 2.76 | 2.57 |
| High | Weaker | 0.133 | 0.135 | 0.175 | 0.174 | 2.28 | 2.14 |
| High | Equal | 0.119 | 0.122 | 0.157 | 0.167 | 2.40 | 2.30 |
| High | Stronger | 0.122 | 0.107 | 0.166 | 0.160 | 2.32 | 2.49 |

**Home goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 1.03 | 1.35 | 0.93 | 1.33 | 0.57 | 1.20 |
| Low | Equal | 1.58 | 1.72 | 1.25 | 1.50 | 0.63 | 1.06 |
| Low | Stronger | 2.05 | 2.12 | 1.12 | 1.68 | 0.21 | 0.96 |
| Middle | Weaker | 1.14 | 1.48 | 1.09 | 1.40 | 0.61 | 1.16 |
| Middle | Equal | 1.47 | 1.78 | 1.17 | 1.53 | 0.69 | 1.04 |
| Middle | Stronger | 1.99 | 2.17 | 1.36 | 1.71 | 0.39 | 0.96 |
| High | Weaker | 1.12 | 1.52 | 1.06 | 1.41 | 0.93 | 1.14 |
| High | Equal | 2.02 | 1.88 | 1.45 | 1.58 | 0.58 | 1.02 |
| High | Stronger | 2.29 | 2.26 | 1.36 | 1.74 | 0.47 | 0.93 |

**Away goals**

| Combined strength | Home team | Mean, real | Mean, fit | SD, real | SD, fit | Skewness, real | Skewness, fit |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | Weaker | 2.05 | 1.69 | 1.43 | 1.50 | 0.94 | 1.08 |
| Low | Equal | 1.29 | 1.34 | 1.05 | 1.32 | 0.56 | 1.20 |
| Low | Stronger | 0.85 | 1.02 | 0.87 | 1.15 | 0.76 | 1.37 |
| Middle | Weaker | 1.86 | 1.74 | 1.26 | 1.53 | 0.69 | 1.08 |
| Middle | Equal | 1.19 | 1.40 | 1.04 | 1.35 | 0.76 | 1.18 |
| Middle | Stronger | 1.13 | 1.14 | 1.00 | 1.22 | 0.85 | 1.31 |
| High | Weaker | 1.82 | 1.84 | 1.33 | 1.57 | 0.87 | 1.04 |
| High | Equal | 1.22 | 1.50 | 0.99 | 1.41 | 0.67 | 1.15 |
| High | Stronger | 0.92 | 1.19 | 0.88 | 1.24 | 0.87 | 1.28 |

**Typical gap between the rough fit and the Premier League, in standard errors**

| Quantity | Mean | SD | Skewness |
| --- | ---: | ---: | ---: |
| Shots in a match, N | 1.0 | 4.2 | 1.7 |
| Home share of shots, S | 3.7 | 1.9 | 1.4 |
| xG of a home shot | 2.2 | 0.9 | 1.7 |
| xG of an away shot | 1.8 | 1.4 | 1.2 |
| Home goals | 2.6 | 5.7 | 3.2 |
| Away goals | 2.1 | 4.3 | 2.4 |

**Share of shots by xG**

| xG | Premier League | Rough fit |
| --- | --- | --- |
| 0.00 to 0.04 | 37.4% | 29.2% |
| 0.05 to 0.09 | 32.8% | 41.6% |
| 0.10 to 0.14 | 11.5% | 16.5% |
| 0.15 to 0.19 | 1.3% | 1.3% |
| 0.20 to 0.29 | 2.3% | 0.0% |
| 0.30 to 0.39 | 4.9% | 0.0% |
| 0.40 to 0.49 | 3.8% | 0.0% |
| 0.50 to 0.59 | 2.6% | 7.4% |
| 0.60 to 0.69 | 1.4% | 3.9% |
| 0.70 to 1.00 | 1.9% | 0.0% |

The shot urns can give xG from 0.01 to 0.96, with 0 two-decimal values missing in between. But 11.7% of the real shots have an xG that the model gives to fewer than one shot in a million.
<!-- table B.1 end -->

The xG of a shot fits well in mean, standard deviation and skewness. The home share of shots fits less well. It moves less with the teams' strength in the model than in the Premier League, because the same red balls also decide the xG, which moves less with strength.

The number of shots varies more in the Premier League than in the model, where every match uses the same tempo urn. Goals vary less in the Premier League than in the model.

The spread of xG over the shots has the wrong shape, even though its mean, standard deviation and skewness fit. The model gives ordinary chances up to about 0.2 and big chances above about 0.5, and almost nothing between, where the Premier League has many shots. The inference of chapter 5 would find those shots almost impossible.

This comes from how the rough fit was set up, not from the rules of the game. The fit does not look at the shape, and it requires 100 balls in the shot urn, which takes many marked balls for a big chance. They outweigh the drawn balls, so all big chances get nearly the same xG. In a trial without that requirement, and with the shape included in the error, the search chose only 7 marked balls for a big chance, 6 of them red. The model then gave shots over the whole range, and the share of real shots that it hardly ever gives fell from 11.7% to about 1%. The mean, standard deviation and skewness fitted somewhat worse, with an error of about 400 instead of 307. The fit of chapter 8 should therefore include the shape of the xG distribution and leave the size of the shot urn free.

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
