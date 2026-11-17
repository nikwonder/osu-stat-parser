import json
import math
import datetime
import time
from datetime import datetime as dt

default_html_structure = '''<!DOCTYPE html>
<html>
    <head>
        <meta charset="UTF-8">
        <title>Parsed osu! data - [last_update]</title>
        <style>
            body {
                font-family: sans-serif;
            }

            p {
                font-style: italic;
                padding: 5px;
            }

            td,th {
                border: 2px solid #000;
                text-align: left;
                padding: 5px;
            }

            th {
                background: #f2f2f2;
                font-weight: 700;
            }
        </style>
    </head>
    <body>
        <p>Last update: [last_update]</p>

        <table>
            <tr>
                <th>Rank</th>
                <th>Username</th>
                <th>Global rank</th>
                <th>Country rank</th>
                <th>Program score</th>
                <th>Rankings</th>
                <th>PP</th>
                <th>Accuracy</th>
                <th>Hits</th>
                <th>Extra info</th>
            </tr>

[stats_start]
            <tr>
                <th>[place]</th>
                <td>[username]</td>
                <td>[global_rank]</td>
                <td>[country_rank]</td>
                <td>[program_score]</td>
                <td>
                    SSH: [ranks_SSH] <br>
                    SS: [ranks_SS] <br>
                    SH: [ranks_SH] <br>
                    S: [ranks_S] <br>
                    A: [ranks_A] <br>
                    B: [ranks_B] <br>
                    C: [ranks_C] <br>
                    D: [ranks_D]
                </td>
                <td>[pp]</td>
                <td>[accuracy]</td>
                <td>
                    300: [count_300] <br>
                    100: [count_100] <br>
                    50: [count_50]
                </td>
                <td>
                    Country - [country] <br>
                    Play count - [play_count] <br>
                    Total played - [total_time_played] <br>
                    Join date - [join_date] <br>
                    User ID - [user_id]
                </td>
            </tr>
[stats_end]

        </table>

        <br>
        
        <table>
            <tr>
                <th>Name</th>
                <th>Highest</th>
                <th>Lowest</th>
            </tr>
            <tr>
                <td>Program score</td>
                <td>[highest_program_score] ([highest_program_score_player])</td>
                <td>[lowest_program_score] ([lowest_program_score_player])</td>
            </tr>
            <tr>
                <td>Global rank</td>
                <td>[highest_global_rank] ([highest_global_rank_player])</td>
                <td>[lowest_global_rank] ([lowest_global_rank_player])</td>
            </tr>
        </table>
    </body>
</html>'''

def validate_data(
    data:dict,
    verbose: bool = True, 
    verbose_errors: bool = True,
):
    """
    Validates data

    **Arguments:**
    - data: dictionary with the data
    - verbose: Decides whether general logs occur.
    - verbose_errors: Decides whether error logs occur.
    """

    searchall = ("players" in data)
    required = ["username"]
    if verbose:print('Checking for missing properties...')
    
    match searchall:
        case True: 
            players = len(data["players"])
            if verbose:print('Full database provided, validating each player')
        case _: 
            players = 1
            if verbose:print('Player data provided')

    missing_count = 0
    
    for a in range(players):
        for i in required: 
            if (i in data) == False: missing_count += 1

        ranks = [
            "count_rank_ssh",
            "count_rank_ss",
            "count_rank_sh",
            "count_rank_s",
            "count_rank_a",
            "count_rank_b",
            "count_rank_c",
            "count_rank_d"
        ]

        ranks_count = 0

        for r in ranks:
            if r in data: 
                ranks_count += 1

        if ranks_count == 0: missing_count += 1
        if missing_count > 0: raise KeyError(f'A player or more are missing {missing_count} properties')

def formatRank(value,format_ranks:bool=False):
    """
    Formats ranks

    **Arguments:**
    - value: value to format
    - format_ranks: internal boolean to avoid making 100 thousand if-elses. If set to false, simply returns the value
    """
    if format_ranks:
        value = int(value)
        if (value % 100) < 10 and (value % 100) > 20:
            match (value % 10):
                case 1: return (str(value) + "st")
                case 2: return (str(value) + "nd")
                case 3: return (str(value) + "rd")
                case _: return (str(value) + "th")
        else: return (str(value) + "th")
    else: return value


def formatValues(value,trunk_mode:bool,rounding:int):
    """
    Formats the values accordingly

    **Arguments:**
    - value: value to format
    - trunk_mode: trunkating mode. 1 = round to rounding, 2 = cut off to integer, anything else = just return the value
    - rounding: Determines how much to round. Only works when trunkating mode is set to 1
    """

    try: value = float(value)
    except: return value

    match trunk_mode:
        case 2: return round(float(value), rounding)
        case 1: return int(value)
        case _: return value


