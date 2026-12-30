# Football Urn Model

A model of football matches, played by drawing red and white balls from urns. A team's skill is the number of red balls in its pool. The model finds out how good the teams are from the shots of real matches and their xG, and gives the probability of a home win, a draw and an away win in the next match.

The book in [`docs/book/`](docs/book/README.md) describes the model, how skill is inferred, the fit to the Premier League and how well the results are predicted. The final test on the season 2025/26 is not made yet.

## How to play

A match is played with urns and red and white balls. Each team fills a match urn from its skill pool, and in each round draws decide whether there is a shot and who takes it. Luck then creates two possible chances, an ordinary and a big one, and a new draw from the match urns decides which of them the team gets. The last ball decides whether it is a goal. The team in the lead gets fewer shots, but more of them are big chances. Section 4.1 of [the book](docs/book/04-model-mechanics.md) gives the rules.

## Predict a match

Install the package with `pip install git+https://github.com/trulsedv/Football-Urn-Model`, or run `uv sync` in a copy of the repository. This example downloads the shots of eleven Premier League seasons, estimates how good the teams are and predicts a match in the next season:

```python
import pandas as pd

from football_urn_model.data import load_seasons
from football_urn_model.league import predict_fixtures, rate_teams

matches, shots = load_seasons(range(2014, 2025))  # 2014/15 to 2024/25
print(rate_teams(matches, shots))

fixtures = pd.DataFrame({"season": [2025], "home_team": ["Arsenal"], "away_team": ["Chelsea"]})
print(predict_fixtures(fixtures, matches, shots))
```

## Code map

The book in `docs/book/` is the only description of the model's maths. The code says where it follows the book: each module below names the part of the book it implements, and docstrings cite section numbers, for example "section 5.4". The check scripts show that the code and the book agree.

