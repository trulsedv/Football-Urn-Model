# Parameters

Each file holds one set of parameter values, read with `load_parameters()` in `src/football_urn_model/simulate.py`.

| File | What it is | Used by |
| --- | --- | --- |
| `example.json` | Example values, chosen by hand before any fit | Milestones M1A and M1B, `model_settings()` |
| `rough_fit.json` | Matched roughly to three Premier League seasons (appendix B.1) | Written by `scripts/chapter4_rough_fit.py` (milestone M1D) |

The book's symbol for each name (section 4.2):

| Name | Symbol |
| --- | --- |
| `skill_pool_size` | $M_s$ |
| `red_min`, `red_max` | Not model parameters: the red balls of the teams with the fewest and the most final points in a season, with the rest placed between them |
| `match_urn_size` | $M_u$ |
| `home_balls` | $x_H$, at least 1 |
| `rounds` | $n$ |
| `tempo_urn_size` | $M_t$ |
| `tempo_urn_red` | $m_t$ |
| `who_shoots_draws` | $K_s$ |
| `attacker_draws` | $K_a$ |
| `defender_draws` | $K_d$ |
| `big_chance_margin` | $b$ |
| `ordinary_marked_red` | $x_o$ |
| `ordinary_marked_white` | $X_o - x_o$ |
| `big_chance_marked_red` | $x_b$ |
| `big_chance_marked_white` | $X_b - x_b$ |