def formatTime(seconds):
    """
    Formats time from seconds

    **Arguments:**
    - seconds: amount of seconds to format
    """
    seconds = int(seconds)
    mins = int(seconds / 60); seconds -= mins * 60
    hrs = int(mins / 60); mins -= hrs * 60
    days = int(hrs / 24); hrs -= days * 24
    mths = int(days / 30); mths -= days * 30

    result = ""
    if mths > 0: 
        if mths % 10 == 1 and (mths > 20 or mths < 10): result += f"{mths} month "
        else: result += f"{mths} months "
    if days > 0: 
        if days % 10 == 1 and (days > 20 or days < 10): result += f"{days} day "
        else: result += f"{days} days "
    if hrs > 0: 
        if hrs % 10 == 1 and (hrs > 20 or hrs < 10): result += f"{hrs} hour "
        else: result += f"{hrs} hours "
    if mins > 0: 
        if mins % 10 == 1 and (mins > 20 or mins < 10): result += f"{mins} minute "
        else: result += f"{mins} minutes "
    if seconds > 0: 
        if seconds % 10 == 1 and (seconds > 20 or seconds < 10): result += f"{seconds} second"
        else: result += f"{seconds} seconds"

    return result

def generate_html_report(
    data:dict,
    file_name:str,
    html_structure:str,
    html_structure_type:str="text",
    css_file:str="none",
    mode:str="xt",
    use_accurate_values: any = False,
    format_ranks: bool = False,
    verbose: bool = True, 
    verbose_errors: bool = True
):
    """
    **Arguments:**
    - accurate_values: Can be an integer or a boolean. Setting it to boolean determines whether values are entirely rounded (e.g. setting it to True would change "99.7846233" to "99"). Setting it to integer determines how much it trunkates (e.g. setting it to 2 would change "99.784233" to "99.78")
    - format_ranks: Decides whether ranks are "1", "2" or "1st", "2nd"
    - verbose: Decides whether general logs occur.
    - verbose_errors: Decides whether error logs occur.
    """

    match use_accurate_values:
        case float(): 
            use_accurate_values = int(use_accurate_values)
            trunk_mode = 2
        case int(): trunk_mode = 2
        case bool(): 
            if use_accurate_values: trunk_mode = 1 
            else: trunk_mode = 0
        case _: 
            if verbose_errors:print("Invalid type!")
            return -1 

    players = data["players"]
    highest = data["highest"]
    lowest = data["lowest"]

    highest_score = highest["program_score"]
    lowest_score = lowest["program_score"]
    highest_rank = highest["global_rank"]
    lowest_rank = lowest["global_rank"]

    with open(file_name, mode) as f:
        if verbose:print(f'Creating file {file_name}')

        match html_structure_type:
            case "file": 
                temp_structure = open(html_structure, "rt")
                temp_structure_list = temp_structure.readlines()
            case "text":
                temp_structure = html_structure
                temp_structure_list = temp_structure.splitlines()

        stats_start_index = temp_structure_list.index("[stats_start]")
        stats_end_index = temp_structure_list.index("[stats_end]")
        stats_template = ""; finished_file = ""

        for i in range(stats_end_index - stats_start_index): 
            stats_template += (temp_structure_list[stats_start_index + i] + "\n")
                    
        for i in range(stats_start_index - 1): 
            finished_file += (temp_structure_list[i]  + "\n")

        for i in range(len(players)):
            stats_finished = stats_template
            player = players[i]

            stats_finished = stats_finished.replace("[place]", str(formatRank(player["rank"],format_ranks=format_ranks)))
            stats_finished = stats_finished.replace("[username]", player["username"])
            stats_finished = stats_finished.replace("[global_rank]", str(player["pp_rank"]))
            stats_finished = stats_finished.replace("[program_score]", str(formatValues(player["program_score"],trunk_mode,use_accurate_values)))
            stats_finished = stats_finished.replace("[accuracy]", str(formatValues(player["accuracy"],trunk_mode,use_accurate_values)))

            rks = [
                "count_rank_ssh", "count_rank_ss",
                "count_rank_sh", "count_rank_s",
                "count_rank_a", "count_rank_b",
                "count_rank_c", "count_rank_d"
            ]

            rank_names = ["SSH", "SS", "SH", "S", "A", "B", "C", "D"]

            for i in range(len(rks)):
                if rks[i] in player:
                    stats_finished = stats_finished.replace(
                        f"[ranks_{rank_names[i]}]", 
                        str(player[rks[i]])
                    )
                else:
                    stats_finished = stats_finished.replace(
                        f"[ranks_{rank_names[i]}]", 
                        "0"
                    )

            stats_finished = stats_finished.replace("[country]", player.get("country","Unknown"))
            stats_finished = stats_finished.replace("[user_id]", player.get("user_id","Unknown"))
            stats_finished = stats_finished.replace("[play_count]", player.get("playcount","Unknown"))
            stats_finished = stats_finished.replace("[join_date]", player.get("join_date","Unknown"))
            stats_finished = stats_finished.replace("[country_rank]", player.get("pp_country_rank","Unknown"))

            stats_finished = stats_finished.replace("[count_300]", player.get("count300","Unknown"))
            stats_finished = stats_finished.replace("[count_100]", player.get("count100","Unknown"))
            stats_finished = stats_finished.replace("[count_50]", player.get("count50","Unknown"))
            stats_finished = stats_finished.replace("[pp]", player.get("pp_raw","Unknown"))

            stats_finished = stats_finished.replace("[total_seconds_played]", player.get("total_seconds_played","Unknown"))

            if player.get("total_seconds_played",False):
                stats_finished = stats_finished.replace("[total_time_played]", formatTime(player["total_seconds_played"]))
                
            stats_finished = stats_finished.replace("[stats_start]", "")
            stats_finished = stats_finished.replace("[stats_end]", "")
            finished_file += (stats_finished + "\n")
                    
        for i in range(stats_end_index + 1, len(temp_structure_list)): 
            finished_file += temp_structure_list[i]

        finished_file = finished_file.replace("[last_update]", str(data.get("last_update","Unknown (unset)")))

        finished_file = finished_file.replace("[highest_program_score]", str(formatValues(highest_score[0],trunk_mode,use_accurate_values)))
        finished_file = finished_file.replace("[lowest_program_score]", str(formatValues(lowest_score[0],trunk_mode,use_accurate_values)))
        finished_file = finished_file.replace("[highest_global_rank]", str(highest_rank[0]))
        finished_file = finished_file.replace("[lowest_global_rank]", str(lowest_rank[0]))

        finished_file = finished_file.replace("[highest_program_score_player]", str(highest_score[1]))
        finished_file = finished_file.replace("[lowest_program_score_player]", str(lowest_score[1]))
        finished_file = finished_file.replace("[highest_global_rank_player]", str(highest_rank[1]))
        finished_file = finished_file.replace("[lowest_global_rank_player]", str(lowest_rank[1]))
                
        with open(file_name,mode) as f:
            f.write(finished_file)

