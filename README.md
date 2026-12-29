# Football Urn Model

**This project is a work in progress.**

A probabilistic "urn" model of football matches. Each team's skill is a number of red balls in a pool; drawing red balls will create shots with xG and goals. This project designs and calibrates the model so that simulated seasons look like real Premier League seasons.

The book in [`docs/book/`](docs/book/README.md) describes the model, the inference and the fit to real data.

## How to play

A match is played with urns and red and white balls. Each team fills a match urn from its skill pool, and in each round draws decide whether there is a shot, who takes it, whether it is a big chance, how good it is and whether it is a goal. The team in the lead draws a few balls fewer when the teams decide who shoots, and gets more big chances when it does shoot. Section 4.1 of [the book](docs/book/04-model-mechanics.md) gives the rules.

## Code map

The book in `docs/book/` is the only description of the model's maths. The code says where it follows the book: each
module below names the part of the book it implements, and docstrings cite section numbers, for example "section
5.4". The check scripts show that the code and the book agree.

| Module | Book | Command |
| --- | --- | --- |
| `simulate.py` | Section 4.1: one match and one season with fixed skill | `uv run simulate` |
| `mechanics.py` | The formulas of chapter 4 and appendix B.1 | – |
| `simulate_league.py` | Made-up teams whose skill changes over time, stored in SQLite | `uv run simulate-league` |
| `app.py` | Section 4.1, played by hand | `uv run streamlit run src/football_urn_model/app.py` |
| `data.py` | Real Premier League matches and shots, from a copy of Understat | – |
| `scripts/chapter4_formulas.py` | Section 4.9 and appendix B.1, formula columns | `uv run python -m scripts.chapter4_formulas` |
| `scripts/chapter4_simulation.py` | Section 4.9 and appendix B.1, simulation columns | `uv run python -m scripts.chapter4_simulation` |
| `scripts/chapter4_premier_league.py` | Appendix B.2 and B.3, the nine groups | `uv run python -m scripts.chapter4_premier_league` |
| `scripts/chapter4_game_state.py` | Appendix B.2, the 27 cells | `uv run python -m scripts.chapter4_game_state` |
| `scripts/chapter4_game_state_figure.py` | The figures of appendix B.2 | `uv run python -m scripts.chapter4_game_state_figure` |
| `scripts/chapter4_skill_levels.py` | Appendix B.3, how many skill levels are needed, from Elo ratings | `uv run python -m scripts.chapter4_skill_levels` |
| `scripts/chapter4_rough_fit.py` | Appendix B.3, the rough fit | `uv run python -m scripts.chapter4_rough_fit` |
| `scripts/chapter4_table.py` | Writes the tables of chapter 4 and appendices B.1 to B.3 into the book | `uv run python -m scripts.chapter4_table` |
| `scripts/chapter4_figure.py` | The figures of section 4.9 and appendix B.3 | `uv run python -m scripts.chapter4_figure` |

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

The app plays one match by hand: each press of "Next draw" makes one draw (a number of balls from one urn), the
same steps as playing with real urns. Every model parameter and both teams' red balls are adjustable in the sidebar.

### Run a season

```bash
uv run simulate       # simulate one season and print the league table
```

The script simulates the Premier League 2023/24 fixture list once with the rough-fit parameters and prints the league table: each team's red balls, its real final points and its simulated points, followed by the shots and goals per match. The red balls scale linearly with the real final points, from `red_min` to `red_max`. The data is downloaded to `output/` on the first run. The parameters are in `parameters/`.
