"""Run all the scripts in order. Afterwards, `git diff` shows whether any number, table or figure has changed.

Takes one to two hours. Saving the figures needs Chrome or Chromium on the computer:

    uv run python -m scripts.run_all
"""

import os
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

from scripts import (
    check_data,
    check_fit,
    check_formulas,
    check_inference,
    check_leagues,
    check_one_season,
    check_predictions,
    fit,
    game_state,
    premier_league,
    result_distribution,
    show_signals,
    team_skill,
    validation,
    xg_evidence,
    xg_histograms,
)


def main() -> None:
    """Run the scripts one at a time, since each of them uses several processor cores."""
    of_real_data = [check_data, game_state, fit, validation, premier_league, xg_evidence, xg_histograms]
    of_simulated_data = [
        result_distribution,
        check_inference,
        check_leagues,
        check_predictions,
        show_signals,
        check_fit,
        check_one_season,
    ]
    scripts = [check_formulas, *of_real_data, *of_simulated_data, team_skill]  # the last uses a result of show_signals

    # The scripts start many processes, and these get in each other's way if each of them uses several threads. NumPy
    # reads this setting when it starts, so every script runs in a new process.
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("spawn"), max_tasks_per_child=1) as pool:
        for script in scripts:
            print(f"== {script.__name__}", flush=True)
            pool.submit(script.main).result()


if __name__ == "__main__":
    main()
