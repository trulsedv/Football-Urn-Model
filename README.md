# Football Urn Model

A model of football matches, played by drawing red and white balls from urns. A team's skill is the number of red balls in its pool. The model finds out how good the teams are from the shots of real matches and their xG, and gives the probability of a home win, a draw and an away win in the next match.

The book in [`docs/book/`](docs/book/README.md) describes the model, how skill is inferred, the fit to the Premier League and how well the results are predicted. The final test on the season 2025/26 is not made yet.

## How to play

A match is played with urns and red and white balls. Each team fills a match urn from its skill pool, and in each round draws decide whether there is a shot and who takes it. A new draw from the match urns decides whether it is an ordinary or a big chance, and luck then decides how good the chance is. The last ball decides whether it is a goal. The team in the lead gets fewer shots, but more of them are big chances. Section 4.1 of [the book](docs/book/04-model-mechanics.md) gives the rules.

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

## Reading guide

The book is the only description of the model's maths, and the code says where it follows the book. Each chapter is best read with the code that implements it:

| Book | Code in `src/football_urn_model/` |
| --- | --- |
| Chapters 1 to 3: the idea | – |
| Chapter 4: the rules and their formulas | `simulate.py`, `mechanics.py` |
| Chapter 5 and appendix A: inference | `inference.py` |
| Chapter 6: prediction | `prediction.py` |
| Chapter 7: fitting method | `fitting.py`, `comparison.py` |
| Chapters 8 and 9 and appendix B: real data and checks | `data.py`, `league.py` |

The folders follow the work from data to book:

- `data/` holds the downloaded shots. It is made on the first run and is not in git.
- `src/football_urn_model/` is the model, and the only part that is installed.
- `scripts/` holds the programs that test the model and fit it to the data. Each is named by what it does, and its first line says which section of the book it belongs to. What they share is in `scripts/shared/`.
- `examples/` holds small programs to run or step through with a debugger while reading the code: `simulate.py` for chapter 4, `infer.py` for chapter 5 and `tables.py` for the lookup tables of appendix A.1.
- `results/` holds the numbers that the scripts compute, by chapter. The scripts also write the tables and figures into the book.

## Running

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), and then the dependencies with `uv sync`.

```bash
uv run streamlit run src/football_urn_model/app.py   # play one match by hand in the browser
uv run python -m scripts.check_formulas              # run one script
uv run python -m scripts.run_all                     # run all of them, which takes one to two hours
```

In the app, each press of "Next draw" makes one draw from an urn, as when playing with real urns. All the parameters and both teams' red balls can be changed.

After a run of all the scripts, `git diff` shows whether any number, table or figure has changed. The figures need Chrome or Chromium on the computer. If there is none, `uv run plotly_get_chrome` installs one.

## Licence

The code is under the [MIT licence](LICENSE), and the book in `docs/book/` is under [CC BY 4.0](docs/book/LICENSE). Both let you use, change and share the work, as long as you name the author, Truls Edvardsen Aarønes.

If you use the idea of the urn model without the code or the text, please credit the author too. [`CITATION.cff`](CITATION.cff) says how to cite it.
