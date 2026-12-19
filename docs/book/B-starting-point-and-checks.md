# Appendix B. Starting point and checks on simulated data

> **Draft, not verified.** The claims in this chapter are not yet backed by figures or tables from the code. See the
> status table in [README.md](README.md).

This appendix holds the work that supports the fit without being part of it: the rough fit that gives the starting
point, and two checks on simulated data. Simulated matches come from the model itself, so they cannot fit it to real
football. They can show what the method recovers when the model is right by construction.

Section B.1 is written. For B.2 and B.3 only the plan is given, and the to-dos are in `docs/book/README.md`.

## B.1 The rough fit

The rough fit is the starting point of the search of section 7.8, and its values generate the simulated data of B.2. It chooses the parameters so that the formulas of section 4.8 come close to the mean, variance and skewness of three Premier League seasons. Each team's final points stand in for its skill: the lowest and the highest team of a season get a fixed number of red balls, and the others are placed between them in proportion to their points.

**Fixed by design.**

- The skill pool has $M_s = 500$ balls. The fitted teams differ by only about 6% of the skill pool, so a pool of 100 balls would give them about 6 skill levels. With 500 balls there are about 30.
- The shot urn always holds 100 balls before any are cancelled: $X_o + K_a = X_b + K_a = 100$. One red ball is then 0.01 xG. With $x_o = 1$, and $x_b$ at most one above the highest ordinary xG in hundredths, the urns can give every two-decimal xG within their range.
- The rounds are $n = 100$, and $K_s = 6$. In trials, a larger $K_s$ fitted about as well, but needed a larger match urn and gave fewer skill levels.

**Fitted.** The tempo urn is set directly from the mean number of shots. The other parameters are changed a few balls at a time, for as long as the error falls. The error adds up the squared gaps between the model and the Premier League in the home share of shots and the xG of a shot, each gap measured in the real value's standard errors. The standard errors show how much the real values would vary with another set of matches, so uncertain values count less.

**Goals are not fitted.** Understat's xG adds up to more than the goals scored in all three seasons, so the model cannot match both. The fit follows the xG, since the inference of chapter 5 reads Understat's xG.

<!-- table B.1 start -->
**Rough-fit parameter values**

| Parameter | Value |
| --- | --- |
| $M_s$ | 500 |
| $M_u$ | 125 |
| $x_H$ | 2 |
| $n$ | 100 |
| $M_t$ | 100 |
| $m_t$ | 26 |
| $K_s$ | 6 |
| $b$ | 3 |
| $K_a$ | 48 |
| $K_d$ | 27 |
| $X_o$ | 52 |
| $x_o$ | 1 |
| $X_b$ | 52 |
| $x_b$ | 50 |
| $m_s$ of each season's lowest and highest team | 97 and 126 |

**Typical gap between the rough fit and the Premier League, in standard errors**

| Quantity | Mean | Variance | Skewness |
| --- | --- | --- | --- |
| Shots in a match, N | 1.0 | 3.6 | 1.7 |
| Home share of shots, S | 3.8 | 1.8 | 1.4 |
| xG of a home shot | 2.2 | 0.9 | 1.5 |
| xG of an away shot | 1.7 | 1.3 | 1.4 |
| Home goals | 2.7 | 6.6 | 3.1 |
| Away goals | 2.2 | 4.9 | 2.2 |

**Share of shots by xG**

| xG | Premier League | Rough fit |
| --- | --- | --- |
| 0.00 to 0.04 | 37.4% | 28.4% |
| 0.05 to 0.09 | 32.8% | 42.1% |
| 0.10 to 0.14 | 11.5% | 17.0% |
| 0.15 to 0.19 | 1.3% | 1.4% |
| 0.20 to 0.29 | 2.3% | 0.0% |
| 0.30 to 0.39 | 4.9% | 0.0% |
| 0.40 to 0.49 | 3.8% | 0.0% |
| 0.50 to 0.59 | 2.6% | 5.8% |
| 0.60 to 0.69 | 1.4% | 5.2% |
| 0.70 to 1.00 | 1.9% | 0.0% |

The shot urns can give xG from 0.01 to 0.98, with 0 two-decimal values missing in between. But 12.3% of the real shots have an xG that the model gives to fewer than one shot in a million.
<!-- table B.1 end -->

**What fits and what does not.** The full comparison is in section 4.8.

- The xG of a shot fits well in mean, variance and skewness.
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
