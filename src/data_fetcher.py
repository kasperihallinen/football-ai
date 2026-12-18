# This file contains functions to fetch and calculate
# - schedules, venues, lineups and playing times from FBref,
# - injured and suspended players from WhoScored,
# - player attributes and ratings from SoFIFA,
# - match stats from Github, and
# - managers from Wikipedia
# for Premier League teams across multiple seasons.

import os
from pathlib import Path
import pandas as pd
import io
import requests
from unidecode import unidecode
from premier_league import (
    SOFIFA_NAME_VARIATIONS,
    TEAMS,
    SEASONS,
    unify_team_names,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CUSTOM_CONFIG_DIR = PROJECT_ROOT / "soccerdata_config"

os.environ["SOCCERDATA_DIR"] = str(CUSTOM_CONFIG_DIR)

import soccerdata as sd
from custom_sofifa import SoFIFA as CustomSoFIFA

pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)


def split_game_column(df):
    # The 'game' column is in format '2020-09-12 Crystal Palace-Southampton'
    # Take the date from the 'game' column and convert it to datetime.
    df["date"] = pd.to_datetime(
        df["game"].str.split().str[0], format="%Y-%m-%d"
    )
    # Take the teams from the 'game' column and split them into home and away
    # teams.
    df["home_team"] = df["game"].str.split(n=1).str[1].str.split("-").str[0]
    df["away_team"] = df["game"].str.split(n=1).str[1].str.split("-").str[1]


def fetch_schedules_and_venues():
    """
    Fetches the schedules and venues for Premier League teams across multiple
    seasons from FBref using the soccerdata package.
    The data is aggregated from all competitions a Premier League team could
    play in, including domestic leagues, cups, and international competitions.
    The resulting CSV contains the following columns: league, date, home_team,
    away_team, and venue.
    """

    custom_data_dir = PROJECT_ROOT / "data" / "fbref" / "raw_data"
    output_file = "./data/fbref/all_competitions_schedules.csv"

    # Include all competitions a Premier League team could play in
    all_competitions = [
        "ENG-Premier League",  # Domestic League
        "FA Cup",  # Domestic Cup
        "EFL Cup",  # Domestic League Cup
        "FA Community Shield",  # Domestic Club Competition
        "Champions League",  # Continental Top Tier
        "Europa League",  # Continental 2nd Tier
        "Conference League",  # Continental 3rd Tier
        "FIFA Club World Cup",  # International Club Competition
    ]

    # Initialize FBref reader with all tournaments across multiple seasons
    fbref = sd.FBref(
        leagues=all_competitions,
        seasons=[
            "17-18",
            "18-19",
            "19-20",
            "20-21",
            "21-22",
            "22-23",
            "23-24",
            "24-25",
            "25-26",
        ],
        data_dir=custom_data_dir,
    )

    # This will aggregate schedules from ALL defined competitions into one DataFrame
    df_all = fbref.read_schedule()
    # Reset index to make filtering and sorting by date straightforward
    df_all = df_all.reset_index()

    # Print the columns to understand the structure of the DataFrame
    print(df_all.columns)

    # Unify team names
    unify_team_names(df_all, "home_team")
    unify_team_names(df_all, "away_team")

    # Get all Premier League team names
    premier_league_teams = TEAMS.keys()

    # Keep only the rows where either the home or away team is a Premier League
    # team
    df_all = df_all[
        df_all["home_team"].isin(premier_league_teams)
        | df_all["away_team"].isin(premier_league_teams)
    ]

    # Keep only the relevant columns
    df_all = df_all[["league", "date", "home_team", "away_team", "venue"]]
    # Save the data to a CSV file for future reference
    df_all.to_csv(output_file, index=False)


