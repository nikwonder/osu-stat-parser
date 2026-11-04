import json
import math
import datetime
import time

default_html_structure = '''<!DOCTYPE html>
<html>
    <head>
        <meta charset="UTF-8">
        <title>Parsed osu! data - [last_update]</title>
        <link rel="stylesheet" type="text/css" href="[CSS]">
    </head>
    <body>
        <p>Last update: [last_update]</p>

        <table border="2px">
            <tr>
                <th>Rank</th>
                <th>Username</th>
                <th>Global rank</th>
                <th>Program score</th>
                <th>Rankings</th>
                <th>Accuracy</th>
            </tr>

[stats_start]
            <tr>
                <th>[place]</th>
                <td>[username]</td>
                <td>[global_rank]</td>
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
                <td>[accuracy]</td>
            </tr>
[stats_end]

        </table>

        <br>
        
        <table border="2px">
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

def parse(
    data: str = "data.json", 
    create_file: bool = True, 
    file_name: str = "parsed.html", 
    html_structure: str = "none",
    html_structure_type: str = "text",
    css_file: str = "none",
    verbose: bool = True, 
    api_key: str = "none", 
    use_accurate_values: any = False,
    fetch_users = [], 
    fetch_cooldown: float = 2,
    save_fetched_data: bool = False,
    fetched_data_file: str = "data.json",
    format_ranks: bool = False,
    clean_pycache: bool = True
):
    """
    Parses the given information and ranks it.

    ## Data
    .json file with the player data. Unnecessary if you're using the API.

    ## Create file, file name, HTML structure CSS file & accurate score
    Decides whether to create the file, how to name it, which .html file use as a structure, which style file to use and whether to use exact program score instead of the rounded one.
    **HTML structure** is the path to the .html file with the structure from the FAQ.
    **CSS file** is the path to the .css file with the styles given. Unnecessary with a custom HTML structure, but can be still used.

    ## Verbose
    Decides whether logs occur or not.

    ## API key
    osu!'s legacy API key. Unnecessary if you're using a .json file.

    ## Use accurate values
    Can be an integer or a boolean.
    Setting it to boolean determines whether values are entirely rounded (e.g. setting it to True would change "99.7846233" to "99")
    Setting it to integer determines how much it trunkates (e.g. setting it to 2 would change "99.784233" to "99.78")

    ## Fetch users
    Can only be used if the API key is set. Otherwise, it does nothing

    ## Fetch cooldown
    Used to avoid rate limits. 
    The value is in seconds, and determines the interval between fetching a user. 2 by default
    **Must be positive to work**

    ## Format ranks
    Decides whether ranks are "1", "2" or "1st", "2nd"

    ## Clean pycache
    Decides whether to clean the pycache directory that might appear.
    """

    if html_structure == "none": html_structure = default_html_structure
    match type(use_accurate_values):
        case float: 
            use_accurate_values = int(use_accurate_values)
            trunk_mode = 2
        case int: trunk_mode = 2
        case bool: 
            if use_accurate_values: trunk_mode = 1 
            else: trunk_mode = 0
        case _: 
            print("Invalid type!")
            return -1

    if api_key==None or api_key.lower()=="none":
        if verbose:print(f'No api_key set. Using local database...')
        file = open(data)
        datatoparse = file.read()
        part1 = json.loads(datatoparse)
        online = False
    else:
        if verbose:print(f'api_key was set. Attempting to fetch users from the list "fetch_users"...')
        try:
            import requests; get_user = "https://osu.ppy.sh/api/get_user"
            datatoparse = { "last_update": str(datetime.date.today()), "players": [] }

            for i in range(len(fetch_users)):
                if fetch_cooldown > 0:
                    print(f"Waiting {fetch_cooldown} seconds...")
                    time.sleep(fetch_cooldown)
                
                user = requests.get(get_user, params={"k":api_key, "u":fetch_users[i]})
                if user.status_code == 200: 
                    if verbose: print(f"Fetched data for {fetch_users[i]}")
                else:
                    if verbose: print(f"Failed to fetch data for {fetch_users[i]}. Response code: {str(user.status_code)}")
                datatoparse["players"].append(user.json()[0])
            
            part1 = datatoparse
            online = True

            if save_fetched_data:
                try:
                    if verbose:print("Saving fetched data to file...")
                    with open(fetched_data_file,"w") as f: 
                        f.write(datatoparse)
                except:
                    if verbose:print("An unknown error occured.")
                    return -1
        except ImportError:
            if verbose:print("You likely don't have requests installed, or it wasn't found. Using local database...")
            
            online = False
            if data != "none":
                file = open(data)
                datatoparse = file.read()
                part1 = json.loads(datatoparse)
            else:
                if verbose:print("No local database was provided!")
                return -1
            
        except Exception as e:
            if verbose:print(f"An unknown error occured while trying to fetch data: {e}")
            return -1

    required = ["accuracy", "pp_rank", "username"]; 
    if verbose:print(f'Data to parse: "{part1}"')

    if ("players" in part1)==False:
        if verbose:print("You're either using an invalid database or your database isn't using the right property names. Please ensure you have a valid player list.")
        return -1
    
    players = part1["players"]
    total_players = len(players)
    if ("last_update" in part1) == True: last_update = part1["last_update"]
    else: last_update = 'Unknown (not set)'
    scores = []; globalranks = []; ranks = []; accuracies = []

    def checkForMissing(part):
        if verbose:print('Checking for missing properties...')

        missing_count = 0
        for i in range(len(required)): 
            if (required[i] in part) == False: missing_count += 1
        
        if missing_count > 0:
            if verbose:print(f'Not enough properties, missing {missing_count} properties')
            return -1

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

        for r in range(len(ranks)):
            if ranks[r] in player: 
                ranks_count += 1

        if ranks_count == 0:
            if verbose:print("You need to have at least one rank category.")
            return -1

    if verbose:print(f'Total players: {total_players}\nLast update: {last_update}')

    def formatRank(rank):
        if format_ranks:
            rank = int(rank)
            
            match (rank % 10):
                case 1: return (str(rank) + "st")
                case 2: return (str(rank) + "nd")
                case 3: return (str(rank) + "rd")
                case _: return (str(rank) + "th")
        else:
            return rank

    def formatValues(value):
        match trunk_mode:
            case 2: return round(value, use_accurate_values)
            case 1: return int(value)
            case _: return value

    for i in range(total_players):
        player = players[i]
        
        score = 0; checkForMissing(player)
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

        score += 10 * int(player_ranks["ssh"])
        score += 8 * int(player_ranks["ss"])
        score += 6 * int(player_ranks["sh"])
        score += 4 * int(player_ranks["s"])
        score += 2 * int(player_ranks["a"])
        score += 0.5 * int(player_ranks["b"])
        score += 0.1 * int(player_ranks["c"])

        if int(player["pp_rank"]) < 1000000: 
            a = int((1000000 - int(player["pp_rank"])) / 100000)
            if verbose:print(f"Adding {a} points because of global rank")
            score += a
            del a
        
        accuracy = float(player["accuracy"])
        multi = math.fabs(accuracy / 10)
        if verbose:print(f'Program score multiplier set to {multi}')
        score = math.fabs(score * multi)

        if verbose:print(f'Total score for player {i}: {score}')
        scores.append(math.fabs(score))
        globalranks.append(player["pp_rank"])
        accuracies.append(player["accuracy"])
    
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
        ranks.append(currentrank)

    if verbose:print('Attempting to sort arrays using players ranks')
    temp_PLAYERS = []; temp_GLOBALRANKS = []; temp_SCORES = []; temp_ACCURACIES = []
    temp_RANKS = sorted(ranks.copy())
    print(ranks)
    for b in range(len(ranks)):
        for a in range(len(ranks)):
            if str(temp_RANKS[b]) == str(ranks[a]):
                temp_SCORES.append(scores[a])
                temp_PLAYERS.append(players[a])
                temp_ACCURACIES.append(accuracies[a])
                temp_GLOBALRANKS.append(globalranks[a])

    if verbose:print(f'Sorted player list: {temp_PLAYERS}')
    print(temp_RANKS)

    ranks = temp_RANKS.copy()
    scores = temp_SCORES.copy()
    players = temp_PLAYERS.copy()
    ranks = temp_RANKS.copy()
    accuracies = temp_ACCURACIES.copy()
    globalranks = temp_GLOBALRANKS.copy()

    del temp_RANKS
    del temp_SCORES
    del temp_PLAYERS
    del temp_ACCURACIES
    del temp_GLOBALRANKS

    def create(mode="xt"):
        with open(file_name, mode) as f:
            if verbose:print(f'Creating file {file_name}')

            try:
                match html_structure_type:
                    case "file": 
                        temp_structure = open(html_structure, "rt")
                        temp_structure_list = temp_structure.readlines()
                    case "text":
                        temp_structure = html_structure
                        temp_structure_list = temp_structure.splitlines()
            except:
                if verbose: print("An unknown error occured")
                return -1

            try:
                stats_start_index = temp_structure_list.index("[stats_start]")
                stats_end_index = temp_structure_list.index("[stats_end]")
                stats_template = ""; finished_file = ""

                for i in range(stats_end_index - stats_start_index): 
                    stats_template += (temp_structure_list[stats_start_index + i] + "\n")
                    
                for i in range(stats_start_index - 1): 
                    finished_file += (temp_structure_list[i]  + "\n")

                for i in range(len(players)):
                    stats_finished = stats_template

                    stats_finished = stats_finished.replace("[place]", str(formatRank(ranks[i])))
                    
                    stats_finished = stats_finished.replace("[username]", players[i]["username"])
                    stats_finished = stats_finished.replace("[global_rank]", str(globalranks[i]))
                    
                    if use_accurate_score == False: scr = str(int(scores[i]))
                    else: scr = str(scores[i])
                    
                    stats_finished = stats_finished.replace("[program_score]", str(formatValues(scr)))
                    stats_finished = stats_finished.replace("[accuracy]", str(formatValues(accuracies[i])))
                    player = players[i]


                    # i am sorry in advance. i just don't know
                    # HOLD UP I HAVE AN IDEA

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

                    stats_finished = stats_finished.replace("[stats_start]", "")
                    stats_finished = stats_finished.replace("[stats_end]", "")
                    finished_file += (stats_finished + "\n")
                    
                for i in range(stats_end_index + 1, len(temp_structure_list)): 
                    finished_file += temp_structure_list[i]

                finished_file = finished_file.replace("[last_update]", str(last_update))

                finished_file = finished_file.replace("[highest_program_score]", str(formatValues(highest_score)))
                finished_file = finished_file.replace("[lowest_program_score]", str(formatValues(lowest_score)))
                finished_file = finished_file.replace("[highest_global_rank]", str(highest_rank))
                finished_file = finished_file.replace("[lowest_global_rank]", str(lowest_rank))

                finished_file = finished_file.replace("[highest_program_score_player]", str(hrplayer))
                finished_file = finished_file.replace("[lowest_program_score_player]", str(lrplayer))
                finished_file = finished_file.replace("[highest_global_rank_player]", str(hgrplayer))
                finished_file = finished_file.replace("[lowest_global_rank_player]", str(lgrplayer))
                
            except Exception as e:
                if verbose:print(f"Either not enough permissions, or a weird error occured. {e}")
                return -1
                
            try:
                with open(file_name,mode) as f:
                    f.write(finished_file)
            except:
                if verbose:print("An unknown error occured.")
                return -1

            del temp_structure
            del temp_structure_list
            del stats_start_index
            del stats_end_index
            del stats_template
            del finished_file
            del stats_finished                
    
    if create_file == True:
        try:
            create("xt")
        except FileExistsError:
            if verbose:print('File exists, opening in "wt" mode')
            create("wt")
        except PermissionError:
            if verbose:print("Not enough permissions.")
            return -1
        except Exception as e:
            if verbose:print(f"Failed to open file due to an unknown error. {e}")
            return -1

    if clean_pycache==True:
        try:
            import shutil
            if verbose:print(f'clean_pycache is set to True, removing pycache directory...')
            shutil.rmtree("__pycache__")
        except PermissionError:
            if verbose:print("Not enough permissions.")
        except ImportError:
            if verbose:print("Failed to remove directory. Ensure you have shutil installed.")
        except FileNotFoundError:
            if verbose:print("pycache wasn't created - nothing to clean")
        except:
            if verbose:print("Failed to remove directory due to an unknown error.")

    return 1

if __name__=="__main__":
    a = input("Fetch data online? (y/n) ")
    if a.lower()=="y": 
        key = input("\nEnter your legacy api key: ")

        print('''