def fetch_from_api(
    api_key:str,
    fetch_users:list,
    fetch_cooldown:float=2,
    save_fetched_data: bool = False,
    fetched_data_file: str = "data.json",
    verbose: bool = True, 
    verbose_errors: bool = True
):
    """
    Fetches from API if needed.

    **Arguments:**
    - api_key: osu!'s legacy API key. Unnecessary if you're using a .json file.
    - fetch_users: Can only be used if the API key is set. A list of usernames to fetch
    - fetch_cooldown: Used to avoid rate limits. The value is in seconds, and determines the interval between fetching a user. 2 by default
    - verbose: Decides whether general logs occur.
    - verbose_errors: Decides whether error logs occur.
    """
    import requests
    if not api_key: raise KeyError("No API key was given!")
    link = "https://osu.ppy.sh/api/get_user"

    data = { 
        "last_update": str(datetime.date.today()), 
        "players": [] 
    }

    for i in fetch_users:
        if fetch_cooldown > 0:
            print(f"Waiting {fetch_cooldown} seconds...")
            time.sleep(fetch_cooldown)
                
        user = requests.get(get_user, params={"k":api_key, "u":fetch_users[i]})
        if user.status_code == 200: 
            if verbose: print(f"Fetched data for {fetch_users[i]}")
        else:
            if verbose_errors: print(f"Failed to fetch data for {fetch_users[i]}. Response code: {str(user.status_code)}")
        data["players"].append(user.json()[0])
            
    
    if save_fetched_data:
        try:
            if verbose:print("Saving fetched data to file...")
            with open(fetched_data_file,"wt") as f: 
                f.write(json.dumps(datatoparse))
        except Exception as e:
            if verbose_errors:print(f"An unknown error occured. {e}")
    
    return data


