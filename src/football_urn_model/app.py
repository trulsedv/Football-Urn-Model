"""Play one match by hand: one button press per draw, one table row per round, every model parameter adjustable."""

import numpy as np
import pandas as pd
import streamlit as st

from football_urn_model.simulate import load_parameters, play_match


def main() -> None:
    """Show the match so far, and buttons that make the next draws."""
    st.set_page_config(page_title="Football Urn Model", layout="wide")
    st.title("Play a match")
    settings, home_red_balls, away_red_balls, seed = sidebar_settings()

    state = st.session_state
    # A new match gets the next seed; the button's callback runs before the sidebar reads the seed.
    if st.button("New match", on_click=lambda: state.update(seed=state["seed"] + 1)) or "steps" not in state:
        rng = np.random.default_rng(seed)
        state["steps"] = play_match(home_red_balls, away_red_balls, settings, rng)
        state.update({"urns": {}, "rows": [], "score": {True: 0, False: 0}, "is_over": False})
        state["rounds"] = settings["rounds"]

    columns = st.columns([1, 1, 1, 5])
    if columns[0].button("Next draw", type="primary", disabled=state["is_over"]):
        advance(0)
    if columns[1].button("Next round", disabled=state["is_over"]):
        advance(1)
    if columns[2].button("Next 5 rounds", disabled=state["is_over"]):
        advance(5)

    score = state["score"]
    played = len(state["rows"])
    full_time = " · full time" if state["is_over"] else ""
    st.header(f"Home {score[True]} - {score[False]} Away (round {played} of {state['rounds']}{full_time})")
    for is_home, (size, red, extra) in state["urns"].items():
        from_box = f", plus {extra} red from the box" if extra else ""
        st.write(f"{'Home' if is_home else 'Away'} match urn: {red} red of {size} from the skill pool{from_box}")
    show_rounds(state["rows"])


def sidebar_settings() -> tuple[dict[str, int], int, int, int]:
    """Show an input for every model parameter, starting from the example values.

    Returns
    -------
    tuple
        The model parameters, the home and away team's red balls in the skill pool, and the random seed.

    """
    st.sidebar.caption("Changes apply from the next New match.")
    st.sidebar.header("Teams")
    home_red_balls = st.sidebar.number_input("home red balls in skill pool", min_value=0, value=20)
    away_red_balls = st.sidebar.number_input("away red balls in skill pool", min_value=0, value=15)
    st.session_state.setdefault("seed", 1)
    seed = st.sidebar.number_input("random seed", min_value=0, key="seed")
    st.sidebar.header("Model parameters")
    settings = {
        name: int(st.sidebar.number_input(name, min_value=0, value=value))
        for name, value in load_parameters("example").items()
        if name not in {"red_min", "red_max"}  # only used to give a whole league starting red balls
    }
    return settings, int(home_red_balls), int(away_red_balls), int(seed)


def advance(rounds: int) -> None:
    """Make the next draw, or keep drawing until some more rounds have ended.

    Parameters
    ----------
    rounds : int
        The rounds to play. With 0, only the next draw is made.

    """
    state = st.session_state
    rounds_ended = 0
    while True:
        step = next(state["steps"], None)
        if step is None:
            state["is_over"] = True
            return
        record(step)
        # A round ends with a white ball from the tempo urn, or with the draw from the shot urn.
        is_round_over = step[0] == "goal" or (step[0] == "tempo" and not step[2])
        state["is_over"] = is_round_over and len(state["rows"]) == state["rounds"]
        rounds_ended += is_round_over
        if state["is_over"] or rounds_ended >= rounds:
            return


def record(step: tuple) -> None:
    """Write one step of `play_match` into the match: the match urns, or a cell of the current round's row.

    Parameters
    ----------
    step : tuple
        The step's name, then what was drawn.

    """
    state = st.session_state
    name, *values = step
    row = state["rows"][-1] if state["rows"] else {}
    if name == "match urn":
        state["urns"][values[0]] = values[1:]
    elif name == "tempo":
        state["rows"].append(
            {
                "shot": balls(values[1], 1),
                "shooter": {True: "", False: ""},
                "shot urns": {True: "", False: ""},
                "chosen by": {True: "", False: ""},
                "xg": "",
                "goal": "",
            },
        )
    elif name == "who shoots":
        is_home, draws, red = values
        # ↺: the draw before was a tie, so all balls went back and both teams draw again.
        row["shooter"][is_home] += f"{' ↺ ' if row['shooter'][is_home] else ''}{balls(red, draws)}"
    elif name == "shot urn":
        is_big_chance, red_drawn, shot_urn_red = values
        # The draw ends with the second white ball; the red ones are written first.
        row["shot urns"][is_big_chance] = f"{balls(red_drawn, red_drawn + 2)} → {shot_urn_red} red"
    elif name == "attack":
        is_home, draws, red = values
        row["chosen by"][is_home] = balls(red, draws)
    elif name == "defence":
        is_home, draws, red, is_big_chance = values
        row["chosen by"][is_home] = f"{balls(red, draws)} → {'big' if is_big_chance else 'ordinary'}"
    elif name == "goal":
        _, is_home, _, xg, is_goal = values
        row["xg"] = f"{xg:.2f}"
        row["goal"] = "GOAL" if is_goal else "-"
        state["score"][is_home] += is_goal


def show_rounds(rows: list[dict]) -> None:
    """Show one row per round, newest first, with the home team's balls above the away team's.

    Parameters
    ----------
    rows : list
        The rounds so far, as `record` wrote them.

    """
    table = pd.DataFrame(
        {
            "Round": range(1, len(rows) + 1),
            "Shot": [row["shot"] for row in rows],
            "Who shoots": [both_teams(row["shooter"]) for row in rows],
            "Two shot urns": [both_shot_urns(row["shot urns"]) for row in rows],
            "Which one": [both_teams(row["chosen by"]) for row in rows],
            "xG": [row["xg"] for row in rows],
            "Goal": [row["goal"] for row in rows],
        },
    ).iloc[::-1]
    st.markdown(table.to_html(index=False, escape=False), unsafe_allow_html=True)


def balls(red: int, total: int) -> str:
    """Write drawn balls as letters, red first: two red of three is RRW, with R in red.

    Parameters
    ----------
    red : int
        Red balls drawn.
    total : int
        Balls drawn.

    Returns
    -------
    str
        HTML for the balls.

    """
    red_balls = f'<span style="color: #d62728">{"R" * red}</span>'
    return f'<span style="font-family: monospace">{red_balls}{"W" * (total - red)}</span>'


def both_shot_urns(cell: dict[bool, str]) -> str:
    """Put the ordinary chance's shot urn above the big chance's, or nothing if there is no shot.

    Parameters
    ----------
    cell : dict
        Whether it is the big chance's, to its balls as HTML.

    Returns
    -------
    str
        HTML for one table cell.

    """
    return f"Ordinary: {cell[False]}<br>Big: {cell[True]}" if cell[True] or cell[False] else ""


def both_teams(cell: dict[bool, str]) -> str:
    """Put the home team's balls above the away team's, or nothing if neither team drew.

    Parameters
    ----------
    cell : dict
        Whether it is the home team's, to the balls as HTML.

    Returns
    -------
    str
        HTML for one table cell.

    """
    return f"<i>H</i> {cell[True]}<br><i>A</i> {cell[False]}" if cell[True] or cell[False] else ""


if __name__ == "__main__":
    main()
