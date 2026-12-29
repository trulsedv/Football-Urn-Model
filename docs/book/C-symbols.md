# Appendix C. Symbols

> **Draft.** The symbols of chapter 4 and appendix B are up to date. The others follow with their chapters. See the status table in [README.md](README.md).

This appendix lists every symbol used in chapters 4 to 7 and appendices A and B, with the section where it is defined. Summation indices such as $i$ and $r$ are left out, and so are symbols used only inside a single formula whose text defines them there.

The symbols follow one pattern. $M$ and $m$ count the balls and the red balls an urn holds, $K$ and $k$ the balls and the red balls a team draws, and $X$ and $x$ the balls in a shot urn and the red balls it begins with. The subscripts $H$ and $A$ mark the home and away team, and $a$ and $d$ the attacking and defending team.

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
| $M_c$, $m_c$ | Balls and red balls in the chance urn | 4.2 |
| $x_L$ | Extra red balls in the chance urn when the shooting team leads | 4.2 |
| $X_o$, $x_o$ | Balls in the shot urn of an ordinary chance, and the red balls it begins with | 4.2 |
| $X_b$, $x_b$ | Balls in the shot urn of a big chance, and the red balls it begins with | 4.2 |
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
| $K_a$, $k_a$ | Balls drawn by the attacking team, and red balls among them | 4.2, 4.7 |
| $K_d$, $k_d$ | Balls drawn by the defending team, and red balls among them | 4.2, 4.7 |
| $X$, $x$ | Balls and first red balls in the shot urn, for whichever kind of chance the shot is | 4.7 |
| $g(k_a, k_d)$ | xG of a shot given the attack and defence draws | 4.7 |
| $M_a$, $m_a$, $M_d$, $m_d$ | Balls and red balls in the attacking and the defending team's match urn | 4.7 |
| $P(i, j)$ | Probability of the attack and defence draws $k_a = i$, $k_d = j$ | 4.7 |
| $\mu$, $\sigma^2$ | Average xG of one kind of chance before the balls are drawn, and its variance | 4.7 |
| $\mu_o$, $\mu_b$ | Average xG of an ordinary and a big chance | 4.7 |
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
| $P_H^o$, $P_H^b$, $P_A^o$, $P_A^b$ | Probability of an xG value for a home or away ordinary or big chance, given the match urns | 5.2 |
| $\ell_H(v \mid g, j, k)$, $\ell_A(v \mid g, j, k)$ | Probability that a shot in game state $g$ is taken by the home or the away team and has xG $v$ | 5.2 |
| $L(D \mid j, k)$ | Likelihood of the match given the match urns | 5.3 |
| $L(D \mid m_{s,H}, m_{s,A})$ | Likelihood of the match given the skill pools | 5.4 |
| $u$, $w$ | The nearest lower xG value of one kind of chance, and its weight when a real xG is shared | 5.5 |
| $u_b$ | Lowest xG of a big chance, $x_b / X_b$ | 5.5 |
| $\pi_H$, $\pi_A$ | Belief about the home and the away team's skill before the match | 5.6 |
| $\pi_H'$, $\pi_A'$ | The same after the match | 5.6 |
| $s$, $s_H$, $s_A$ | Red balls in a skill pool, as a value of the belief | 5.6 |
| $G(s \mid s')$ | Drift: probability of moving from $s'$ to $s$ red balls between matches | 5.7 |
| $\sigma$ | Drift spread, as a share of the skill pool | 5.7 |

## Prediction (chapter 6)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $\omega_H(j)$, $\omega_A(k)$ | Probability of a match urn before the match | 6.1 |
| $\omega(j, k)$ | Probability of a pair of match urns, with the all-red pair left out | 6.1 |
| $P_H(v)$, $P_A(v)$ | Predicted xG distribution of one home or away shot | 6.3 |
| $\gamma_H$, $\gamma_A$ | Probability of a home or an away goal in one round, given the match urns | 6.4 |
| $g$, $h$ | Goals of the home and the away team, as values | 6.4 |

## Fitting method (chapter 7)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $B$ | Number of bins | 7.4 |
| $P_b$, $F_b$ | Predicted probability of bin $b$, and of bin $b$ or lower | 7.4 |
| $O_b$ | 1 if the observation is in bin $b$ or lower, else 0 | 7.4 |
| $o$ | Bin of the observation | 7.4 |
| $\mathrm{RPS}$ | Ranked probability score | 7.4 |
| $E_\text{match}$ | Error of one match | 7.5 |
| $\lambda$ | Weight of the xG scores against the shot-count scores; a hyperparameter | 7.5 |
| $\mu$ | Mean shot count, $n p_t$ | 7.7 |

## Computation (appendix A)

| Symbol | Meaning | Section |
| ---------- | ------------------------------------ | ------ |
| $W$ | Hypergeometric probabilities, $W_{sj} = P(m_u = j \mid m_s = s)$ | A.1 |
| $\Lambda$ | Likelihood of the match for every pair of match urns, $\Lambda_{jk} = L(D \mid j, k)$ | A.2 |
| $L$ | Likelihood of the match for every pair of skill pools | A.2 |
| $Q$ | One number per pair of match urns, for a prediction | A.3 |
| $I'$ | Matrix of ones, zero in the all-red cell | A.3 |
