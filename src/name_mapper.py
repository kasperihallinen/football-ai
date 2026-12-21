import pandas as pd
import numpy as np
from unidecode import unidecode
from collections import defaultdict
from premier_league import (
    FINAL_SPORTS_MOLE_MAPPING,
    NICKNAME_TO_SOFIFA,
    PRELIMINARY_SPORTS_MOLE_MAPPING,
    SOFIFA_MISSING_PLAYERS,
)

FBREF_PATH = "./data/fbref/"
WHOSCORED_PATH = "./data/whoscored/"
SOFIFA = "./data/sofifa/"
SPORTS_MOLE_PATH = "./data/sports_mole/"
SM_PREVIEWS_PATH = SPORTS_MOLE_PATH + "processed_previews/"
WIKIPEDIA_PATH = "./data/wikipedia/"
XGABORA_PATH = "./data/xgabora_github/"


def get_sofifa_name_combinations():
    """
    Make every combination of the parts of the player's name.
    For example "Victor Bernth Kristiansen" would yield these unique
    parts on each iteration of the nested for loops:
    i=0, j=1: "Victor", "V Bernth"
    i=0, j=2: "Victor Bernth", "Victor Kristiansen", "V Kristiansen"
    i=0, j=3: "Victor Bernth Kristiansen",
    i=1, j=2: "Bernth", "B Kristiansen"
    i=1, j=3: "Bernth Kristiansen",
    i=2, j=3: "Kristiansen"

    Returns a dictionary where the keys are the team names and the values are
    dictionaries where the keys are the official player names and the values are
    sets of unique combinations of the parts of the player's name.
    """
    df = pd.read_csv(SOFIFA + "player_attributes.csv")

    # Get the unique players for each team
    players_per_team = df.groupby("team")["player"].apply(set).to_dict()
    parts_per_player_per_team = {}
    for team, players in players_per_team.items():
        parts_per_name = {}
        for player in players:
            parts = player.split()
            # All combinations of the parts of the player's name
            unique_combinations = set()
            for i in range(len(parts)):
                for j in range(i + 1, len(parts) + 1):
                    unique_combinations.add(" ".join(parts[i:j]))
                    if i < j < len(parts):
                        if i + 1 < j:
                            unique_combinations.add(parts[i] + " " + parts[j])
                        unique_combinations.add(parts[i][0] + " " + parts[j])
            parts_per_name[player] = unique_combinations

        parts_per_player_per_team[team] = parts_per_name

    return parts_per_player_per_team


def get_sofifa_player_dates():
    """
    Get the first and last date that each player appears in for each team in the
    SoFIFA data.
    Returns a DataFrame where the index is a MultiIndex of the player name and
    team name, and the columns are "min" and "max" for the first and last date
    that the player appears in for that team.
    """
    sofifa_df = pd.read_csv(SOFIFA + "player_attributes.csv")

    # Get the date range that the players appear in for each team in the SoFIFA
    # data
    sofifa_df["date"] = pd.to_datetime(sofifa_df["update"])
    # First, get all the unique dates from the SoFIFA data and sort them in
    # ascending order
    unique_dates = sofifa_df["date"].sort_values().unique()
    # Get the first and last update that the player appears in for each team
    player_dates = sofifa_df.groupby(["player", "team"])["date"].agg(
        ["min", "max"]
    )
    # Find the index positions of the first and last updates in unique_dates
    min_idx = np.searchsorted(unique_dates, player_dates["min"], side="left")
    max_idx = np.searchsorted(unique_dates, player_dates["max"], side="right")
    # The player joined the team at some point between their first appearance
    # and the update before it, so we need to grab the previous date as the
    # minimum date.
    player_dates["min"] = unique_dates[np.maximum(min_idx - 1, 0)]
    # The player left the team at some point between their last appearance and
    # the update after it, so we need to grab the next date as the maximum date.
    player_dates["max"] = unique_dates[
        np.minimum(max_idx, len(unique_dates) - 1)
    ]

    return player_dates


SOFIFA_COMBINATIONS = get_sofifa_name_combinations()
PLAYER_DATES = get_sofifa_player_dates()