def fetch_lineups():
    """
    Fetches the lineups for Premier League teams across multiple seasons from
    FBref using the soccerdata package.
    The resulting CSV contains the following columns:
    - date,
    - home_team,
    - away_team,
    - jersey_number,
    - player,
    - team,
    - is_starter,
    - position,
    - minutes_played.
    """

    custom_data_dir = PROJECT_ROOT / "data" / "fbref" / "raw_data"
    output_file = "./data/fbref/lineups.csv"

    # Initialize FBref reader with Premier League across multiple seasons
    fbref = sd.FBref(
        leagues=["ENG-Premier League"],
        seasons=[
            "17-18",
            "18-19",
            "19-20",
            "20-21",
            "21-22",
            "22-23",
            "23-24",
            "24-25",
            "25-26",
        ],
        data_dir=custom_data_dir,
    )

    # This will aggregate lineups from all matches into one DataFrame
    lineups_df = fbref.read_lineup(force_cache=True)
    lineups_df = lineups_df.reset_index()

    # Split the 'game' column into 'date', 'home_team', and 'away_team'
    split_game_column(lineups_df)

    # Unify team names
    unify_team_names(lineups_df, "home_team")
    unify_team_names(lineups_df, "away_team")
    unify_team_names(lineups_df, "team")

    # Standardize player names
    lineups_df["player"] = lineups_df["player"].str.strip().str.lower()
    lineups_df["player"] = lineups_df["player"].apply(unidecode)
    lineups_df["player"] = lineups_df["player"].str.replace("-", " ")

    lineups_df = lineups_df.reset_index(drop=True)
    # Keep only relevant columns
    lineups_df = lineups_df[
        [
            "date",
            "home_team",
            "away_team",
            "jersey_number",
            "player",
            "team",
            "is_starter",
            "position",
            "minutes_played",
        ]
    ]

    print(lineups_df.head(20))

    # Save the lineups data to a CSV file
    lineups_df.to_csv(output_file, index=False)


def fetch_playing_times():
    """
    Fetches the playing times for Premier League teams across multiple seasons
    from FBref using the soccerdata package.
    The resulting CSV contains the following columns:
    - season,
    - player,
    - team,
    - MP (Matches played)
    - Min (minutes played)
    """

    custom_data_dir = PROJECT_ROOT / "data" / "fbref" / "raw_data"
    output_file = "./data/fbref/playing_times.csv"
    # Take all seasons from 94-95 to make sure that the full experience of
    # the players is captured.
    seasons = []
    for year in range(1994, 2025):
        season_str = f"{str(year)[-2:]}-{str(year + 1)[-2:]}"
        seasons.append(season_str)

    # Initialize FBref reader with Premier League across multiple seasons
    fbref = sd.FBref(
        leagues=["ENG-Premier League"],
        seasons=seasons,
        data_dir=custom_data_dir,
    )

    # This will aggregate playing times from all matches into one DataFrame
    fbref_df = fbref.read_player_season_stats(stat_type="playing_time")

    # Keep only relevant columns
    fbref_df = fbref_df["Playing Time"]
    fbref_df = fbref_df.reset_index()
    fbref_df = fbref_df[["season", "player", "team", "MP", "Min"]]

    # Standardize player names
    fbref_df["player"] = fbref_df["player"].str.strip().str.lower()
    fbref_df["player"] = fbref_df["player"].apply(unidecode)
    fbref_df["player"] = fbref_df["player"].str.replace("-", " ")

    print(fbref_df.head(20))

    # Save the playing times data to a CSV file
    fbref_df.to_csv(output_file, index=False)


def fetch_injuries_and_suspensions():
    """
    Fetches the injuries and suspensions for Premier League teams across
    multiple seasons from WhoScored using the soccerdata package.
    The resulting CSV contains the following columns:
    - date,
    - home_team,
    - away_team,
    - team,
    - player
    """

    custom_data_dir = PROJECT_ROOT / "data" / "whoscored" / "raw_data"
    output_file = "./data/whoscored/injuries_and_suspensions.csv"

    # Initialize WhoScored reader with Premier League across multiple seasons
    whoscored = sd.WhoScored(
        leagues=["ENG-Premier League"],
        seasons=[
            "18-19",
            "19-20",
            "20-21",
            "21-22",
            "22-23",
            "23-24",
            "24-25",
            "25-26",
        ],
        data_dir=custom_data_dir,
    )

    # This will aggregate injuries and suspensions from all matches into one
    # DataFrame
    missing_df = whoscored.read_missing_players()
    missing_df = missing_df.reset_index()

    # Standardize player names
    missing_df["player"] = missing_df["player"].str.strip().str.lower()
    missing_df["player"] = missing_df["player"].apply(unidecode)
    missing_df["player"] = missing_df["player"].str.replace("-", " ")

    # Split the 'game' column into 'date', 'home_team', and 'away_team'
    split_game_column(missing_df)

    # Unify team names
    unify_team_names(missing_df, "home_team")
    unify_team_names(missing_df, "away_team")
    unify_team_names(missing_df, "team")

    # Print all unique values in the 'reason' and 'status' columns.
    print("Unique values in 'reason' column:")
    print(missing_df["reason"].unique())
    print("\nUnique values in 'status' column:")
    print(missing_df["status"].unique())

    # Keep only relevant columns
    missing_df = missing_df[
        ["date", "home_team", "away_team", "team", "player", "status"]
    ]

    print(missing_df.head(20))

    # Save the injuries and suspensions data to a CSV file
    missing_df.to_csv(output_file, index=False)


