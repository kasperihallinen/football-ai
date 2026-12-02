# This file is responsible for processing and merging the data fetched from
# various sources, such as Sports Mole, FBref, and SoFIFA.
# It contains functions to clean, transform, and combine the data into a
# unified format for further analysis and modeling.

import os
import pandas as pd
import json
from geopy.distance import geodesic

from premier_league import (
    TEAMS,
    unify_venue_names,
    get_venues_df,
)

FBREF_PATH = "./data/fbref/"
XGABORA_PATH = "./data/xgabora_github/"
SPORTS_MOLE_PATH = "./data/sports_mole/processed_previews/"


def calculate_rest_days():
    """
    Calculate the number of rest days for each team before each match.
    The resulting csv contains the date, home team, away team, and the
    number of rest days for both teams.
    """
    output_file = "./data/fbref/rest_days.csv"
    df_all = pd.read_csv(FBREF_PATH + "all_competitions_schedules.csv")
    df_all["date"] = pd.to_datetime(df_all["date"])

    # Get all Premier League team names
    premier_league_teams = TEAMS.keys()

    matches_df = pd.DataFrame(
        columns=["date", "league", "home_team", "away_team", "rest_days"]
    )
    # Go through each team in the Premier League and calculate the rest days
    # between matches
    for team in premier_league_teams:
        team_all_fixtures = df_all[
            (df_all["home_team"] == team) | (df_all["away_team"] == team)
        ]
        team_all_fixtures = team_all_fixtures.sort_values(
            by="date"
        ).reset_index(drop=True)

        # Calculate rest days between matches
        team_all_fixtures["rest_days"] = (
            team_all_fixtures["date"].diff().dt.days - 1
        )
        # If the team is home team, we set the rest days to a column called
        # "home_rest_days", otherwise we set it to a column called
        # "away_rest_days"
        team_all_fixtures["home_rest_days"] = team_all_fixtures.apply(
            lambda row: row["rest_days"] if row["home_team"] == team else None,
            axis=1,
        )
        team_all_fixtures["away_rest_days"] = team_all_fixtures.apply(
            lambda row: row["rest_days"] if row["away_team"] == team else None,
            axis=1,
        )

        # Keep only Premier League matches from 2018-08-01 onwards
        premier_league_fixtures = team_all_fixtures[
            team_all_fixtures["league"] == "ENG-Premier League"
        ]
        premier_league_fixtures = premier_league_fixtures[
            premier_league_fixtures["date"] >= "2018-08-01"
        ]

        # Add the rest days data to the main DataFrame
        matches_df = pd.concat(
            [matches_df, premier_league_fixtures], ignore_index=True
        )

    # Now each match has two rows, one for the home team and one for the away
    # team. We need to combine them into one row per match.
    matches_df = (
        matches_df.groupby(["date", "home_team", "away_team"])
        .agg({"home_rest_days": "first", "away_rest_days": "first"})
        .reset_index()
    )

    print("\nRest Days:")
    print(matches_df.tail(20))

    print(f"\nSaving rest days to {output_file}")
    matches_df.to_csv(output_file, index=False)


def calculate_travel_distances():
    """
    Calculate the travel distance for each team before each match.
    The resulting csv contains the date, home team, away team, venue,
    and the travel distance in kilometers for the away team.
    """

    output_file = "./data/fbref/travel_distances.csv"
    df_all = pd.read_csv(FBREF_PATH + "all_competitions_schedules.csv")

    # Keep only Premier League matches from 2018-08-01 onwards
    matches_df = df_all[df_all["league"] == "ENG-Premier League"]
    matches_df = matches_df[matches_df["date"] >= "2018-08-01"]

    # Unify venue names
    unify_venue_names(matches_df, "venue")

    venues_df = get_venues_df()

    # Merge match data with venue coordinates
    coords_df = matches_df.merge(
        venues_df.rename(columns={"team": "home_team"}),
        on=["home_team", "venue"],
        how="left",
    ).merge(
        venues_df,
        left_on="away_team",
        right_on="team",
        how="left",
        suffixes=("_home", "_away"),
    )

    # Keep only those rows where the match date is between from_away and
    # to_away, when those columns are not null.
    coords_df = coords_df[
        (
            coords_df["from_away"].isnull()
            | (coords_df["date"] >= coords_df["from_away"])
        )
        & (
            coords_df["to_away"].isnull()
            | (coords_df["date"] <= coords_df["to_away"])
        )
    ]

    # Calculate travel distance in kilometers for each match
    coords_df["travel_distance"] = coords_df.apply(
        lambda row: geodesic(
            (row["latitude_home"], row["longitude_home"]),
            (row["latitude_away"], row["longitude_away"]),
        ).kilometers,
        axis=1,
    )

    # Keep only relevant columns
    coords_df = coords_df[
        [
            "date",
            "home_team",
            "away_team",
            "venue_home",
            "travel_distance",
        ]
    ].rename(columns={"venue_home": "venue"})
    coords_df = coords_df.sort_values(by="date").reset_index(drop=True)

    print("\nTravel Distances:")
    print(coords_df.head(20))

    print(f"\nSaving travel distances to {output_file}")
    # Save the rest days and venue data to a CSV file
    coords_df.to_csv(output_file, index=False)