def find_sofifa_name_matches(player, team):
    """
    Find the SoFIFA names that match the player's name.
    Returns a set of matching SoFIFA player names.
    Parameters:
    player (str): The player's name.
    team (str): The team name.
    """
    parts = player.split()
    first_name = parts[0]
    surname = parts[-1]

    # Find the SoFIFA names that match the player's name in the df
    name_matches = set()
    parts_per_player = SOFIFA_COMBINATIONS.get(team, {})
    # First check for full name and the official surname matches
    for sofifa_player in parts_per_player.keys():
        if player == sofifa_player or player == sofifa_player.split()[-1]:
            name_matches.add(sofifa_player)
    # Then check the full name against all combinations if no match is found
    if len(name_matches) == 0:
        for sofifa_player, sofifa_parts in parts_per_player.items():
            if player in sofifa_parts:
                name_matches.add(sofifa_player)
    # Then check first name + surname if no match is found
    if len(name_matches) == 0:
        for sofifa_player, sofifa_parts in parts_per_player.items():
            if first_name + " " + surname in sofifa_parts:
                name_matches.add(sofifa_player)
    # Then check the surname if no match is found
    if len(name_matches) == 0:
        for sofifa_player, sofifa_parts in parts_per_player.items():
            if surname in sofifa_parts:
                name_matches.add(sofifa_player)
    # Then check if any part of the name matches if no match is found
    if len(name_matches) == 0:
        for sofifa_player, sofifa_parts in parts_per_player.items():
            if any(part in sofifa_parts for part in parts):
                name_matches.add(sofifa_player)

    return name_matches


def map_nicknames_to_sofifa(df, start_date=None, end_date=None):
    """
    Maps the player names from 'df' to the names SoFIFA uses. Works if there
    aren't two different players with the same name on the same team.
    Returns a dictionary where the keys are the player names from 'df'
    and the values are the SoFIFA player names that match the original names.
    Also prints to the console the players that have multiple matches or no
    matches in the SoFIFA data.
    Parameters:
    df (pd.DataFrame): The DataFrame containing the player names, team names
    and dates.
    start_date (str): The start date of the range to consider for the input
    data in the format "YYYY-MM-DD". If None, all dates are considered.
    end_date (str): The end date of the range to consider for the input data in
    the format "YYYY-MM-DD". If None, all dates are considered.
    """
    if start_date and end_date:
        df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")
        df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]

    # Keep only player, team and date columns and drop duplicates
    df = df[["player", "team", "date"]].drop_duplicates()

    original_to_sofifa = {}
    confirmed_matches = defaultdict(set)

    for row in df.itertuples(index=False):
        player = row.player.strip().lower()
        original_player = player
        team = row.team
        date = pd.to_datetime(row.date)

        if player in SOFIFA_MISSING_PLAYERS:
            original_to_sofifa[(original_player, team)] = {player}
            continue

        if player in NICKNAME_TO_SOFIFA and NICKNAME_TO_SOFIFA[player]:
            player = unidecode(NICKNAME_TO_SOFIFA[player]).lower()

        name_matches = find_sofifa_name_matches(player, team)

        # Check the dates if there are multiple matches.
        # The match date should be between the first and last date of
        # the player for that team.
        valid_players = name_matches.copy()
        if len(name_matches) > 1:
            for player_name in name_matches:
                if (player_name, team) in PLAYER_DATES.index:
                    first_date = PLAYER_DATES.loc[(player_name, team), "min"]
                    last_date = PLAYER_DATES.loc[(player_name, team), "max"]
                    if not first_date <= date <= last_date:
                        valid_players.remove(player_name)

        if (original_player, team) not in original_to_sofifa:
            original_to_sofifa[(original_player, team)] = valid_players
        else:
            original_to_sofifa[(original_player, team)].intersection_update(
                valid_players
            )

        updated_matches = original_to_sofifa[(original_player, team)]
        if len(updated_matches) == 0:
            print(
                f"Warning: No match found for player '{original_player}' in team '{team}' on date {date}."
            )
        # If the name matches only one player in the SoFIFA list of
        # players, we can confirm a match with that player.
        elif len(updated_matches) == 1:
            confirmed_matches[team].add(next(iter(updated_matches)))

    for (player, team), matches in original_to_sofifa.items():
        # The name should match only one player in the SoFIFA list of
        # players. If there are multiple matches, we can't know which
        # player it is, unless the other names are already reserved for
        # other players
        if len(matches) > 1:
            possible_matches = matches.copy()
            matches = matches - confirmed_matches[team]
            if len(matches) == 0:
                print(
                    f"Warning: No match found for player '{player}' in team '{team}' after dropping confirmed matches. Possible matches were: {possible_matches}."
                )
            elif len(matches) == 1:
                confirmed_matches[team].add(next(iter(matches)))
            else:
                print(
                    f"Warning: Multiple matches found for player '{player}' in team '{team}': {matches}."
                )

            original_to_sofifa[(player, team)] = matches

    # print the players that have no matches or multiple matches to the console
    final_mapping = original_to_sofifa.copy()
    for (player, team), matches in original_to_sofifa.items():
        if len(matches) != 1 and player not in SOFIFA_MISSING_PLAYERS:
            print(f"{player} ({team}): {matches}")
            final_mapping.pop((player, team))
        else:
            final_mapping[(player, team)] = next(iter(matches))

    return final_mapping