def fetch_player_attributes(days_between_versions=60):
    """
    Fetches player overall ratings, physical attributes and financial data for
    Premier League teams across multiple seasons from SoFIFA using a customized
    soccerdata script.
    The resulting CSV contains the player name, team, league, version id, fifa
    edition, update date, player id, age, height, weight, overall rating,
    potential rating, value and wage.

    Parameters
    ----------
    days_between_versions: int
        Number of days between each SoFIFA version to fetch per season.
        Default is 60. The first version will be the closed beta version and
        the second version will be the official release version.
        After that, the versions will be spaced approximately every
        `days_between_versions` days across the season.
    """

    custom_data_dir = PROJECT_ROOT / "data" / "sofifa" / "raw_data"
    output_file = "./data/sofifa/player_attributes.csv"

    # Initialize SoFIFA reader to read FIFA and FC versions.
    sofifa = sd.SoFIFA(data_dir=custom_data_dir)
    versions_df = sofifa.read_versions()

    # Skip the versions that do not have a valid date.
    # The update column is in the format Aug 30, 2006.
    versions_df = versions_df[
        versions_df["update"].str.match(r"^[A-Za-z]{3} \d{1,2}, \d{4}$")
    ]
    # Cast update column to datetime for proper sorting.
    versions_df["date"] = pd.to_datetime(
        versions_df["update"], format="%b %d, %Y"
    )

    editions = [
        "FIFA18",
        "FIFA19",
        "FIFA20",
        "FIFA21",
        "FIFA22",
        "FIFA23",
        "FC24",
        "FC25",
        "FC26",
    ]

    versions_list = []
    for edition in editions:
        year = int(edition[-2:]) + 2000 - 1
        season_data = SEASONS[year]
        start_date = pd.to_datetime(season_data["dates"][0])
        end_date = pd.to_datetime(season_data["dates"][1])
        fifa_release = pd.to_datetime(season_data["fifa_release"])

        # Filter the versions_df to only include rows for the current edition.
        edition_versions_df = versions_df[
            versions_df["fifa_edition"] == edition
        ]
        # Sort by index which corresponds to chronological order of the
        # versions.
        edition_versions_df = edition_versions_df.sort_index()
        # Find the date of the first version after the end date of the season.
        first_version_after_end = edition_versions_df[
            edition_versions_df["date"] > end_date
        ].head(1)
        # The date of the first version after the end date is the cutoff date
        # for the versions we want to take.
        # The ratings and lineups are not updated after this.
        if not first_version_after_end.empty:
            cutoff_date = first_version_after_end["date"].values[0]
        else:
            cutoff_date = end_date

        edition_versions_df = edition_versions_df[
            edition_versions_df["date"] <= cutoff_date
        ]

        # We can also drop versions from the start of the season.
        # First, we want to take the latest version before the start of the
        # season.
        first_version = edition_versions_df[
            edition_versions_df["date"] < start_date
        ].tail(1)
        # If there are no versions before the start of the season, we will take
        # the first version available.
        if first_version.empty:
            first_version = edition_versions_df.head(1)
        versions_list.append(first_version.index[0])

        # Then we want to take the latest version before the official release
        # of the game.
        version_before_release = edition_versions_df[
            edition_versions_df["date"] < fifa_release
        ].tail(1)
        versions_list.append(version_before_release.index[0])
        next_version_date = version_before_release["date"].values[0]

        # Now take one version every `days_between_versions` days.
        while next_version_date < end_date:
            next_version_date += pd.Timedelta(days=days_between_versions)
            # Find the version closest to the next_version_date
            closest_version = edition_versions_df.iloc[
                (edition_versions_df["date"] - next_version_date)
                .abs()
                .argsort()[:1]
            ]
            if (
                not closest_version.empty
                and closest_version.index[0] not in versions_list
            ):
                versions_list.append(closest_version.index[0])

    # Drop duplicates
    versions_list = list(set(versions_list))
    # Cast the versions_list to a list of integers
    versions_list = [int(v) for v in versions_list]

    # Initialize custom SoFIFA reader for Premier League across multiple
    # versions.
    sofifa = CustomSoFIFA(
        leagues=["ENG-Premier League"],
        versions=versions_list,
        data_dir=custom_data_dir,
    )

    sofifa_df = sofifa.read_player_attributes()

    # Drop duplicate rows
    sofifa_df = sofifa_df.drop_duplicates(subset=["player_id", "version_id"])
    # Take only the cm and kg amounts from height and weight columns,
    # respectively.
    sofifa_df["height"] = (
        sofifa_df["height"].str.extract(r"(\d+)cm").astype(float)
    )
    sofifa_df["weight"] = (
        sofifa_df["weight"].str.extract(r"(\d+)kg").astype(float)
    )
    # overall and potential columns are in the format "81 +14".
    # We will take only the first part.
    sofifa_df["overall"] = sofifa_df["overall"].str.split().str[0]
    sofifa_df["potential"] = sofifa_df["potential"].str.split().str[0]
    # Convert value and wage to numeric values, handling cases like
    # '€1.5M' or '€500K'
    sofifa_df["value"] = (
        sofifa_df["value"]
        .replace({"€": "", "K": "e3", "M": "e6"}, regex=True)
        .astype(float)
    )
    sofifa_df["wage"] = (
        sofifa_df["wage"]
        .replace({"€": "", "K": "e3", "M": "e6"}, regex=True)
        .astype(float)
    )
    # Unify team names
    unify_team_names(sofifa_df, "team")

    # Marc Guiu played for sunderland for such a short time (on 2025-08-23 and
    # 2025-08-30) that it might not be captured in the scraped versions. We will
    # add a row for him manually by copying his row where 'update' is closest to
    # 2025-08-23 and changing the team to sunderland.
    sofifa_df["update"] = pd.to_datetime(
        sofifa_df["update"], format="%b %d, %Y"
    )
    target_date = pd.to_datetime("2025-08-23")
    valid_rows = sofifa_df[
        (sofifa_df["player"] == "Marc Guiu Paz")
        & (sofifa_df["update"] < target_date)
    ]
    if not valid_rows.empty:
        closest_row_index = valid_rows["update"].idxmax()
        marc_guiu_row = valid_rows.loc[closest_row_index].copy()
        # Change the team to sunderland
        marc_guiu_row["team"] = "sunderland"
        # Add the row to the sofifa dataframe
        sofifa_df = pd.concat(
            [sofifa_df, pd.DataFrame([marc_guiu_row])],
            ignore_index=True,
        )

    sofifa_df["player"] = sofifa_df["player"].str.strip().str.lower()
    sofifa_df["player"] = sofifa_df["player"].apply(unidecode)
    sofifa_df["player"] = sofifa_df["player"].str.replace("-", " ")
    # Standardize the player name variations
    sofifa_df["player"] = sofifa_df["player"].apply(
        lambda x: SOFIFA_NAME_VARIATIONS.get(x, x)
    )

    print(sofifa_df.head(20))

    # Save the player statistics data to a CSV file
    sofifa_df.to_csv(output_file, index=False)


