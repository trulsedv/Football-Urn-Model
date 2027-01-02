# Appendix C. Symbols

This appendix lists every symbol used in chapters 4 to 8 and appendices A, B and D, with the section where it is defined. Summation indices such as $i$ are left out, and so are symbols used only inside a single formula whose text defines them there.

The symbols follow one pattern. $M$ and $m$ count the balls and the red balls an urn holds, $K$ and $k$ the balls and the red balls a team draws, $X$ the balls in a shot urn, and $w$ with a subscript the white balls in an urn that chances are drawn from. The subscripts $H$ and $A$ mark the home and away team, and $a$ and $d$ the attacking and defending team.

A few letters have more than one meaning, but never in the same section: $d$ is a goal difference in $D_i(d)$ and an accuracy in section 7.9, $D$ alone is an observed match, $\sigma$ is the drift from chapter 5 on and a standard deviation in section 4.7 and appendix B.1, and $w$ without a subscript is a number of white balls in section 4.7, a weight in section 5.5 and a strength in section 7.9.

## Model (chapter 4)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $M_s$, $m_s$ | Balls and red balls in a skill pool; $m_s$ is the team's skill | 4.2 |
| $M_u$ | Balls drawn from the skill pool into a match urn | 4.2 |
| $x_H$ | Extra red balls in the home team's match urn | 4.2 |
| $n$ | Rounds in a match | 4.2 |
| $M_t$, $m_t$ | Balls and red balls in the tempo urn | 4.2 |
| $K_s$ | Balls each team draws to decide who shoots | 4.2 |
| $K_L$ | Balls fewer in that draw for the team in the lead | 4.2 |
| $X$ | Balls in a shot urn | 4.2 |
| $w_o$, $w_b$ | White balls in the ordinary urn and in the big-chance urn | 4.2 |
| $K_T$ | Balls fewer for the defending team if it is behind, when the kind of chance is decided | 4.2 |
| $h(i \mid m, M, K)$ | Probability of $i$ red balls when $K$ are drawn from $M$ balls, $m$ of them red (hypergeometric) | 4.3 |
| $p_s$ | Red share of a skill pool, $m_s / M_s$ | 4.3 |
| $M_H$, $m_H$, $M_A$, $m_A$ | Balls and red balls in the home and the away team's match urn, the home team's extra balls included | 4.3 |
| $p_t$ | Probability of a shot in a round, $m_t / M_t$ | 4.4 |
| $N$ | Shots in a match | 4.4 |
| $K_H$, $K_A$ | Balls the home and the away team draw to decide who shoots | 4.5 |
| $P_s(i, j)$ | Probability that the home team draws $i$ and the away team $j$ red balls to decide who shoots | 4.5 |
| $g$ | Game state: 1 when the home team leads, 0 when the score is level, −1 when the away team leads | 4.5 |
| $q$, $q_g$ | Probability that the home team takes a shot, in game state $g$ | 4.5 |
| $N_H$ | Home shots in a match | 4.5 |
| $S$ | Home share of shots, $N_H / N$ | 4.5 |
| $c$ | Probability that a shot is a big chance | 4.6 |
| $K_a$, $K_d$ | Balls drawn by the attacking and the defending team to decide if the shot is a big chance | 4.2 |
| $K_d'$ | Balls the defending team draws in the game state, $K_d$ or $K_d - K_T$ | 4.6 |
| $M_a$, $m_a$, $M_d$, $m_d$ | Balls and red balls in the attacking and the defending team's match urn | 4.6 |
| $r$ | Red balls drawn before the second white one | 4.7 |
| $P_w(r)$ | Probability of $r$ when the urn has $w$ white balls | 4.7 |
| $\mu_w$, $\sigma_w^2$ | Mean and variance of the xG when the urn has $w$ white balls | 4.7 |
| $\mu_o$, $\sigma_o^2$, $\mu_b$, $\sigma_b^2$ | Mean and variance of the xG of an ordinary and a big chance | 4.7 |
| $\bar{v}_{H,g}$, $\bar{v}_{A,g}$ | Average xG of a home and an away shot in game state $g$ | 4.8 |
| $a_g$, $b_g$ | Probability that the next shot is a home goal, and that it is an away goal, in game state $g$ | 4.8 |
| $D_i(d)$ | Probability that the home team is $d$ goals ahead after $i$ shots | 4.8 |
| $T_g$ | Expected number of shots in game state $g$ | B.1 |
| $\omega_r$ | Weight of part $r$ in an average over the match urns | B.1 |
| $\mu_r$, $\sigma_r^2$, $t_r$ | Mean, variance and third central moment of part $r$ | B.1 |