def read_file_data(
    file: str = "data.json",
    verbose: bool = True, 
    verbose_errors: bool = True
):
    """
    Reads a file and outputs it as data

    **Arguments:**
    - file: .json file to read from
    - verbose: Decides whether general logs occur.
    - verbose_errors: Decides whether error logs occur.
    """
    data = {}
    with open(file,"rt") as f:
        datatoparse = f.read()
        data = json.loads(datatoparse)
        
    return data

def parse(
    data: dict,
    verbose: bool = True, 
    verbose_errors: bool = True
):
    """
    Parses the given information and ranks it.

    **Arguments:**
    - data: dictionary with the datas
    - verbose: Decides whether general logs occur.
    - verbose_errors: Decides whether error logs occur.
    """

    if verbose:print(f'Data to parse: "{data}"')

    if ("players" in data)==False:
        if verbose_errors:print("No player list was found!")
        return -1
    
    players = data["players"]
    total_players = len(players)
    last_update = data.get("last_update","Unknown (unset)")
    scores = []; globalranks = []; ranks = []; accuracies = []
    if verbose:print(f'Total players: {total_players}\nLast update: {last_update}')

    for i in range(total_players):
        player = players[i]
        
        score = 0
        validate_data(player)
        if verbose:print(f'Calculating data for player {i}')

        rk = [
            "count_rank_ssh", "count_rank_ss", "count_rank_sh",
            "count_rank_s", "count_rank_a", "count_rank_b",
            "count_rank_c", "count_rank_d"
        ]
        
        player_ranks = {}

        for r in rk:
            short_name = r.split("_")[-1]
            print(short_name)
            player_ranks[short_name] = player.get(r, 0)

        score += 5 * int(player_ranks["ssh"])
        score += 4 * int(player_ranks["ss"])
        score += 3 * int(player_ranks["sh"])
        score += 2 * int(player_ranks["s"])
        score += 1 * int(player_ranks["a"])
        score += 0.5 * int(player_ranks["b"])
        score += 0.1 * int(player_ranks["c"])

        score += 0.0001 * int(player.get("count50",0))
        score += 0.0002 * int(player.get("count100",0))
        score += 0.0005 * int(player.get("count300",0))

        if int(player.get("pp_rank",1000000)) < 1000000: 
            a = int((1000000 - int(player.get("pp_rank",1000000))) / 100000)
            if verbose:print(f"Adding {a} points because of global rank")
            score += a
            del a
        
        accuracy = float(player.get("accuracy",75))
        performance = float(player.get("pp_raw",50))
        multi = math.fabs(accuracy / 150) + math.fabs(performance / 100)
        if verbose:print(f'Program score multiplier set to {multi}')
        score = math.fabs(score * multi)

        if verbose:print(f'Total score for player {i}: {score}')
        scores.append(math.fabs(score))
        players[i]["program_score"] = math.fabs(score)

        if not player.get("pp_rank",False): player["pp_rank"] = "Unknown"
        if not player.get("accuracy",False): player["accuracy"] = "Unknown"
        
        globalranks.append(player["pp_rank"])
    
    if verbose:print('Converting global ranks to integer...')
    for i in range(len(globalranks)):
        globalranks[i] = int(globalranks[i])

    if verbose:print('Getting highest and lowest global ranks')
    highest_rank = min(globalranks)
    if verbose:print(f'Highest rank: {highest_rank}')
    lowest_rank = max(globalranks)
    if verbose:print(f'Lowest rank: {lowest_rank}')

    if verbose:print('Getting highest and lowest scores')
    highest_score = max(scores)
    if verbose:print(f'Highest score: {highest_score}')
    lowest_score = min(scores)
    if verbose:print(f'Lowest score: {lowest_score}')
    
    if verbose:print('Comparing player scores')
    for i in range(len(scores)):
        if highest_score == scores[i]:
            hrplayer = players[i]["username"]
            if verbose:print(f'Highest score belongs to player {hrplayer}')
        elif lowest_score == scores[i]:
            lrplayer = players[i]["username"]
            if verbose:print(f'Lowest score belongs to player {lrplayer}')
            
    
    if verbose:print('Comparing player global ranks')
    for i in range(len(globalranks)):
        if highest_rank == globalranks[i]:
            hgrplayer = players[i]["username"]
            if verbose:print(f'Highest rank belongs to player {hgrplayer}')
        elif lowest_rank == globalranks[i]:
            lgrplayer = players[i]["username"]
            if verbose:print(f'Lowest rank belongs to player {lgrplayer}')

    for i in range(len(scores)):
        currentrank = total_players
        if verbose:print(f'Score {i} belongs to {players[i]["username"]}')
        for a in range(len(scores)):
            if scores[i] > scores[a]:
                if verbose:print(f'Score {i}({scores[i]}) is better than score {a}({scores[a]}), making the rank higher')
                currentrank -= 1
            elif scores[i] == scores[a]:
                if verbose:print(f'Score {i}({scores[i]}) is equal to score {a}({scores[a]}), checking if it is the score\'s owner...')
                if i == a: 
                    if verbose:print('It is, skipping...')
                else:
                    if verbose:print('It isn\'t, adding 1 to the score and making rank higher to avoid placing two players on one rank')
                    scores[i] += 1
                    currentrank -= 1
            elif scores[i] < scores[a]:
                if verbose:print(f'Score {i}({scores[i]}) is worse than score {a}({scores[a]}), doing nothing')

        if verbose:print(f'Submitting the rank {currentrank} for player {i}')
        players[i]["rank"] = currentrank
        ranks.append(currentrank)

    if verbose:print('Attempting to sort arrays using players ranks')

    temp_PLAYERS = []
    temp_RANKS = sorted(ranks.copy())
    for b in range(len(ranks)):
        for a in range(len(players)):
            if str(temp_RANKS[b]) == str(players[a]["rank"]):
                temp_PLAYERS.append(players[a])

    if verbose:print(f'Sorted player list: {temp_PLAYERS}')

    new_data = {
        "last_update": last_update,
        "players": [],
        "highest": {
            "program_score": [highest_score,hrplayer],
            "global_rank": [highest_rank,hgrplayer],
        },
        "lowest": {
            "program_score": [lowest_score,lrplayer],
            "global_rank": [lowest_rank,lgrplayer]
        }
    }
    
    new_data["players"] = temp_PLAYERS.copy()
    del temp_RANKS, temp_PLAYERS
    return new_data

