<h1 align=center style="font-weight: 700;">osu-stat-parser</h1>
<p align=center style="font-style: italic;">osu! player statistics parser using Python</p>

---

**<p align=center>Ever wanted to rank yourself among your friends?** Probably no, but no worries, now you can, and it's automated! <br>
Now you don't have to go through the hassle of trying to equally rank everyone and find out who's the best; it will do it for you! <br></p>

---

# How do I run it?
First - obtain the `parser.py` file from the releases (or from here).

> [!WARNING]
> The recommended python versions are 3.12 and higher.
> You might also need to install `requests` and `shutil`.

**If you're trying to do it locally:** Make a .json file with the data, use the [tutorial in the documentation](docs/player_data.md)
**If you're trying to do it via osu! API:** Ensure you have `requests` installed, or else it won't work.

Just use `parser.py` and you're good to go. The process is straightforward afterall.

---

# What does it do?
It parses the JSON with the data or fetches data using the osu! API, then generates a webpage containing a table where you and your friends are ranked.

---

# Got any questions?
Look at the [documentation](docs/README.md) or open an issue! <br>
If you found any bug - open an issue. Please be sure to submit bugs that haven't been submitted yet.

---

# How this works?
It simply parses the JSON and increments your score based on the stats. Aaand, it also compares using the global rank, and your accuracy. 
And, in case you shoved your api key into it, 
Ranks below A are unnecessary for the database, but adding them will give you a more accurate look into the ranking. (Except for D and F ranks - those don't add you anything, and F ranks aren't mentioned or used at all.)

| Rank            | Added | Hit | Added  |
|---|---|---|---|
| SSH (Silver SS) | 5     | 300 | 0.0015 |
| SS              | 4     | 100 | 0.001  |
| SH (Silver S)   | 3     | 50  | 0.0005 |
| S               | 2     |     |        |
| A               | 1     |     |        |
| B               | 0.5   |     |        |
| C               | 0.1   |     |        |
| D / F           | 0     |     |        |

| You get points | No points |
|---|---|
| The global rank is less than 1 million: +1 point for every 100000 you're past | Your global rank is more than or equal to 1 million |

Then, it divides your accuracy by 100 and adds the performance points divided by 100 to it, and uses it as a multiplier for your score
