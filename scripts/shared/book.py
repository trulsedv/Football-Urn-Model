"""What the scripts share: saving results, and putting tables and figures into the book."""

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go


def save_results(results: pd.DataFrame, name: str, chapter: int) -> None:
    """Write one of a chapter's result files.

    Parameters
    ----------
    results : pd.DataFrame
        The results.
    name : str
        The file's name in the chapter's folder in results, without .csv.
    chapter : int
        The chapter.

    """
    folder = Path(f"results/chapter{chapter}")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.csv"
    results.to_csv(path, index=False, float_format="%.10g")
    print(f"Wrote {path}")


def markdown_table(title: str, header: list[str], rows: list[list[str]]) -> str:
    """Format a table as Markdown, with its title above it.

    Parameters
    ----------
    title : str
        The title.
    header : list
        The name of each column.
    rows : list
        The cells of each row.

    Returns
    -------
    str
        The title and the table.

    """
    is_number = [cell.replace(".", "").lstrip("-").isdigit() for cell in rows[0]]
    alignment = ["---:" if number else "---" for number in is_number]
    lines = [header, alignment, *rows]
    table = "\n".join("| " + " | ".join(line) + " |" for line in lines)
    return f"**{title}**\n\n{table}"


def write_between_markers(parts: list[str], chapter: str, marker: str) -> None:
    """Replace the text between a chapter's two markers.

    Parameters
    ----------
    parts : list
        The tables and sentences to write, with a blank line between them.
    chapter : str
        The path of the chapter.
    marker : str
        The name in the chapter's start and end markers.

    """
    path = Path(chapter)
    text = path.read_text(encoding="utf-8")
    start, end = f"<!-- {marker} start -->", f"<!-- {marker} end -->"
    before = text.split(start)[0]
    after = text.split(end)[1]
    tables = "\n\n".join(parts)
    path.write_text(f"{before}{start}\n{tables}\n{end}{after}", encoding="utf-8")
    print(f"Wrote {chapter}")


def save_figure(figure: go.Figure, name: str, height: int) -> None:
    """Set the style and save the figure.

    Parameters
    ----------
    figure : go.Figure
        The finished panels.
    name : str
        The file's name in docs/book/figures, without .png.
    height : int
        The height in pixels.

    """
    figure.update_xaxes(showgrid=False, zeroline=False)
    figure.update_yaxes(gridcolor="#e8e8e8", zeroline=False)
    figure.update_layout(
        template="plotly_white",
        font={"family": "Arial, sans-serif", "size": 14, "color": "#191919"},
        legend={"orientation": "h", "x": 0, "y": 1 + 60 / height, "yanchor": "bottom", "font_size": 15},
        margin={"l": 80, "r": 20, "t": 130, "b": 70},
    )
    path = Path("docs/book/figures") / f"{name}.png"
    figure.write_image(path, width=1300, height=height)
    print(f"Wrote {path}")


def add_band(figure: go.Figure, estimates: pd.DataFrame, color: str, place: tuple[int, int], name: str) -> None:
    """Fill the area between the low and the high end of the 80% interval.

    Parameters
    ----------
    figure : go.Figure
        The figure to draw in.
    estimates : pd.DataFrame
        One team's estimates, in the order of the matches.
    color : str
        The colour of the area.
    place : tuple
        The panel's row and column.
    name : str
        The name in the legend. An empty name is left out of it.

    """
    backwards = estimates[::-1]
    band = go.Scatter(
        x=pd.concat([estimates["matches"], backwards["matches"]]),
        y=pd.concat([estimates["high"], backwards["low"]]),
        fill="toself",
        fillcolor=color,
        opacity=0.7,
        line_width=0,
        mode="lines",
        name=name,
        showlegend=bool(name),
    )
    figure.add_trace(band, *place)