def get_unavailable_players():
    """
    Get the players who are unavailable for the match due to injury or
    suspension
    Returns a set of tuples where each tuple contains the SoFIFA player name,
    team name, and date of the match.
    """
    whoscored_df = pd.read_csv(WHOSCORED_PATH + "injuries_and_suspensions.csv")
    # Keep only players who have the status 'Out', i.e. players who are
    # unavailable for the match due to injury or suspension
    unavailable_df = whoscored_df[whoscored_df["status"] == "Out"]

    unavailable_mapping = map_nicknames_to_sofifa(
        unavailable_df, start_date="2018-08-01", end_date="2026-07-31"
    )

    unavailable_set = set()

    for row in unavailable_df.itertuples(index=False):
        player = row.player.strip().lower()
        team = row.team
        date = row.date
        if (player, team) in unavailable_mapping:
            sofifa_names = unavailable_mapping[(player, team)]
            if len(sofifa_names) == 1:
                sofifa_name = next(iter(sofifa_names))
                unavailable_set.add((sofifa_name, team, date))
            elif len(sofifa_names) == 0:
                unavailable_set.add((player, team, date))

    return unavailable_set


UNAVAILABLE_PLAYERS = get_unavailable_players()


def map_lineup_to_sofifa(lineup, team, match_date, names_mentioned):
    """
    Maps the player names of a single Sports Mole lineup to the names SoFIFA
    uses.
    Returns a dictionary where the keys are the Sports Mole player names and the
    values are the SoFIFA player names. Also prints to the console the players
    that have no matches or multiple matches in the SoFIFA data.
    Parameters:
    lineup (list): The list of player names from the Sports Mole lineup.
    team (str): The team name.
    match_date (str): The date of the match in the format "YYYY-MM-DD".
    names_mentioned (list): The list of names mentioned in the Sports Mole
    article.
    """

    date_obj = pd.to_datetime(match_date)

    # If the lineup has the same name multiple times, print the duplicate names
    # to the console
    duplicates = [player for player in lineup if lineup.count(player) > 1]
    if duplicates:
        print(f"Duplicate names in the lineup: {', '.join(duplicates)}")

    possible_matches = {}
    confirmed_matches = set()

    for player in lineup:
        player = player.strip().lower()
        original_player = player

        if player in SOFIFA_MISSING_PLAYERS:
            possible_matches[original_player] = {player}
            continue

        # Check if the player has been mapped manually
        value = None
        if (
            (
                player,
                team,
                match_date,
            )
            in PRELIMINARY_SPORTS_MOLE_MAPPING
            and PRELIMINARY_SPORTS_MOLE_MAPPING[(player, team, match_date)]
        ):
            value = PRELIMINARY_SPORTS_MOLE_MAPPING[(player, team, match_date)]
        elif (
            (
                player,
                team,
            )
            in PRELIMINARY_SPORTS_MOLE_MAPPING
            and PRELIMINARY_SPORTS_MOLE_MAPPING[(player, team)]
        ):
            value = PRELIMINARY_SPORTS_MOLE_MAPPING[(player, team)]
        elif (
            player in PRELIMINARY_SPORTS_MOLE_MAPPING
            and PRELIMINARY_SPORTS_MOLE_MAPPING[player]
        ):
            value = PRELIMINARY_SPORTS_MOLE_MAPPING[player]

        if value is not None:
            # Check if value is a dict (for cases where the same name on
            # different time periods means different people). The keys are the
            # SoFIFA player names, and the values are tuples where the first
            # element is the start date and the second element is the end date.
            # We only want to use the SoFIFA name if the match date is within
            # that range.
            if isinstance(value, dict):
                for sofifa_name, (start_date, end_date) in value.items():
                    start_date = pd.to_datetime(start_date)
                    end_date = pd.to_datetime(end_date)
                    match_date_dt = pd.to_datetime(match_date)
                    if start_date <= match_date_dt <= end_date:
                        player = unidecode(sofifa_name).lower()
                        break
            else:
                player = unidecode(value).lower()

        name_matches = find_sofifa_name_matches(player, team)

        # Check the unavailable players and the dates if there are multiple
        # matches. The match date should be between the first and last date of
        # the player for that team.
        valid_players = name_matches.copy()
        if len(name_matches) > 1:
            for player_name in name_matches:
                if (player_name, team, match_date) in UNAVAILABLE_PLAYERS:
                    valid_players.remove(player_name)
                elif (player_name, team) in PLAYER_DATES.index:
                    first_date = PLAYER_DATES.loc[(player_name, team), "min"]
                    last_date = PLAYER_DATES.loc[(player_name, team), "max"]
                    if not first_date <= date_obj <= last_date:
                        valid_players.remove(player_name)

        possible_matches[original_player] = valid_players

        # If the name matches only one player in the SoFIFA list of
        # players, we can confirm a match with that player.
        if len(valid_players) == 1:
            confirmed_matches.add(next(iter(valid_players)))

    # Players that have multiple matches will be saved here
    multiple_matches = set()

    for player, valid_players in possible_matches.items():
        # The name should match only one player in the SoFIFA list of
        # players. If there are multiple matches, we can't know which
        # player it is, unless the other names are already reserved for
        # other players
        if len(valid_players) > 1:
            valid_players = valid_players - confirmed_matches
            if len(valid_players) == 1:
                confirmed_matches.add(next(iter(valid_players)))
            elif len(valid_players) > 1:
                multiple_matches.add(player)

            possible_matches[player] = valid_players

    # If we still have multiple matches for some players, we check all the
    # names mentioned in the article. If the player gets matched to only of the
    # mentioned names, we can assume that the mentioned player is the one in
    # the lineup.
    multiple_copy = multiple_matches.copy()
    if multiple_matches:
        for og_name in multiple_matches:
            mentioned_matches = []
            for mentioned_name in names_mentioned:
                cleaned_name = mentioned_name.strip().lower()
                # Try to match the surname
                if cleaned_name and og_name == cleaned_name.split()[-1]:
                    mentioned_matches.append(mentioned_name)

            if len(mentioned_matches) == 1:
                player = mentioned_matches[0]
                name_matches = find_sofifa_name_matches(player, team)
                # Get the intersection of the new and old matches to see if we
                # can narrow it down to one player
                valid_players = name_matches.intersection(
                    set(possible_matches[og_name])
                )

                possible_matches[og_name] = valid_players

                if len(valid_players) == 1:
                    multiple_copy.remove(og_name)

    # Use final mapping for the remaining players with multiple matches
    for og_name in multiple_copy:
        # Use the final mapping to try to narrow it down to one player
        if (og_name, team) in FINAL_SPORTS_MOLE_MAPPING:
            value = FINAL_SPORTS_MOLE_MAPPING[(og_name, team)]
            player = unidecode(value).lower()
            possible_matches[og_name] = {player}

    standardized_lineup = []
    for player, valid_players in possible_matches.items():
        if len(valid_players) != 1 and player not in SOFIFA_MISSING_PLAYERS:
            # Print the players that have no matches or multiple matches
            print("\nSports Mole players with no matches or multiple matches:")
            print(f"{player}: {valid_players}")
        else:
            standardized_lineup.append(next(iter(valid_players)))

    return standardized_lineup


