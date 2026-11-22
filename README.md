<h1 align=center style="font-weight: 700;">osu-stat-parser</h1>
<p align=center style="font-style: italic;">osu! player statistics parser (& ranker) using Python</p>

---

**Did you ever want to rank yourself among your friends in osu! and make a whole website out of it?** Probably no, but I did, so I made this. <br>

---

# How do I run it?
First - obtain the `parser.py` file from the releases (or from the source code).

> [!WARNING]
> The minimum Python versions are 3.12 and higher.
> You might also need to install `requests` and `shutil`.

**If you're trying to do it locally:** Make a .json file with the data, use the [tutorial in the documentation](docs/player_data.md)
**If you're trying to do it via osu! API:** Ensure you have `requests` installed, or else it won't work.

Just use `parser.py` and you're good to go. The process is straightforward afterall.

---

# What does it do?
It parses the JSON with the data or fetches data using the osu! API, then generates a webpage containing a table where you and your friends are ranked.

---

# How this works?
It simply parses the JSON and increments your score based on the stats. Aaand, it also compares using the global rank, and your accuracy. Ranks below A are unnecessary for the database, but adding them will give you a more accurate look into the ranking. (Except for D and F ranks - those don't add you anything, and F ranks aren't mentioned or used at all.)

| Rank            | Added |
|---|---|
| SSH (Silver SS) | 5     |
| SS              | 4     |
| SH (Silver S)   | 3     |
| S               | 2     |
| A               | 1     |
| B               | 0.5   |
| C               | 0.1   |
| D / F           | 0     |

| Hit | Added  |
|---|---|
| 300 | 0.0015 |
| 100 | 0.001  |
| 50  | 0.0005 |

| You get points | No points |
|---|---|
| The global rank is less than 1 million: +1 point for every 100000 you're past | Your global rank is more than or equal to 1 million |

Then, it divides your accuracy by 100 and adds the performance points divided by 100 to it, and uses it as a multiplier for your score

---

# Got any questions?
Look at the [documentation](docs/README.md) or open an issue! If you found any bugs - please open an issue.
