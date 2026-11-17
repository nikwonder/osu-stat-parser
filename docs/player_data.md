# .json for player data

## Keys
Keys are mostly the keys that osu! gives from the API, but incase you're not familiar:
- `last_updated` - date when it was last updated
- `players` - a massive which contains players

**Players:**
- `username` - username
- `user_id` - user id
- `country` - country
- `pp_rank` - global rank
- `pp_country_rank` - country rank
- `accuracy` - accuracy (100 = max)
- `count_rank_ssh`, `count_rank_ss`, ... - ranks (SSH, SS, ...)
- `count300`, `count100`, `count50` - total amount of hits in beatmaps (great = 300, good = 100, meh = 50)
- `pp_raw` - performance points (pp)
- `total_seconds_played` - total seconds played
- `join_date` - account creation date and time
- `playcount` - total amount of plays

## Structure
`last_update` goes before or after `players`.

`players` is a massive containing player data, and looks like this:
```json
"players": [
    {
        // player's data here
    }, 
    {
        // another player's data here
    }
]
```

Players must contain username and at least one rank category.

## Example of the file
```json
{
    "last_updated": "03/05/2026, 12:00 PM (GMT)",
    "players": [
        {
            "username": "User1",
            "pp_rank": 1000000,
            "join_date": "2025-12-08 13:13:12",
            "country": "RU",
            "pp_country_rank": 140092,
            "accuracy": 96.7,
            "pp_raw": 350.92,
            "playcount": 6203,
            "count_rank_ssh": 10,
            "count_rank_ss": 5,
            "count_rank_sh": 2,
            "count_rank_s": 1,
            "count_rank_a": 5,
            "count_rank_b": 6,
            "count_rank_c": 1,
            "count_rank_d": 2,
            "count300": 195009,
            "count100": 34401,
            "count50": 5203,
        },
        {
            "username": "User2",
            "pp_rank": 1250000,
            "join_date": "2025-12-26 21:41:48", 
            "country": "KZ",
            "pp_country_rank": 9207,
            "accuracy": 95.2,
            "pp_raw": 293.51,
            "playcount": 5802,
            "count_rank_ssh": 6,
            "count_rank_ss": 9,
            "count_rank_sh": 4,
            "count_rank_s": 5,
            "count_rank_a": 3,
            "count_rank_b": 11,
            "count_rank_c": 7,
            "count_rank_d": 0,
            "count300": 140051,
            "count100": 27028,
            "count50": 10320,
        }
    ]
}
```