# fbref_df = pd.read_csv(FBREF_PATH + "lineups.csv")

# # Keep only rows where minutes_played is not zero and not null
# fbref_df["minutes_played"] = pd.to_numeric(
#     fbref_df["minutes_played"], errors="coerce"
# )
# fbref_df = fbref_df[
#     fbref_df["minutes_played"].notnull() & (fbref_df["minutes_played"] != 0)
# ]

# fbref_mapping = map_nicknames_to_sofifa(
#     fbref_df, start_date="2018-08-01", end_date="2026-07-31"
# )
# # Print the first 10 mappings to the console
# print("FBref to SoFIFA mapping (first 10):")
# for i, (fbref_name, sofifa_name) in enumerate(
#     list(fbref_mapping.items())[:10]
# ):
#     print(f"{fbref_name}: {sofifa_name}")

# whoscored_df = pd.read_csv(WHOSCORED_PATH + "injuries_and_suspensions.csv")

# whoscored_mapping = map_nicknames_to_sofifa(
#     whoscored_df, start_date="2018-08-01", end_date="2026-07-31"
# )
# # Print the first 10 mappings to the console
# print("Whoscored to SoFIFA mapping (first 10):")
# for i, (whoscored_name, sofifa_name) in enumerate(
#     list(whoscored_mapping.items())[:10]
# ):
#     print(f"{whoscored_name}: {sofifa_name}")
