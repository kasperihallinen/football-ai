# fmt: off

from collections import defaultdict
import pandas as pd

# Premier League teams and their corresponding years of participation in the 
# League from 2012 to 2026. 
# The years represent the start of the season. 
# all_names is a list of all the names that all the sources of this project can 
# use to refer to the teams.
# sports_mole_name is the team name as it appears in the Sports Mole URL paths, 
# e.g. /brighton-and-hove-albion/.
# The home_venue is a dictionary that contains possibly multiple home venues 
# and their coordinates (latitude, longitude), and the dates they were used.
TEAMS = {
    "arsenal": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['arsenal', 'arsenal fc'],
        "sports_mole_name": 'arsenal',
        "home_venue": {
            'Emirates Stadium': {
                'coordinates': (51.5550, -0.1086),
            },
        },
    },
    "aston villa": {
        "seasons": {2012, 2013, 2014, 2015, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['aston villa', 'villa', 'aston vila'],
        "sports_mole_name": 'aston-villa',
        "home_venue": {
            'Villa Park': {
                'coordinates': (52.5090, -1.8840),
            },
        },
    },
    "bournemouth": {
        "seasons": {2015, 2016, 2017, 2018, 2019, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['bournemouth', 'afc bournemouth', 'bournmeouth'],
        "sports_mole_name": 'bournemouth',
        "home_venue": {
            'Vitality Stadium': {
                'coordinates': (50.7356, -1.8386),
            },
        },
    },
    "brentford": {
        "seasons": {2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['brentford'],
        "sports_mole_name": 'brentford',
        "home_venue": {
            'Brentford Community Stadium': {
                'coordinates': (51.4908, -0.2890),
                'aliases': ['Gtech Community Stadium']
            },
        },
    },
    "brighton": {
        "seasons": {2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['brighton', 'brighton and hove albion', 'brighton & hove albion'],
        "sports_mole_name": 'brighton-and-hove-albion',
        "home_venue": {
            'The American Express Stadium': {
                'coordinates': (50.8618, -0.0844),
                'aliases': ['The American Express Community Stadium']
            },
        },
    },
    "burnley": {
        "seasons": {2014, 2016, 2017, 2018, 2019, 2020, 2021, 2023, 2025},
        "all_names": ['burnley'],
        "sports_mole_name": 'burnley',
        "home_venue": {
            'Turf Moor': {
                'coordinates': (53.7891, -2.2305),
            },
        },
    },
    "cardiff": {
        "seasons": {2013, 2018},
        "all_names": ['cardiff', 'cardiff city'],
        "sports_mole_name": 'cardiff-city',
        "home_venue": {
            'Cardiff City Stadium': {
                'coordinates': (51.4728, -3.2031),
            },
        },
    },
    "chelsea": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['chelsea', 'chelsea fc'],
        "sports_mole_name": 'chelsea',
        "home_venue": {
            'Stamford Bridge': {
                'coordinates': (51.4817, -0.1911),
            },
        },
    },
    "coventry": {
        "seasons": {2026},
        "all_names": ['coventry', 'coventry city'],
        "sports_mole_name": 'coventry-city',
    },
    "crystal palace": {
        "seasons": {2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['crystal palace', 'palace'],
        "sports_mole_name": 'crystal-palace',
        "home_venue": {
            'Selhurst Park': {
                'coordinates': (51.3983, -0.0856),
            },
        },
    },
    "everton": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['everton', 'everton fc'],
        "sports_mole_name": 'everton',
        "home_venue": {
            'Goodison Park': {
                'coordinates': (53.4389, -2.9664),
                'from': '1892-09-02',
                'to': '2025-05-18'},
            'Hill Dickinson Stadium': {
                'coordinates': (53.4251, -3.0028),
                'from': '2025-05-19',
                'to': None
            }
        },
    },
    "fulham": {
        "seasons": {2012, 2013, 2018, 2020, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['fulham', 'fulham fc'],
        "sports_mole_name": 'fulham',
        "home_venue": {
            'Craven Cottage': {
                'coordinates': (51.4750, -0.2217),
            },
        },
    },
    "huddersfield": {
        "seasons": {2017, 2018},
        "all_names": ['huddersfield', 'huddersfield town'],
        "sports_mole_name": 'huddersfield-town',
        "home_venue": {
            "The John Smith's Stadium": {
                'coordinates': (53.6542, -1.7692),
            },
        },
    },
    "hull": {
        "seasons": {2013, 2014, 2016, 2026},
        "all_names": ['hull', 'hull city'],
        "sports_mole_name": 'hull-city',
    },
    "ipswich": {
        "seasons": {2024, 2026},
        "all_names": ['ipswich', 'ipswich town'],
        "sports_mole_name": 'ipswich-town',
        "home_venue": {
            'Portman Road Stadium': {
                'coordinates': (52.0550, 1.1453),
            },
        },
    },
    "leeds": {
        "seasons": {2020, 2021, 2022, 2025, 2026},
        "all_names": ['leeds', 'leeds united'],
        "sports_mole_name": 'leeds-united',
        "home_venue": {
            'Elland Road': {
                'coordinates': (53.7778, -1.5721),
            },
        },
    },
    "leicester": {
        "seasons": {2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2024},
        "all_names": ['leicester', 'leicester city'],
        "sports_mole_name": 'leicester-city',
        "home_venue": {
            'King Power Stadium': {
                'coordinates': (52.6206, -1.1422),
            },
        },
    },
    "liverpool": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['liverpool', 'liverpool fc'],
        "sports_mole_name": 'liverpool',
        "home_venue": {
            'Anfield': {
                'coordinates': (53.4308, -2.9608),
            },
        },
    },
    "luton": {
        "seasons": {2023},
        "all_names": ['luton', 'luton town'],
        "sports_mole_name": 'luton-town',
        "home_venue": {
            'Kenilworth Road Stadium': {
                'coordinates': (51.8842, -0.4317),
            },
        },
    },
    "man city": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['man city', 'manchester city'],
        "sports_mole_name": 'man-city',
        "home_venue": {
            'Etihad Stadium': {
                'coordinates': (53.4831, -2.2004),
            },
        },
    },
    "man utd": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['man utd', 'man united', 'manchester utd', 'manchester united'],
        "sports_mole_name": 'man-utd',
        "home_venue": {
            'Old Trafford': {
                'coordinates': (53.4631, -2.2914),
            },
        },
    },
    "middlesbrough": {
        "seasons": {2016},
        "all_names": ['middlesbrough', 'middlesbrough fc'],
        "sports_mole_name": 'middlesbrough',
    },
    "newcastle": {
        "seasons": {2012, 2013, 2014, 2015, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['newcastle', 'newcastle united'],
        "sports_mole_name": 'newcastle-united',
        "home_venue": {
            "St James' Park": {
                'coordinates': (54.9752, -1.6225),
            },
        },
    },
    "norwich": {
        "seasons": {2012, 2013, 2015, 2019, 2021},
        "all_names": ['norwich', 'norwich city'],
        "sports_mole_name": 'norwich-city',
        "home_venue": {
            'Carrow Road': {
                'coordinates': (52.6222, 1.3092),
            },
        },
    },
    "nottingham": {
        "seasons": {2022, 2023, 2024, 2025, 2026},
        "all_names": ['nottingham', 'nottingham forest', 'nottm forest', "nott'm forest", 'forest'],
        "sports_mole_name": 'nottingham-forest',
        "home_venue": {
            'The City Ground': {
                'coordinates': (52.9400, -1.1328),
            },
        },
    },
    "qpr": {
        "seasons": {2012, 2014},
        "all_names": ['qpr', 'queens park rangers'],
        "sports_mole_name": 'qpr',
    },
    "reading": {
        "seasons": {2012},
        "all_names": ['reading'],
        "sports_mole_name": 'reading',
    },
    "sheffield united": {
        "seasons": {2019, 2020, 2023},
        "all_names": ['sheffield united', 'sheff utd'],
        "sports_mole_name": 'sheffield-united',
        "home_venue": {
            'Bramall Lane': {
                'coordinates': (53.3703, -1.4708),
            },
        },
    },
    "southampton": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2024},
        "all_names": ['southampton', 'southampton fc'],
        "sports_mole_name": 'southampton',
        "home_venue": {
            "St Mary's Stadium": {
                'coordinates': (50.9061, -1.3917),
            },
        },
    },
    "stoke": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017},
        "all_names": ['stoke', 'stoke city'],
        "sports_mole_name": 'stoke-city',
        "home_venue": {
            'Bet365 Stadium': {
                'coordinates': (52.9886, -2.1769),
            },
        },
    },
    "sunderland": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2025, 2026},
        "all_names": ['sunderland', 'sunderland afc'],
        "sports_mole_name": 'sunderland',
        "home_venue": {
            'Stadium of Light': {
                'coordinates': (54.9145, -1.3886),
            },
        },
    },
    "swansea": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017},
        "all_names": ['swansea', 'swansea city'],
        "sports_mole_name": 'swansea-city',
        "home_venue": {
            'Liberty Stadium': {
                'coordinates': (51.6422, -3.9436),
            },
        },
    },
    "tottenham": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026},
        "all_names": ['tottenham', 'spurs', 'tottenham hotspur'],
        "sports_mole_name": 'spurs',
        "home_venue": {
            'White Hart Lane': {
                'coordinates': (51.6033, -0.0656), 
                'from': '1899-09-04', 
                'to': '2017-08-19'
            },
            'Wembley Stadium': {
                'coordinates': (51.5558, -0.2797), 
                'from': '2017-08-20', 
                'to': '2019-04-02'
            },
            'Tottenham Hotspur Stadium': {
                'coordinates': (51.6044, -0.0664), 
                'from': '2019-04-03', 
                'to': None
            }, 

            
        },
    },
    "watford": {
        "seasons": {2015, 2016, 2017, 2018, 2019, 2021},
        "all_names": ['watford'],
        "sports_mole_name": 'watford',
        "home_venue": {
            'Vicarage Road Stadium': {
                'coordinates': (51.6499, -0.4021),
            },
        },
    },
    "west brom": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2020},
        "all_names": ['west brom', 'west brom albion', 'west bromwich albion'],
        "sports_mole_name": 'west-brom-albion',
        "home_venue": {
            'The Hawthorns': {
                'coordinates': (52.5092, -1.9639),
            },
        },
    },
    "west ham": {
        "seasons": {2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025},
        "all_names": ['west ham', 'west ham united'],
        "sports_mole_name": 'west-ham-united',
        "home_venue": {
            'London Stadium': {
                'coordinates': (51.5388, -0.0171),
            },
        },
    },
    "wigan": {
        "seasons": {2012},
        "all_names": ['wigan', 'wigan athletic'],
        "sports_mole_name": 'wigan-athletic',
    },
    "wolves": {
        "seasons": {2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025},
        "all_names": ['wolves', 'wolverhampton', 'wolverhampton wanderers'],
        "sports_mole_name": 'wolves',
        "home_venue": {
            'Molineux Stadium': {
                'coordinates': (52.5903, -2.1303),
            },
        },
    }
}

