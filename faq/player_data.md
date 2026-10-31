# .json for player data

## Keys
Keys are mostly the keys that osu! gives from the API, but incase you're not familiar:
- `username` - player's username
- `accuracy` - player's accuracy (100 = max)
- `count_rank_ssh`, `count_rank_ss`, ... - player's ranks (SSH, SS, ...)
- `last_updated` - date when it was last updated
- `players` - a massive which contains players

## Structure
`last_update` goes before `players`.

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

## Example of the file
```json
{
    "last_updated": "03/05/2026, 12:00 PM (GMT)",
    "players": [
        {
            "username": "User1",
            "pp_rank": 1000000,
            "accuracy": 96.7,
            "count_rank_ssh": 10,
            "count_rank_ss": 5,
            "count_rank_sh": 2,
            "count_rank_s": 1,
            "count_rank_a": 5,
            "count_rank_b": 6,
            "count_rank_c": 1,
            "count_rank_d": 2    
        },
        {
            "username": "User2",
            "pp_rank": 1250000,
            "accuracy": 95.2,
            "count_rank_ssh": 6,
            "count_rank_ss": 9,
            "count_rank_sh": 4,
            "count_rank_s": 5,
            "count_rank_a": 3,
            "count_rank_b": 11,
            "count_rank_c": 7,
            "count_rank_d": 0    
        }
    ]
}
```