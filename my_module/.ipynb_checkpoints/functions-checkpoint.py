import pandas as pd 
import re

def get_random_movies(df, count=1):
    """Selects a random number of movies from either my watched, watchlist or liked datasets.
 Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing movie details from letterboxd.
    count : int, optional
        Number of random movies to return (default is 1).
    if count < 1:
        raise ValueError("Number of films must be at least 1.")

    sample_size = min(count, len(df))
    return df.sample(n=sample_size)
 Returns
    -------
    pd.DataFrame
        DataFrame containing randomly selected movie rows.
    """
    if count < 1:
        raise ValueError("Number of films must be at least 1.")

    # Prevents sampling more rows than actual rows in the DataFrame
    sample_size = min(count, len(df))
    return df.sample(n=sample_size)


def interactive_movie_picker(datasets):
    """Prompts the user to pick either dataset and display random amount of movies.

    Parameters
    ----------
    datasets : dict of {str: pandas.DataFrame}
        Dictionary mapping dataset names (e.g., 'watched', 'liked',
        'watchlist') to their corresponding DataFrames.

    Returns
    -------
    pd.DataFrame or None
        DataFrame of randomly selected movies, or None if input is invalid.
    """

    options = "/".join(datasets.keys())
    choice = input(f"Choose a list ({options}): ").strip().lower() 
    
    # Validates that the chosen list exists as an option 
    if choice not in datasets:
        print(f"Invalid Answer, Enter one of: {options}.")
        return 

    num_pick = input("how many movies would you like").strip()
    try:
        count = int(num_pick)
        picks = get_random_movies(datasets[choice], count=count)
    except ValueError:
        print("Please enter a valid whole number greater than 0.")
        return
       
        print(f"\n--- {len(picks)} Random Picks from '{choice}' ---", flush=True)
    return picks


def standardize_title(title):
    """Normalize a movie title for consistent DataFrame merging.

    Converts text to lowercase, moves trailing articles (e.g., ', The')
    to the front, and strips punctuation and extra whitespace.

    Parameters
    ----------
    title : str
        Raw movie title string.

    Returns
    -------
    str
        Cleaned, lowercase title without punctuation.
    """
    if not isinstance(title, str):
        return ""

    clean = title.strip().lower()

    # Moves grammatical articles to the front (e.g., 'godfather, the')
    for article in (", the", ", a", ", an"):
        if clean.endswith(article):
            prefix = article.replace(", ", "")
            base = clean[: -len(article)]
            clean = f"{prefix} {base}"
            break

    # Removes punctuation and symbols and normalizes whitespace
    clean = re.sub(r"[^\w\s]", "", clean)
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def merge_letterboxd_data(
    watchlist_df,
    watched_df,
    title_col="Name",
    year_col="Year",
    added_col="add_date",
    watched_col="Date",
):
    
    """standardizes movie titles, performs an outer join on title and release year, assigns a watch status, and calculates the number of days between adding a film and watching it.

     Parameters
    ----------
    watchlist_df : pd.DataFrame
        DataFrame of movies saved to the watchlist.
    watched_df : pd.DataFrame
        DataFrame of movies logged as watched.
    title_col : str
        Column name containing movie titles (default is 'Name').
    year_col : str
        Column name containing release years (default is 'Year').

    Returns
    -------
    pandas.DataFrame
        Outer-merged DataFrame containing standardized titles and
        a 'watch_status' column.
    """

    # Copy DataFrames and standardize titles for consistent matching
    wl = watchlist_df.copy()
    wd = watched_df.copy()

    wl["clean_title"] = wl[title_col].apply(standardize_title)
    wd["clean_title"] = wd[title_col].apply(standardize_title)

    # merges both lists on standardized title and release year
    merged = pd.merge(
        wl,
        wd,
        on=["clean_title", year_col],
        how="outer",
        suffixes=("_watchlist", "_watched"),
        indicator=True,
    )

    # Map merge indicators to readable watch status labels
    status_map = {
        "both": "Watched from Watchlist",
        "left_only": "Still on Watchlist",
        "right_only": "Spontaneous Watch",
    }
    merged["watch_status"] = merged["_merge"].map(status_map)
    merged = merged.drop(columns=["_merge"])

    return merged