# The start and end dates of the Premier League seasons from 2017-2018 to 2025-2026. 
# The keys are the start years of the seasons,
# and the values are tuples containing the start and end dates of each season in YYYY-MM-DD
SEASONS = {
    2017: {
        'dates': ('2017-08-11', '2018-05-13'),
        'fifa_release': '2017-09-29'
    },
    2018: {
        'dates': ('2018-08-10', '2019-05-12'), 
        'fifa_release': '2018-09-28'
        },
    2019: {
        'dates': ('2019-08-09', '2020-07-26'), 
        'fifa_release': '2019-09-27'
    },
    2020: {
        'dates': ('2020-09-12', '2021-05-23'), 
        'fifa_release': '2020-10-09'
    },
    2021: {
        'dates': ('2021-08-13', '2022-05-22'), 
        'fifa_release': '2021-10-01'
    },
    2022: {
        'dates': ('2022-08-05', '2023-05-28'), 
        'fifa_release': '2022-09-30'
    },
    2023: {
        'dates': ('2023-08-11', '2024-05-19'), 
        'fifa_release': '2023-09-29'
    },
    2024: {
        'dates': ('2024-08-16', '2025-05-25'), 
        'fifa_release': '2024-09-27'
    },
    2025: {
        'dates': ('2025-08-15', '2026-05-24'), 
        'fifa_release': '2025-09-26'
    },
}