def calculate_standings():
    """
    Calculate the standings before each matchday of the Premier League based on
    match results.
    The resulting csv contains the season, date, team, and the following
    cumulative stats before each matchday: matches played (MP), wins (CW), draws
    (CD), losses (CL), points (CPTS), goals for (CGF), goals against (CGA),
    goal difference (CGD), and rank.
    """
    output_file = XGABORA_PATH + "cumulative_standings.csv"
    df = pd.read_csv(XGABORA_PATH + "match_data.csv")

    # Ensure data is sorted chronologically
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["season", "date"]).reset_index(drop=True)
    df["match_id"] = df.index  # Unique ID to merge back later

    # Create Home perspective
    home_df = pd.DataFrame(
        {
            "match_id": df["match_id"],
            "season": df["season"],
            "date": df["date"],
            "team": df["home_team"],
            "GF": df["FTHome"],
            "GA": df["FTAway"],
        }
    )
    # Create Away perspective
    away_df = pd.DataFrame(
        {
            "match_id": df["match_id"],
            "season": df["season"],
            "date": df["date"],
            "team": df["away_team"],
            "GF": df["FTAway"],
            "GA": df["FTHome"],
        }
    )
    team_df = (
        pd.concat([home_df, away_df])
        .sort_values(["season", "date", "match_id"])
        .reset_index(drop=True)
    )

    # Calculate W, D, L, and Points
    team_df["W"] = (team_df["GF"] > team_df["GA"]).astype(int)
    team_df["D"] = (team_df["GF"] == team_df["GA"]).astype(int)
    team_df["L"] = (team_df["GF"] < team_df["GA"]).astype(int)
    team_df["PTS"] = team_df["W"] * 3 + team_df["D"]
    team_df["GD"] = team_df["GF"] - team_df["GA"]

    grouped = team_df.groupby(["season", "team"])

    # Calculate cumulative stats after each match
    team_df["MP"] = grouped.cumcount() + 1
    team_df["CW"] = grouped["W"].cumsum()
    team_df["CD"] = grouped["D"].cumsum()
    team_df["CL"] = grouped["L"].cumsum()
    team_df["CPTS"] = grouped["PTS"].cumsum()
    team_df["CGF"] = grouped["GF"].cumsum()
    team_df["CGA"] = grouped["GA"].cumsum()
    team_df["CGD"] = grouped["GD"].cumsum()

    # Get unique match dates per season
    dates = team_df[["season", "date"]].drop_duplicates()

    # Create a "Final Standings" date (1 day after the last match of each
    # season)
    final_dates = dates.groupby("season")["date"].max().reset_index()
    final_dates["date"] = final_dates["date"] + pd.Timedelta(days=1)

    # Combine regular matchdays with the final standings date
    all_dates = pd.concat(
        [dates, final_dates], ignore_index=True
    ).drop_duplicates()
    teams = team_df[["season", "team"]].drop_duplicates()

    # Cross-join dates and teams within each season to build a full timeline
    standings = pd.merge(all_dates, teams, on="season")

    # Merge the latest cumulative stats up to each date
    standings = pd.merge_asof(
        standings.sort_values("date"),
        team_df.sort_values("date"),
        on="date",
        by=["season", "team"],
        direction="backward",
        allow_exact_matches=False,
    ).fillna(
        {
            "MP": 0,
            "CW": 0,
            "CD": 0,
            "CL": 0,
            "CPTS": 0,
            "CGF": 0,
            "CGA": 0,
            "CGD": 0,
        }
    )

    # Create a tuple of tie-breakers (Points, Goal Difference, Goals For)
    standings["tie_breaker"] = list(
        zip(standings["CPTS"], standings["CGD"], standings["CGF"])
    )

    # Rank teams so identical tuples receive the same rank (e.g., 1, 2, 2, 4)
    standings["rank"] = (
        standings.groupby(["season", "date"])["tie_breaker"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # Drop the helper column
    standings = standings.drop(columns=["tie_breaker"])

    standings = standings.sort_values(["season", "date", "rank"])

    # Calculate percentage of points earned (CPTS / (MP * 3))
    standings["PTSP"] = standings.apply(
        lambda row: row["CPTS"] / (row["MP"] * 3) if row["MP"] > 0 else 0,
        axis=1,
    )

    # Keep only the relevant columns
    standings = standings[
        [
            "season",
            "date",
            "team",
            "MP",
            "CW",
            "CD",
            "CL",
            "CPTS",
            "PTSP",
            "CGF",
            "CGA",
            "CGD",
            "rank",
        ]
    ]

    print("\nCumulative Standings:")
    print(standings.tail(20))

    print(f"\nSaving cumulative standings to {output_file}")
    standings.to_csv(output_file, index=False)


def calculate_team_form(gamma=0.33):
    """
    Calculate the form of each team before each match based on their results
    each season.
    The resulting csv contains the season, date, home_team, away_team,
    home_form, and away_form before the match.
    """
    output_file = XGABORA_PATH + "team_forms.csv"
    df = pd.read_csv(XGABORA_PATH + "match_data.csv")
    # Take only the necessary columns for form calculation
    df = df[["season", "date", "home_team", "away_team", "FTHome", "FTAway"]]

    # Ensure data is sorted chronologically
    df["date"] = pd.to_datetime(df["date"])
    # Ensure chronological order within each season
    df = df.sort_values(["season", "date"]).copy()

    # Lists to store pre-match form values
    home_forms = []
    away_forms = []

    # Dictionary to track current form: {(season, team): current_form}
    current_form = {}

    # Iterate through rows using itertuples (much faster than iterrows)
    for row in df.itertuples(index=False):
        season = row.season
        home = row.home_team
        away = row.away_team

        # Initialize form to 1.0 if this is the team's first match of the season
        old_home = current_form.get((season, home), 1.0)
        old_away = current_form.get((season, away), 1.0)

        # Record the pre-match form
        home_forms.append(old_home)
        away_forms.append(old_away)

        # Update form based on match result
        if row.FTHome > row.FTAway:  # Home win
            new_home = old_home + gamma * old_away
            new_away = old_away - gamma * old_away
        elif row.FTAway > row.FTHome:  # Away win
            new_away = old_away + gamma * old_home
            new_home = old_home - gamma * old_home
        else:  # Draw
            new_home = old_home - gamma * (old_home - old_away)
            new_away = old_away - gamma * (old_away - old_home)

        # Save updated forms for the next match
        current_form[(season, home)] = new_home
        current_form[(season, away)] = new_away

    # Assign the results back to the DataFrame
    df["home_form"] = home_forms
    df["away_form"] = away_forms

    # Keep only the relevant columns
    df = df[["date", "home_team", "away_team", "home_form", "away_form"]]

    print("\nTeam Forms:")
    print(df.tail(20))
    print(f"\nSaving team forms to {output_file}")
    # Save the updated DataFrame to a CSV file
    df.to_csv(output_file, index=False)


def form_textual_dataset(output_file, seasons):
    """
    Create a textual training/validation dataset for the model.
    The resulting JSONL file contains
    - state (the article text),
    - question (Will the match be a home win, draw, or away win?),
    - options (the possible outcomes), and
    - label (the actual outcome).
    """
    question = "Will the match be a home win, draw, or away win?"
    # fmt: off
    options = [
        {"id": "home_win", "description": "The home team wins the match."},
        {"id": "draw", "description": "The match ends in a draw."},
        {"id": "away_win", "description": "The away team wins the match."},
    ]
    # fmt: on

    jsonl_data = []

    for folder in seasons:
        print(f"\nProcessing season: {folder}")
        for file in os.listdir(SPORTS_MOLE_PATH + folder):
            if file.endswith(".json"):
                with open(SPORTS_MOLE_PATH + folder + "/" + file, "r") as f:
                    data = json.load(f)
                    new_object = {
                        "state": data["article_text"].replace("\xa0", " "),
                        "question": question,
                        "options": options,
                        "label": data["result"],
                    }
                    jsonl_data.append(new_object)

    # Save to JSONL file
    with open(output_file, "w") as f:
        for entry in jsonl_data:
            f.write(json.dumps(entry) + "\n")

    print(f"\nTextual dataset saved to {output_file}")


# calculate_rest_days()
# calculate_travel_distances()
# calculate_cumulative_standings()
calculate_team_form(gamma=0.33)

# # Form textual training data
# training_output_file = "data/textual_training_data.jsonl"
# seasons = ["2018_2019", "2019_2020", "2020_2021", "2021_2022", "2022_2023"]
# form_textual_dataset(training_output_file, seasons)
# # Form textual validation data
# validation_output_file = "data/textual_validation_data.jsonl"
# seasons = ["2023_2024"]
# form_textual_dataset(validation_output_file, seasons)
# # Form textual test data
# test_output_file = "data/textual_test_data.jsonl"
# seasons = ["2024_2025", "2025_2026"]
# form_textual_dataset(test_output_file, seasons)
