# Appendix B. Starting point and checks on simulated data

> **Draft, not verified.** The claims in this chapter are not yet backed by figures or tables from the code. See the
> status table in [README.md](README.md).

This appendix holds the work that supports the fit without being part of it: the rough fit that gives the starting
point, and two checks on simulated data. Simulated matches come from the model itself, so they cannot fit it to real
football. They can show what the method recovers when the model is right by construction.

Section B.1 is written. For B.2 and B.3 only the plan is given, and the to-dos are in `docs/book/README.md`.

## B.1 The rough fit

The rough fit is the starting point of the search of section 7.8, and its values generate the simulated data of B.2. It chooses the parameters so that the formulas of section 4.8 come close to the mean, standard deviation and skewness of three Premier League seasons. Each team's final points stand in for its skill: the lowest and the highest team of a season get a fixed number of red balls, and the others are placed between them in proportion to their points.

**Fixed by design.**

- The skill pool has $M_s = 500$ balls. The fitted teams differ by only about 6% of the skill pool, so a pool of 100 balls would give them about 6 skill levels. With 500 balls there are about 30.
- The shot urn always holds 100 balls before any are cancelled: $X_o + K_a = X_b + K_a = 100$. One red ball is then 0.01 xG. With $x_o = 1$, and $x_b$ at most one above the highest ordinary xG in hundredths, the urns can give every two-decimal xG within their range.
- The rounds are $n = 100$, and $K_s = 6$. In trials, a larger $K_s$ fitted about as well, but needed a larger match urn and gave fewer skill levels.

**Fitted.** The tempo urn is set directly from the mean number of shots. The other parameters are changed a few balls at a time, for as long as the error falls. The error adds up the squared gaps between the model and the Premier League in the home share of shots and the xG of a shot, each gap measured in the real value's standard errors. The standard errors show how much the real values would vary with another set of matches, so uncertain values count less.

**Goals are not fitted.** Understat's xG adds up to more than the goals scored in all three seasons, so the model cannot match both. The fit follows the xG, since the inference of chapter 5 reads Understat's xG. Whether that xG needs a correction first is left open.

**The comparison.** The Premier League matches are all 1,140 of 2023/24, 2024/25 and 2025/26, with xG from Understat. They are split in three by the two teams' summed final points, and in three by the home team's final points minus the away team's. Own goals count as goals, but not as shots. The rough-fit values come from the formulas of section 4.8, averaged over the skill pools of each group's matches. In the tables, "real" is the Premier League and "fit" the rough fit.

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

**What fits and what does not.**

- The xG of a shot fits well in mean, standard deviation and skewness.
- The home share of shots fits less well. It moves less with the teams' strength in the model than in the Premier League, because the same red balls also decide the xG, which moves less with strength.
- Shots per match vary more in the Premier League than a fixed tempo urn allows, and goals vary less than in the model.
- The spread of xG over the shots has the wrong shape, even though its moments fit. The model gives ordinary chances up to about 0.2 and big chances above about 0.5, and almost nothing between, where the Premier League has many shots. The inference of chapter 5 would find those shots almost impossible, so this has to be solved or handled before real matches are used.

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