## Inference (chapter 5)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $D$ | The observed match, its list of shots | 5.1 |
| $g_i$, $t_i$, $v_i$ | Game state, team and xG of shot $i$ | 5.1 |
| $j$, $k$ | Red balls drawn into the home and the away team's match urn, without the home team's extra balls | 5.2 |
| $c_H$, $c_A$ | Probability that a home and an away shot is a big chance, given the match urns and the game state | 5.2 |
| $P^o(v)$, $P^b(v)$ | Probability of an xG for an ordinary and a big chance | 5.2 |
| $\ell_H(v \mid g, j, k)$, $\ell_A(v \mid g, j, k)$ | Probability that a shot in game state $g$ is taken by the home or the away team and has xG $v$ | 5.2 |
| $L(D \mid j, k)$ | Likelihood of the match given the match urns | 5.3 |
| $L(D \mid m_{s,H}, m_{s,A})$ | Likelihood of the match given the skill pools | 5.4 |
| $u$, $w$ | The nearest lower xG value of the model, and its weight when a real xG is shared | 5.5 |
| $\rho(v)$ | How many times more probable an xG is for a big chance than for an ordinary one | 5.5 |
| $\pi_H$, $\pi_A$ | Belief about the home and the away team's skill before the match | 5.6 |
| $\pi_H'$, $\pi_A'$ | The same after the match | 5.6 |
| $s$, $s_H$, $s_A$ | Red balls in a skill pool, as a value of the belief | 5.6 |
| $G(s \mid s')$ | Drift: probability of moving from $s'$ to $s$ red balls between matches | 5.7 |
| $\sigma$ | Drift spread, as a share of the skill pool | 5.7 |

## Prediction (chapter 6)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $\omega_H(j)$, $\omega_A(k)$ | Probability of a match urn before the match | 6.1 |
| $\omega(j, k)$ | Probability of a pair of match urns before the match | 6.1 |
| $C_i(d, y)$ | Probability that after $i$ shots the home team is $d$ goals ahead and has taken $y$ shots | 6.2 |
| $N_A$ | Away shots in a match | 6.2 |
| $P_H(v \mid g)$, $P_A(v \mid g)$ | Predicted probability that a home or away shot in game state $g$ has xG $v$ | 6.3 |

## Fitting method (chapter 7)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $e_b$ | Edge number $b$ on the scale for xG | 7.3 |
| $F_b$, $O_b$ | Predicted probability that a value is at most $e_b$, and 1 or 0 for whether it was | 7.4 |
| $\lambda$ | Weight of the xG in the error | 7.5 |
| $E$ | Error of the fit | 7.5 |
| $\mu_1$, $\tau_1$ | Mean and standard deviation of the starting belief, teams of the first season | 7.6 |
| $\mu_2$, $\tau_2$ | The same for teams that are promoted later | 7.6 |
| $r_k$ | Gap between prediction and observation | 7.8 |
| $J_{ki}$ | Change of gap $k$ per step of parameter $i$ | 7.8 |
| $\delta_i$ | Number of steps that parameter $i$ is moved | 7.8 |
| $\kappa$ | Caution of the search | 7.8 |
| $R_H$, $R_A$, $a$ | Elo ratings of the home and the away team, and the home advantage | 7.9 |
| $w$, $\nu$ | Strength of the home team in Elo, and the weight of a draw | 7.9 |
| $K_E$ | How much an Elo rating can change after a match | 7.9 |
| $\Delta$ | Difference between the log scores of two models in a match | 7.9 |
| $s_\Delta$, $R$, $d$ | Standard deviation of $\Delta$, number of matches, and accuracy of the mean | 7.9 |

## Computation (appendix A)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $W$ | Hypergeometric probabilities, $W_{sj} = h(j \mid s, M_s, M_u)$ | A.1 |
| $\Lambda$ | Likelihood of the match for every pair of match urns, $\Lambda_{jk} = L(D \mid j, k)$ | A.2 |
| $Q$ | One number per pair of match urns, for a prediction | A.3 |

## Inference from goals (appendix D)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $g_i$, $t_i$ | Game state and team of goal $i$ | D.2 |
| $n_g$ | Rounds without a goal in game state $g$ | D.2 |
| $U_i(y, z)$ | Probability that the score is $y$–$z$ after $i$ shots | D.3 |

## Names in the code

The parameters are stored in `src/football_urn_model/parameters/`: `example.json` has the example values of chapter 4, and `fitted.json` has the fitted values of chapter 8. The code uses these names for them.

| Symbol | Name in the code |
| ---------- | ------------------------------------ |
| $M_s$ | `skill_pool_size` |
| $M_u$ | `match_urn_size` |
| $x_H$ | `home_balls` |
| $n$ | `rounds` |
| $M_t$, $m_t$ | `tempo_urn_size`, `tempo_urn_red` |
| $K_s$, $K_L$ | `who_shoots_draws`, `lead_fewer_draws` |
| $X$ | `shot_urn_size` |
| $w_o$, $w_b$ | `ordinary_urn_white`, `big_chance_urn_white` |
| $K_a$, $K_d$, $K_T$ | `attacker_draws`, `defender_draws`, `lead_fewer_defender_draws` |
| $\sigma$ | `drift`, in hundred-thousandths |
| $\mu_1$, $\tau_1$ | `first_mean`, `first_sd` |
| $\mu_2$, $\tau_2$ | `promoted_mean`, `promoted_sd` |