# Maps Sports Mole spelling mistakes and name variations to the names used by 
# FBREF.
SPORTS_MOLE_TO_FBREF = {
    "aguero": "Sergio Agüero",
    "ainia": "Ola Aina",
    "arais": "Jhon Arias",
    "balland": "Daniel Ballard",
    "bendarek": "Jan Bednarek",
    "creswell": "Aaron Cresswell",
    "cunha": ("jair", "nottingham"),
    "decordova-reid": "de cordova-reid",
    "delphs": "Fabian Delph",
    "dewsbury-ball": "Kiernan Dewsbury-Hall",
    "doherty": ("Alfie Doughty", "luton"),
    "doukoure": "Abdoulaye Doucouré",
    "dumett": "Paul Dummett",
    "elyououssi": "Mohamed Elyounoussi",
    "fabainski": "Lukasz Fabianski",
    "fabri": "Fabricio",
    "fernandez": ("Mateus Fernandes", "west ham"),
    "garnarcho": "Alejandro Garnacho",
    "gomez": ("André Gomes", "everton"),
    "groenveld": "Arnaut Danjuma",
    "groneveld": "Arnaut Danjuma",
    "groeneveld": "Arnaut Danjuma",
    "gros": "Pascal Groß",
    "hernandez": ("Cucho", "watford"),
    "hojberg": "Pierre Højbjerg",
    "janlet": "Vitaly Janelt",
    "jimenez": ("Roberto", "west ham"),
    "john victor": "John",
    "victor": "John",
    "julio": "Igor",
    "kachinga": "Elias Kachunga",
    "kamason": None,
    "kennedy": "kenedy",
    "knockart": "Anthony Knockaert",
    "kristensen": ("Victor Kristiansen", "leicester"),
    "lampety": "Tariq Lamptey",
    "lemar": "Jefferson Lerma",
    "lucka": "Juraj Kucka",
    "macallister": "Alexis Mac Allister",
    "madeuke": "Noni Madueke",
    "madison": "James Maddison",
    "mayer": None,
    "mbeum": "Bryan Mbeumo",
    "mbuemo": "Bryan Mbeumo",
    "miivojevic": "Luka Milivojević",
    "miliveojevic": "Luka Milivojević",
    "ming": "Tyrone Mings",
    "munesti": "Marshall Munetsi",
    "muntesi": "Marshall Munetsi",
    "n'koulou": "Nicolas Nkoulou",
    "o'hara": "Dara O'Shea",
    "osborne": "Ben Osborn",
    "otto": "Jonny Castro",
    "ouatarra": "Dango Ouattara",
    "outtara": "Dango Ouattara",
    "pinnick": "Ethan Pinnock",
    "pires": "Lucas",
    "piters": "Erik Pieters",
    "rasmussen": "Mads Roerslev",
    "raphinia": "Raphinha",
    "reinaldo": "Reinildo Mandava",
    "rodrigo": ("rodri", "man city"),
    "royal": "Emerson",
    "rudgier": "Antonio Rüdiger",
    "saint-maximan": "Allan Saint-Maximin",
    "sanit-maximin": "Allan Saint-Maximin",
    "sar": "Pape Matar Sarr",
    "savinho": "Sávio",
    "serri": "Jean Seri",
    "soktatis": "Sokratis Papastathopoulos",
    "steipermann": "Marco Stiepermann",
    "tomkiins": "James Tomkins",
    "vestegaard": "Jannik Vestergaard",
    "wolfenden": "Luke Woolfenden",
    "worral": "Joe Worrall",
    "yarmolyuk": "Yehor Yarmoliuk",
    "yoshuida": "Maya Yoshida",
    "zanka": "Mathias Jørgensen"
}