Enter usernames to fetch, separated by a comma (without any spaces before or after the comma)
Your input would look something like this: user1,user2,user3''')
        users_to_fetch = input("Users to fetch: ")
        fetch = users_to_fetch.split(",",-1)
        data_file = "none"

        print('''
Enter the cooldown between fetching. The value is float and is measured in seconds
2 is default''')
        fetchwait = input("Cooldown: ")
        if fetchwait == "": fetchwait = 2
        else: fetchwait = float(fetchwait)

        a = input("\nSave fetched data for future use? (y/n) ")
        if a.lower() == "y": savefetched = True
        else: savefetched = False

        sfn = input("\nName for the data file (empty for default): ")
        if sfn == "": sfn = "data.json" 
    else: 
        key = None; fetch = []; fetchwait = 2
        data_file = input("\nEnter the path to the .json file: ")
        if data_file == "": data_file = "data.json" 

    fn = input("\nName for the .html file (empty for default): ")
    if fn == "": fn = "parsed.html" 

    a = input("\nTrunkate values? (y/n) ")
    if a.lower() == "y": 
        a = input("\nHow much? (0 for full trunkate) ")
        if a.lower() == "0": accurate = True
        else: accurate = int(a)
    else: accurate = False

    a = input("\nFormat ranks? (from \"1\" to \"1st\", e.t.c.) (y/n) ")
    if a.lower() == "y": formatranks = True
    else: formatranks = False

    a = input("\nClean pycache? (y/n) ")
    if a.lower() == "y": cleanpyc = True
    else: cleanpyc = False

    parse(
        data=data_file,
        create_file=True,
        file_name=fn,
        verbose=True,
        api_key=key,
        use_accurate_values=accurate,
        fetch_users=fetch,
        fetch_cooldown=fetchwait,
        save_fetched_data=savefetched,
        fetched_data_file=sfn,
        format_ranks=formatranks,
        clean_pycache=cleanpyc
    )