| Module | Book | Command |
| --- | --- | --- |
| `simulate.py` | Section 4.1: one match and one season with fixed skill | `uv run simulate` |
| `mechanics.py` | The formulas of chapter 4 and appendix B.1 | – |
| `simulate_league.py` | Made-up teams whose skill changes over time, stored in SQLite | `uv run simulate-league` |
| `app.py` | Section 4.1, played by hand | `uv run streamlit run src/football_urn_model/app.py` |
| `data.py` | Section 8.1: real Premier League matches and shots, from copies of Understat | – |
| `scripts/book.py` | What the scripts share: saving results, and writing tables and figures into the book | – |
| `scripts/chapter4_formulas.py` | Section 4.9 and appendix B.1, formula columns | `uv run python -m scripts.chapter4_formulas` |
| `scripts/chapter4_simulation.py` | Section 4.9 and appendix B.1, simulation columns | `uv run python -m scripts.chapter4_simulation` |
| `scripts/chapter4_premier_league.py` | Appendix B.2 and B.3, the nine groups | `uv run python -m scripts.chapter4_premier_league` |
| `scripts/chapter4_game_state.py` | Appendix B.2, the 27 cells | `uv run python -m scripts.chapter4_game_state` |
| `scripts/chapter4_game_state_figure.py` | The figures of appendix B.2 | `uv run python -m scripts.chapter4_game_state_figure` |
| `scripts/chapter4_skill_levels.py` | Appendix B.3, how many skill levels are needed, from Elo ratings | `uv run python -m scripts.chapter4_skill_levels` |
| `scripts/chapter4_rough_fit.py` | Appendix B.3, the rough fit | `uv run python -m scripts.chapter4_rough_fit` |
| `scripts/chapter4_table.py` | Writes the tables of chapter 4 and appendices B.1 to B.3 into the book | `uv run python -m scripts.chapter4_table` |
| `scripts/chapter4_figure.py` | The figures of section 4.9 and appendix B.3 | `uv run python -m scripts.chapter4_figure` |
| `prediction.py` | Chapter 6 and appendix A.3 | – |
| `fitting.py` | Sections 7.1 to 7.8, the error and the search | – |
| `comparison.py` | Section 7.9, Elo, fixed rates and the comparison | – |
| `inference.py` | Chapter 5 and appendix A.1 to A.2 | – |
| `league.py` | The fitted model of chapter 8, used on real matches | – |
| `scripts/chapter5_check.py` | Section 5.9, the calculation against the simulator, and the evidence of section 5.5 | `uv run python -m scripts.chapter5_check` |
| `scripts/chapter5_tiny_case.py` | Section 5.9, two teams in ten matches | `uv run python -m scripts.chapter5_tiny_case` |
| `scripts/chapter5_season.py` | Sections 5.10 and 5.11, twenty teams in two seasons | `uv run python -m scripts.chapter5_season` |
| `scripts/chapter5_season_average.py` | Section 5.10, the same two seasons played 100 times | `uv run python -m scripts.chapter5_season_average` |
| `scripts/chapter5_signals.py` | Appendix B.5, one team through ten seasons, with `chapter5_points.py` | `uv run python -m scripts.chapter5_signals` |
| `scripts/chapter5_table.py` | Writes the numbers of 5.9 and A.2 and the tables of 5.11 and B.5 into the book | `uv run python -m scripts.chapter5_table` |
| `scripts/chapter5_figure.py` | The figures of chapter 5 and appendix B.5 | `uv run python -m scripts.chapter5_figure` |
| `scripts/chapter6_matchups.py` | Section 6.5, the formulas against simulated matches | `uv run python -m scripts.chapter6_matchups` |
| `scripts/chapter6_calibration.py` | Section 6.6, predictions in simulated leagues | `uv run python -m scripts.chapter6_calibration` |
| `scripts/chapter6_table.py` | The table, the numbers and the figure of chapter 6 | `uv run python -m scripts.chapter6_table` |
| `scripts/chapter7_league.py` | The simulated seasons of appendix B.4 | – |
| `scripts/chapter7_search.py` | Appendix B.4, twenty searches (about 15 minutes) | `uv run python -m scripts.chapter7_search` |
| `scripts/chapter7_precision.py` | Appendix B.4, the standard errors and the rise of the error | `uv run python -m scripts.chapter7_precision` |
| `scripts/chapter7_validation.py` | Appendix B.4, what one season can tell apart | `uv run python -m scripts.chapter7_validation` |
| `scripts/chapter7_table.py` | The tables and figures of appendix B.4 | `uv run python -m scripts.chapter7_table` |
| `scripts/chapter8_data.py` | Section 8.1, the checks of the data | `uv run python -m scripts.chapter8_data` |
| `scripts/chapter8_fit.py` | Section 8.2, the fit to the training seasons (about half an hour) | `uv run python -m scripts.chapter8_fit` |
| `scripts/chapter8_compare.py` | Sections 7.9, 8.2 and 8.4, the choice of λ, Elo and fixed rates | `uv run python -m scripts.chapter8_compare` |
| `scripts/chapter8_premier_league.py` | Section 8.3, and `fitted.json` | `uv run python -m scripts.chapter8_premier_league` |
| `scripts/chapter8_xg_evidence.py` | Section 8.3, whether shots with a higher xG come from better teams | `uv run python -m scripts.chapter8_xg_evidence` |
| `scripts/chapter8_tempo_pool.py` | Appendix B.7, the fitted model with a tempo pool | `uv run python -m scripts.chapter8_tempo_pool` |
| `scripts/chapter8_inference.py` | Appendix B.6, the inference with the fitted parameters | `uv run python -m scripts.chapter8_inference` |
| `scripts/chapter8_table.py` | The tables and the figures of chapter 8 and appendices B.6 and B.7 | `uv run python -m scripts.chapter8_table` |

The scripts write their results to `results/`, and the table and figure scripts only read them. They are listed in the order they have to run. The figures need Chrome or Chromium on the computer; if there is none, `uv run plotly_get_chrome` installs one.

## Running

### Prerequisites

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then install the dependencies:

```bash
uv sync
```

### Run a match

```bash
uv run streamlit run src/football_urn_model/app.py   # play one match by hand in the browser
```

The app plays one match by hand: each press of "Next draw" makes one draw (a number of balls from one urn), the same steps as playing with real urns. Every model parameter and both teams' red balls are adjustable in the sidebar.

### Run a season

```bash
uv run simulate       # simulate one season and print the league table
```

The script simulates the Premier League 2023/24 fixture list once with the rough-fit parameters and prints the league table: each team's red balls, its real final points and its simulated points, followed by the shots and goals per match. The red balls scale linearly with the real final points, from `red_min` to `red_max`. The data is downloaded to `output/` on the first run. The parameters are in `src/football_urn_model/parameters/`.

## Licence

The code is under the [MIT licence](LICENSE), and the book in `docs/book/` is under [CC BY 4.0](docs/book/LICENSE). Both let you use, change and share the work, as long as you name the author, Truls Edvardsen Aarønes.

If you use the idea of the urn model without the code or the text, please credit the author too. [`CITATION.cff`](CITATION.cff) says how to cite it.