def fetch_match_stats(use_cache=True):
    """
    Download and process the Matches.csv from https://github.com/xgabora/Club-Football-Match-Data/
    The resulting CSV contains the date of the match, season, home team,
    away team, maximum odds for home win, draw and away win, and the following
    match stats for both teams: Elo rating, form in last 5 matches, full time
    goals scored, shots on target, fouls committed, corners, yellow cards and
    red cards.
    """

    data_dir = PROJECT_ROOT / "data" / "xgabora_github"
    raw_data_file = data_dir / "Matches.csv"
    output_file = data_dir / "match_data.csv"

    raw_data_file.parent.mkdir(parents=True, exist_ok=True)

    if use_cache and raw_data_file.exists():
        print(f"Using cached match data from {raw_data_file}")
        matches_df = pd.read_csv(raw_data_file)
    else:
        url = "https://raw.githubusercontent.com/xgabora/Club-Football-Match-Data/main/data/Matches.csv"
        # Load the match stats data
        matches_df = pd.read_csv(url)
        # Save the raw match stats data to a file for future reference
        matches_df.to_csv(raw_data_file, index=False)

    # Keep only Premier League matches from 2017-08-01 onwards.
    matches_df = matches_df[matches_df["Division"] == "E0"]
    matches_df = matches_df[matches_df["MatchDate"] >= "2017-08-01"]

    # Convert the 'MatchDate' column to datetime format.
    # Dates are in YYYY-MM-DD format.
    matches_df["MatchDate"] = pd.to_datetime(
        matches_df["MatchDate"], format="%Y-%m-%d"
    )

    # Rename columns for consistency with other data sources
    matches_df.rename(
        columns={
            "MatchDate": "date",
            "HomeTeam": "home_team",
            "AwayTeam": "away_team",
        },
        inplace=True,
    )

    # Determine the season based on the match date.
    # The season starts first of August and ends last of July of the following
    # year.
    matches_df["season"] = matches_df["date"].apply(
        lambda x: x.year if x.month >= 8 else x.year - 1
    )

    # Keep only relevant columns
    matches_df = matches_df[
        [
            "date",
            "season",
            "home_team",
            "away_team",
            "HomeElo",
            "AwayElo",
            "Form5Home",
            "Form5Away",
            "FTHome",
            "FTAway",
            "HomeTarget",
            "AwayTarget",
            "HomeFouls",
            "AwayFouls",
            "HomeCorners",
            "AwayCorners",
            "HomeYellow",
            "AwayYellow",
            "HomeRed",
            "AwayRed",
            "MaxHome",
            "MaxDraw",
            "MaxAway",
        ]
    ]

    # Unify team names in the home_team and away_team columns
    unify_team_names(matches_df, "home_team")
    unify_team_names(matches_df, "away_team")

    print(matches_df.head(20))
    # Save the processed match stats data to a new CSV file
    matches_df.to_csv(output_file, index=False)