if __name__=="__main__":
    things = [
        {
            "name": "online",
            "dialogue": "Online operation? (Requires API key) (y/n) ",
            "type": "y/n",
            "yes": True,
            "no": False,
            "only_if": False
        },
        {
            "name": "api_key",
            "dialogue": "osu!'s legacy API key: ",
            "type": "value",
            "only_if": "online.y"
        },
        {
            "name": "users_to_fetch",
            "dialogue": "Users to fetch (e.g. \"username1,username2\", separated with a comma with no space): ",
            "type": "value",
            "only_if": "online.y"
        },
        {
            "name": "save_fetched",
            "dialogue": "Save fetched data? (y/n) ",
            "type": "y/n",
            "yes": True,
            "no": False,
            "only_if": "online.y"
        },
        {
            "name": "fetched_filename",
            "dialogue": "Name of the file: ",
            "type": "value",
            "only_if": "save_fetched.y"
        },
        {
            "name": "data_file",
            "dialogue": "Path to .json: ",
            "type": "value",
            "only_if": "online.n"
        },
        {
            "name": "trunkate",
            "dialogue": "Trunkate values? (y/n) ",
            "type": "y/n",
            "yes": True,
            "no": False,
            "only_if": False
        },
        {
            "name": "formatranks",
            "dialogue": "Format ranks? (y/n) ",
            "type": "y/n",
            "yes": True,
            "no": False,
            "only_if": False
        }
    ]

    options = {}

    for a in things:
        if a["only_if"] == False: ask = True
        else:
            b = a["only_if"].split(".")
            if b[1] == "y": c = True
            else: c = False

            if options[b[0]] == c: ask = True
            else: 
                ask = False
                match (a["type"]):
                    case "y/n": options[a["name"]] = a["no"]
                    case "value": options[a["name"]] = ""
                    case _: pass
                        

        if ask:
            u = input(a["dialogue"])
            
            match (a["type"]):
                case "y/n":
                    if u.lower() == "y": options[a["name"]] = a["yes"]
                    else: options[a["name"]] = a["no"]
                case "value": options[a["name"]] = str(u)
                case _: pass
    
    if options["online"] == True:
        players = fetch_from_api(
            api_key=options["api_key"],
            fetch_users=options["users_to_fetch"],
            fetch_cooldown=2,
            save_fetched_data=False,
            fetched_data_file="data_F.json"
        )
    else:
        players = read_file_data(options["data_file"])
    
    parsed_data = parse(
        data=players,
        verbose=True,
        verbose_errors=True
    )

    generate_html_report(
        data=parsed_data,
        file_name=f"parsed_{dt.now().strftime("%d-%m-%Y_%H-%M-%S")}.html",
        html_structure=default_html_structure,
        html_structure_type="text",
        css_file="none",
        mode="wt",
        use_accurate_values=options.get("trunkate",False)
    )