# Parameters

Each file holds one set of parameter values, read with `load_parameters()` in `src/football_urn_model/simulate.py`.

| File | What it is | Used by |
| --- | --- | --- |
| `example.json` | Example values, chosen by hand before any fit | Chapter 4 and the app |
| `rough_fit.json` | Matched roughly to the training seasons, 2014/15 to 2023/24 (appendix B.3) | Written by `scripts/chapter4_rough_fit.py` |
| `fitted.json` | Fitted to the training seasons (section 8.2) | Written by `scripts/chapter8_premier_league.py` |

The book's symbol for each name (section 4.2):

| Name | Symbol |
| --- | --- |
| `skill_pool_size` | $M_s$ |
| `red_min`, `red_max` | Not model parameters: the red balls of the teams with the fewest and the most final points in a season, with the rest placed between them |
| `match_urn_size` | $M_u$ |
| `home_balls` | $x_H$ |
| `rounds` | $n$ |
| `tempo_urn_size` | $M_t$ |
| `tempo_urn_red` | $m_t$ |
| `who_shoots_draws` | $K_s$ |
| `lead_fewer_draws` | $K_L$ |
| `chance_urn_size` | $M_c$ |
| `chance_urn_red` | $m_c$ |
| `lead_extra_red` | $x_L$ |
| `attacker_draws` | $K_a$ |
| `defender_draws` | $K_d$ |
| `ordinary_urn_size` | $X_o$ |
| `ordinary_urn_red` | $x_o$ |
| `big_chance_urn_size` | $X_b$ |
| `big_chance_urn_red` | $x_b$ |
| `drift` | $\sigma$, in hundred-thousandths |
| `first_mean`, `first_sd` | $\mu_1$, $\tau_1$ |
| `promoted_mean`, `promoted_sd` | $\mu_2$, $\tau_2$ |