def fetch_managers(use_cache=True):
    """
    Fetches manager data for Premier League teams across multiple seasons from
    Wikipedia.
    The resulting CSV contains the manager name, team, start date and end date.
    """

    data_dir = PROJECT_ROOT / "data" / "wikipedia"
    raw_data_file = data_dir / "raw_managers.html"
    output_file = data_dir / "managers.csv"

    raw_data_file.parent.mkdir(parents=True, exist_ok=True)

    if use_cache and raw_data_file.exists():
        print(f"Using cached manager data from {raw_data_file}")
        with open(raw_data_file, "r", encoding="utf-8") as f:
            html_content = f.read()
    else:
        html_content = None

    if html_content is None:
        url = "https://en.wikipedia.org/wiki/List_of_Premier_League_managers"
        headers = {
            "User-Agent": "PremierLeagueMLProject/1.0 (contact: your-email@example.com)"
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Ensures the request succeeded
        html_content = response.text

        # Save the raw HTML content to a file for future reference
        with open(raw_data_file, "w", encoding="utf-8") as f:
            f.write(html_content)

    tables = pd.read_html(io.StringIO(html_content))
    managers_df = tables[1]

    # Take only the relevant columns and rename them for clarity
    managers_df = managers_df[["Name", "Club", "From", "Until"]]
    managers_df = managers_df.rename(
        columns={
            "Name": "manager_name",
            "Club": "team",
            "From": "start_date",
            "Until": "end_date",
        }
    )

    # Replace 'Present*' in the 'end_date' column with none to indicate that
    # the manager is still in position.
    managers_df["end_date"] = managers_df["end_date"].replace("Present*", None)
    # Convert the 'start_date' and 'end_date' columns to datetime format.
    # Dates are in '2 November 2025' format, but they might have a reference
    # attached to them, e.g. '2 November 2025[a]'.
    managers_df["start_date"] = (
        managers_df["start_date"]
        .str.replace(r"\[.*\]", "", regex=True)
        .str.strip()
    )
    managers_df["end_date"] = (
        managers_df["end_date"]
        .str.replace(r"\[.*\]", "", regex=True)
        .str.strip()
    )
    managers_df["start_date"] = pd.to_datetime(
        managers_df["start_date"], format="%d %B %Y", errors="coerce"
    )
    managers_df["end_date"] = pd.to_datetime(
        managers_df["end_date"], format="%d %B %Y", errors="coerce"
    )
    # Strip manager names of '†' and '‡' symbols, which indicate incumbent and
    # caretaker managers.
    managers_df["manager_name"] = (
        managers_df["manager_name"]
        .str.replace("†", "")
        .str.replace("‡", "")
        .str.strip()
    )
    # Unify team names
    unify_team_names(managers_df, "team")

    print(managers_df.head(20))

    # Save the manager data to a CSV file
    managers_df.to_csv(output_file, index=False)


# fetch_schedules_and_venues()
# fetch_lineups()
# fetch_playing_times()
# fetch_injuries_and_suspensions()
# There's so much data that we will take only a limited number of versions.
fetch_player_attributes(days_between_versions=30)
# fetch_match_stats()
# fetch_managers()
