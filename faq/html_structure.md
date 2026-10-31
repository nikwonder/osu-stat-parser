# HTML Structure file
A .html file which is used as the structure for the stats.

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
- `[accuracy]` - player's accuracy
- `[program_score]` - player's program score
- `[highest_program_score]` - highest program score amongst players
- `[lowest_program_score]` - highest program score amongst players
- `[highest_rank]` - highest global rank amongst players
- `[lowest_rank]` - highest global rank amongst players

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