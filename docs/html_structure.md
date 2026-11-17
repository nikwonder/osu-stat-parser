# HTML Structure
Structure of the file that will be used to generate the output

## Blocks
Files:
- `[JSON]` - path to the .json used for the player data
- `[CSS]` - path to the .css given earlier

Date:
- `[DATE]` - creation date
- `[DATE_TIME]` - creation date and time
- `[last_update]` - date (w/ or w/out time) when the data was last updated

Template controls:
- `[stats_start]` - start of the template
- `[stats_end]` - end of the template

Information (if provided):
- `[username]` - player's username **(required)**
- `[user_id]` - player's user id
- `[country]` - player's country
- `[play_count]` - player's play count
- `[join_date]` - player's join date
- `[total_time_played]` - player's total play time
- `[total_seconds_played]` - player's total play time in seconds

Stats:
- `[place]` - user's place
- `[ranks_SSH]`, `[ranks_SS]`, `[ranks_SH]`... - player's ranks
- `[accuracy]` - player's accuracy
- `[global_rank]` - player's global rank
- `[country_rank]` - player's country rank *(if provided)*
- `[program_score]` - player's program score
- `[pp]` - player's performance points *(if provided)*
- `[count_300]` - player's amount of hits that granted 300 points
- `[count_100]` - player's amount of hits that granted 100 points
- `[count_50]` - player's amount of hits that granted 50 points

Highest/Lowest:
- `[highest_program_score]` - highest program score amongst players
- `[lowest_program_score]` - lowest program score amongst players
- `[highest_global_rank]` - highest global rank amongst players
- `[lowest_global_rank]` - lowest global rank amongst players
- `[highest_program_score_player]` - player with the highest program score amongst others
- `[lowest_program_score_player]` - player with the lowest program score amongst others
- `[highest_global_rank_player]` - player with the highest global rank amongst others
- `[lowest_global_rank_player]` - player with the lowest global rank amongst others

## Example code
```html
<!DOCTYPE html>
<html>
    <head>
        <meta charset="UTF-8">
        <title>[DATE]</title>
        <link rel="stylesheet" type="text/css" href="[CSS]">
    </head>
    <body>
        <p>JSON used: [JSON]</p>

[stats_start]
        <h1>[place] - [username]</h1>
        <p>[ranks_SSH] SSH, [ranks_SS] SS, [ranks_SH] SH, [ranks_S] S, [ranks_A] A, [ranks_B] B, [ranks_C] C, [ranks_D] D</p>
        <p>[program_score]</p>
[stats_end]
    </body>
</html>
```