# Maps SoFIFA name variations to the names used by FBREF.
SOFIFA_TO_FBREF = {
    "Norberto Gomes Betuncal": "beto",
    "Leonardo B. Lohner Maia": "bonatini",
    "Carlos Henrique Venancio Casimiro": "casemiro",
    "Francisco Jorge Tavares Oliveira": "chiquinho",
    "Fábio Henrique Tavares": "fabinho",
    "Fabricio Agosto Ramírez": "fabricio",
    "Fernando Luiz Rosa": "fernandinho",
    "Arnaut Danjuma Groeneveld": "Arnaut Danjuma",
    "Pierre-Emile Højbjerg": "Pierre Højbjerg",
    "Luiz Frello Filho Jorge": "jorginho",
    "José Luis Sanmartín Mato": "joselu",
    "Juan Camilo Hernández": "cucho",
    "Diogo José Teixeira da Silva": "diogo jota",
    "Francisco Femenía Far": "kiko",
    "Lucas Tolentino Coelho de Lima": "lucas paqueta",
    "Felipe Rodrigues da Silva": "morato",
    "Raphael Dias Belloli": "raphinha",
    "Rodrigo Hernández Cascante": "rodri",
    "Tote António Gomes": "toti",
    "Mahmoud Hassan": "trezeguet",
    "Vítor Machado Ferreira": "vitinha",
    "Victor da Silva": "vitinho",
}

