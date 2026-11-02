# HTML Structure
Structure of the file that will be used to generate the output

## Blocks
Files:
- `[JSON]` - path to the .json used for the player data
- `[CSS]` - path to the .css given earlier

Date:
- `[DATE]` - creation date
- `[DATE_TIME]` - creation date and time
- `[last_update]` - date (and time likely) when the data was last updated

Template controls:
- `[stats_start]` - start of the template
- `[stats_end]` - end of the template

Stats:
- `[place]` - user's place
- `[placeND]` - user's place with the "st", "nd" and e.t.c (e.g. "1st", "2nd")
- `[username]` - player's username
- `[ranks_SSH]`, `[ranks_SS]`, `[ranks_SH]`... - player's ranks
- `[accuracy]` - player's accuracy4
- `[program_score]` - player's program score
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