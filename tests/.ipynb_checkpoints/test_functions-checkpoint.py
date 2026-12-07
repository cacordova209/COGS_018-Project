import pandas as pd
from my_module.functions import(
    interactive_movie_picker,
    merge_letterboxd_data,
    standardize_title,
)


def test_interactive_movie_picker(monkeypatch, capsys):
    sample_df = pd.DataFrame({
        "Name": ["Dune"],
        "Year": [2021] ,
        "Date": ["2022-01-11"],
        "Letterboxd URI": ["https://boxd.it"],
    })

    responses = iter(["watched", "1"])
    monkeypatch.setattr("builtins.input", lambda _: next(responses))

    result = interactive_movie_picker({"watched": sample_df})
    assert len(result) == 1
    assert result.iloc[0]["Name"] == "Dune"

def test_standardize_title():
    assert standardize_title("Godfather, The") == "the godfather"
    assert standardize_title("Spider-Man: No Way Home!") == (
        "spiderman no way home"
    )
    assert standardize_title(None) == ""


def test_merge_letterboxd_data():
    wl = pd.DataFrame({
        "Name": ["Dune", "Arrival"],
        "Year": [2021, 2016],
        "Date": ["2022-01-01", "2022-05-01"],
    })
    wd = pd.DataFrame({
        "Name": ["Dune", "Parasite"],
        "Year": [2021, 2019],
        "Date": ["2022-01-11", "2022-06-15"],
    })

    merged = merge_letterboxd_data(wl, wd)
    assert len(merged) == 3
    dune_row = merged[merged["clean_title"] == "dune"].iloc[0]
    assert dune_row["watch_status"] == "Watched from Watchlist"