# fmt: on


def get_all_teams(use_hyphens=False):
    """
    Get all the Premier League team names from the teams module.
    Returns a list of all the names that all the sources of this project can
    use to refer to the teams.
    If use_hyphens is True, the names will use hyphens instead of spaces.
    """
    premier_league_teams = []
    for team, data in TEAMS.items():
        if use_hyphens:
            # Use hyphens instead of spaces
            all_names = [name.replace(" ", "-") for name in data["all_names"]]
        else:
            # Use spaces instead of hyphens
            all_names = [name.replace("-", " ") for name in data["all_names"]]
        premier_league_teams.extend(all_names)
    return premier_league_teams


def get_year_to_teams(years=range(2017, 2028)):
    """
    Get a dictionary that maps the years to the teams that participated in the
    Premier League during that year.
    The years represent the start of the season.
    The returned dictionary has the following structure:
    {
        year: {
            'sports_mole_names': [list of team names as they appear in the Sports Mole URL paths],
            'all_names': [list of all the names that all the sources of this project can use to refer to the teams]
        },
        ...
    }
    """
    # dict that maps the years to the teams that participated in the Premier
    # League during that year
    year_to_teams = defaultdict(lambda: defaultdict(list))
    for year in years:
        for team, values in TEAMS.items():
            # The years in values['seasons'] represent the start of the season.
            # To get all the years that the team played in the Premier League,
            # we need to add 1 to each year to get also the end of the season.
            if year in values["seasons"].union(
                {year + 1 for year in values["seasons"]}
            ):
                year_to_teams[year]["sports_mole_names"].append(
                    values["sports_mole_name"]
                )
                year_to_teams[year]["all_names"].extend(values["all_names"])

    return year_to_teams


def unify_team_names(df, team_column):
    """
    Unify the team names in the given DataFrame column to the standardized
    names from the teams module.
    This function modifies the DataFrame in place.
    """
    for team_key, team_info in TEAMS.items():
        for name in team_info["all_names"]:
            df.loc[df[team_column].str.lower() == name, team_column] = team_key


def get_unified_team_name(team_name):
    """
    Get the unified name for a given team name.
    If the team name is not found in the PREMIER_LEAGUE_TEAMS dictionary,
    return None.
    """
    for team_key, team_info in TEAMS.items():
        if team_name.lower() in [
            name.lower() for name in team_info["all_names"]
        ]:
            return team_key
    return None


def unify_venue_names(df, venue_column):
    """
    Unify the venue names in the given DataFrame column to the standardized
    names from the teams module.
    This function modifies the DataFrame in place.
    """

    # First remove any dots from the venue names in the DataFrame
    df[venue_column] = df[venue_column].str.replace(".", "", regex=False)

    for team_key, team_info in TEAMS.items():
        if "home_venue" in team_info:
            for venue_name, venue_info in team_info["home_venue"].items():
                venue_name = venue_name.lower()
                # Replace the main venue name
                df.loc[
                    df[venue_column].str.lower() == venue_name, venue_column
                ] = venue_name
                # Replace any aliases
                if "aliases" in venue_info:
                    for alias in venue_info["aliases"]:
                        df.loc[
                            df[venue_column].str.lower() == alias.lower(),
                            venue_column,
                        ] = venue_name


def get_venues_df():
    """
    Get a DataFrame containing information about the venues.
    The DataFrame has the following columns:
    - venue: the name of the venue
    - latitude: the latitude of the venue
    - longitude: the longitude of the venue
    - team: the team that uses the venue
    - from: the date when the team started using the venue (if available)
    - to: the date when the team stopped using the venue (if available)
    """
    venues_data = []
    for team_key, team_info in TEAMS.items():
        if "home_venue" in team_info:
            for venue_name, venue_info in team_info["home_venue"].items():
                venue_entry = {
                    "venue": venue_name.lower(),
                    "latitude": venue_info["coordinates"][0],
                    "longitude": venue_info["coordinates"][1],
                    "team": team_key,
                    "from": venue_info.get("from", None),
                    "to": venue_info.get("to", None),
                }
                venues_data.append(venue_entry)
    return pd.DataFrame(venues_data)
