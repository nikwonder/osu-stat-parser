import json
import math
import datetime
import time

def parse(
    data: str = "data.json", 
    create_file: bool = True, 
    file_name: str = "parsed.html", 
    html_structure: str = "none", 
    css_file: str = "none", 
    use_accurate_score: bool = False, 
    verbose: bool = True, 
    api_key: str = "none", 
    fetch_users = [], 
    fetch_cooldown: float = 2,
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

    if api_key==None or api_key.lower()=="none":
        if verbose:print(f'No api_key set. Using local database...')
        file = open(data)
        datatoparse = file.read()
        part1 = json.loads(datatoparse)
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
                if user.status_code == 200 and verbose: print(f"Fetched data for {fetch_users[i]}")
                datatoparse["players"].append(user.json()[0])
            
            part1 = datatoparse
        except ImportError:
            if verbose:print("You likely don't have requests installed, or it wasn't found. Using local database...")
            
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
    scores = []; globalranks = []; playersNames = []; ranks = []; accuracies = []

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
            if (ranks[r] in player) == True: 
                ranks_count += 1

        if ranks_count == 0:
            if verbose:print("You need to have at least one rank category.")
            return -1

    if verbose:print(f'Total players: {total_players}\nLast update: {last_update}')

    def formatRank(rank):
        rank = int(rank)
        
        match (rank % 10):
            case 1: return (str(rank) + "st")
            case 2: return (str(rank) + "nd")
            case 3: return (str(rank) + "rd")
            case _: return (str(rank) + "th")

    for i in range(total_players):
        player = players[i]
        
        score = 0; checkForMissing(player)
        if verbose:print(f'Calculating data for player {i}')

        if ("count_rank_ssh" in player) == True: ssh = player['count_rank_ssh']
        else: ssh = 0
        if ("count_rank_ss" in player) == True: ss = player['count_rank_ss']
        else: ss = 0
        if ("count_rank_sh" in player) == True: sh = player['count_rank_sh']
        else: sh = 0
        if ("count_rank_s" in player) == True: s = player['count_rank_s']
        else: s = 0
        if ("count_rank_a" in player) == True: a = player['count_rank_a']
        else: a = 0

        score += 10 * int(ssh); score += 8 * int(ss)
        score += 6 * int(sh); score += 4 * int(s)
        score += 2 * int(a)
        if ("count_rank_b" in player) == True: 
            score += 0.5 * (player["count_rank_b"])
            if verbose:print(f'Database contains B ranks')
        else: b = 0

        if ("count_rank_c" in player) == True: 
            score += 0.1 * (player["count_rank_c"])
            if verbose:print(f'Database contains C ranks')
        else: c = 0

        if ("count_rank_d" in player) == False: d = 0

        if (
            ssh == 0 and 
            ss == 0 and 
            sh == 0 and 
            s == 0 and 
            a == 0 and 
            b == 0 and 
            c == 0
        ) == True:
            if verbose:print("Warning: No ranks that grant points were found.")
            if d == 0:
                if verbose:print("No valid ranks were found.")
                return -1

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
        playersNames.append(player["username"])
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
        if verbose:print(f'Score {i} belongs to {playersNames[i]}')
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

            if html_structure == "none":
                f.write(f'''<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Parsed osu! player data - {last_update}</title>
        <link type="text/css" rel="stylesheet" href="{css_file}">
    </head>
    <body>
        <p>Last update: {last_update}</p>
        <table border="2px" style="padding:2px;">
            <thead>
                <tr>
                    <th>Rank</th>
                    ''')
                if format_ranks:
                    for i in range(len(ranks)): f.write(f'''<th>{formatRank(ranks[i])}</th>
                    ''')
                else:
                    for i in range(len(ranks)): f.write(f'''<th>{ranks[i]}</th>
                    ''')
                f.write('''
                </tr>
            </thead>
            <tbody>
                <tr>
                    <th>Username</th>
                    ''')
                for i in range(total_players): f.write(f'''<td>{players[i]["username"]}</td>
                    ''')
                f.write('''
                </tr>
                <tr>
                    <th>Global rank</th>
                    ''')
                for i in range(total_players): f.write(f'''<td>{globalranks[i]}</td>
                    ''')
                f.write('''
                </tr>
                <tr>
                    <th>Program score</th>
                    ''')
                for i in range(total_players): 
                    if use_accurate_score == False: scr = str(int(scores[i]))
                    else: scr = str(scores[i])
                    f.write(f'''<td>{scr}</td>
                    ''')
                
                f.write('''
                </tr>
                <tr>
                    <th>Rankings</th>
                    ''')
                
                for i in range(total_players):
                    player = players[i]
                    print(player)
                    
                    f.write('''<td>
                        ''')
                    if ("count_rank_ssh" in player) == True: f.write(f'SSH: {player["count_rank_ssh"]}')
                    if ("count_rank_ss" in player) == True: f.write(f'<br>SS: {player["count_rank_ss"]}')
                    if ("count_rank_sh" in player) == True: f.write(f'<br>SH: {player["count_rank_sh"]}')
                    if ("count_rank_s" in player) == True: f.write(f'<br>S: {player["count_rank_s"]}')
                    if ("count_rank_a" in player) == True: f.write(f'<br>A: {player["count_rank_a"]}')
                    if ("count_rank_b" in player) == True: f.write(f'<br>B: {player["count_rank_b"]}')
                    if ("count_rank_c" in player) == True: f.write(f'<br>C: {player["count_rank_c"]}')
                    if ("count_rank_d" in player) == True: f.write(f'<br>D: {player["count_rank_d"]}')
                    f.write('''</td>
                    ''')
                
                f.write('''
                </tr>
                <tr>
                    <th>Accuracies</th>
                    ''')
                for i in range(total_players):
                    f.write(f'''<td>{accuracies[i]}</td>
                    ''')
                if verbose:print(f'Finishing file {file_name}')
                f.write(f'''
                </tr>
            </tbody>
        </table>
        <br>
        <p>
            Highest Program score: {str(int(highest_score))} ({str(hrplayer)})<br>
            Lowest Program score: {str(int(lowest_score))} ({str(lrplayer)})
        </p>
        <p>
            Highest Global rank: {str(highest_rank)} ({str(hgrplayer)})<br>
            Lowest Global rank: {str(lowest_rank)} ({str(lgrplayer)})
        </p>
    </body>
</html>''')
            else:
                try:
                    TEMP_A = open(html_structure, "rt")
                except:
                    if verbose: print("No file was found or not enough permissions. In worse case, it's an error you can't get under normal circumstances.")
                    return -1
                
                TEMP_B = TEMP_A.readlines()

                try:
                    TEMP_C = TEMP_B.index("[stats_start]")
                    TEMP_D = TEMP_B.index("[stats_end]")
                    TEMP_E = ""; TEMP_F = ""

                    for i in range(TEMP_D - TEMP_C): 
                        TEMP_E += (TEMP_B[TEMP_C + i] + "\n")
                    
                    for i in range(TEMP_C - 1): 
                        TEMP_F += (TEMP_B[i]  + "\n")

                    for i in range(len(players)):
                        TEMP_G = TEMP_E
                        if format_ranks: TEMP_G = TEMP_G.replace("[rank]", str(formatRank(ranks[i])))
                        else: TEMP_G = TEMP_G.replace("[rank]", str(ranks[i]))
                        TEMP_G = TEMP_G.replace("[username]", players[i]["username"])
                        TEMP_G = TEMP_G.replace("[globalrank]", str(globalranks[i]))
                        if use_accurate_score == False: scr = str(int(scores[i]))
                        else: scr = str(scores[i])
                        TEMP_G = TEMP_G.replace("[programscore]", scr)
                        TEMP_G = TEMP_G.replace("[accuracy]", str(accuracies[i]))
                        player = players[i]

                        if ("count_rank_ssh" in player) == True: TEMP_G = TEMP_G.replace("[ranks_SSH]", str(player["count_rank_ssh"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_SSH]", "0")
                        
                        if ("count_rank_ss" in player) == True: TEMP_G = TEMP_G.replace("[ranks_SS]", str(player["count_rank_ss"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_SS]", "0")
                        
                        if ("count_rank_sh" in player) == True: TEMP_G = TEMP_G.replace("[ranks_SH]", str(player["count_rank_sh"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_SH]", "0")
                        
                        if ("count_rank_s" in player) == True: TEMP_G = TEMP_G.replace("[ranks_S]", str(player["count_rank_s"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_S]", "0")
                        
                        if ("count_rank_a" in player) == True: TEMP_G = TEMP_G.replace("[ranks_A]", str(player["count_rank_a"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_A]", "0")

                        if ("count_rank_b" in player) == True: TEMP_G = TEMP_G.replace("[ranks_B]", str(player["count_rank_b"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_B]", "0")
                        
                        if ("count_rank_c" in player) == True: TEMP_G = TEMP_G.replace("[ranks_C]", str(player["count_rank_c"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_C]", "0")
                        
                        if ("count_rank_d" in player) == True: TEMP_G = TEMP_G.replace("[ranks_D]", str(player["count_rank_d"]))
                        else: TEMP_G = TEMP_G.replace("[ranks_D]", "0")

                        TEMP_G = TEMP_G.replace("[stats_start]", "")
                        TEMP_G = TEMP_G.replace("[stats_end]", ""); TEMP_F += (TEMP_G + "\n")
                    
                    for i in range(TEMP_D + 1, len(TEMP_B)): TEMP_F.append(TEMP_B[i])

                    TEMP_F = TEMP_F.replace("[highest_program_score]",highest_score)
                    TEMP_F = TEMP_F.replace("[lowest_program_score]",lowest_score)
                    TEMP_F = TEMP_F.replace("[highest_global_rank]",highest_rank)
                    TEMP_F = TEMP_F.replace("[lowest_global_rank]",lowest_rank)

                    TEMP_F = TEMP_F.replace("[highest_program_score_player]",hrplayer)
                    TEMP_F = TEMP_F.replace("[lowest_program_score_player]",lrplayer)
                    TEMP_F = TEMP_F.replace("[highest_global_rank_player]",hgrplayer)
                    TEMP_F = TEMP_F.replace("[lowest_global_rank_player]",lgrplayer)
                except ValueError:
                    if verbose:print("Invalid HTML structure! Please refer to the FAQ for making your own HTML structure.")
                    return -1
                except:
                    if verbose:print("Either not enough permissions, or a weird error occured.")
                    return -1
                
                try:
                    with open(file_name,"xr") as f:
                        f.write(TEMP_F)
                except:
                    if verbose:print("An unknown error occured.")
                    return -1

                del TEMP_A, TEMP_B, TEMP_C, TEMP_D, TEMP_E, TEMP_F, TEMP_G                
    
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

    else: 
        key = None; fetch = []
        data_file = input("\nEnter the path to the .json file: ")
        if data_file == "": data_file = "data.json" 

    fn = input("\nName for the .html file: ")
    if fn == "": fn = "parsed.html" 

    a = input("\nUse accurate program score? (y/n) ")
    if a.lower() == "y": accurate = True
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
        use_accurate_score=accurate,
        verbose=True,
        api_key=key,
        fetch_users=fetch,
        fetch_cooldown=fetchwait,
        format_ranks=formatranks,
        clean_pycache=cleanpyc
    )