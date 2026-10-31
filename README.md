<h1 align=center style="font-weight: bold;">osu!Parser</h1>
<p align=center style="font-style: italic;">osu! stats parser using Python requests</p>

---

**<p align=center>Ever wanted to rank yourself among your friends?** Probably no, but no worries, now you can, and it's automated! <br>
Now you don't have to go through the hassle of trying to equally rank everyone and find out who's the best; it will do it for you! <br></p>

---
# How do I run it?
First - obtain the `parser.py` file from the releases.

**If you're trying to do it locally:** Make a .json file with the data, for reference you can use the [tutorial in the FAQ](faq/player_data.md)
**If you're trying to do it via osu! API:** Ensure you have `requests` installed, or else it won't work!

Just use `parser.py` and you're good to go. The process is straightforward afterall.

---
# What does it do?
It parses the JSON with the data or fetches data using the osu! API, then generates a webpage containing a table where you and your friends are ranked.

---
# How this works?
It simply parses the JSON and increments your score based on the stats. Aaand, it also compares using the global rank, and your accuracy. 
And, in case you shoved your api key into it, 
Ranks below A are unnecessary for the database, but adding them will give you a more accurate look into the ranking. (Except for D and F ranks - those don't add you anything, and F ranks aren't mentioned or used at all.)

| Rank            | Added |
|---|---|
| SSH (Silver SS) | 10    |
| SS              | 8     |
| SH (Silver S)   | 6     |
| S               | 4     |
| A               | 2     |
| B               | 0.5   |
| C               | 0.1   |
| D / F           | 0     |

| You get points | No points | You lose points |
|---|---|---|
| The global rank is less than 1 million | Your global rank is more than or equal to 1 million | Your global rank is more than 2 million. |

The accuracy is trickier. It uses your accuracy percent, divides it by 10, and the result is used as the multiplier.

---
# Q&A
Answering some questions that might pop in your head

**Q:** Are you going to publish it as a package? <br>
**A:** No. I see no reason to publish it as a package, as it isn't something that can be used massively.

**Q:** How do I create my own JSON? <br>
**A:** There's no wiki yet, so you can lean onto the included data.json and modify the way you want.

**Q:** Are B, C or D ranks necessary in the JSON? <br>
**A:** No, but they can help you count more accurately. At least one rank category is required, though. **F's don't count.**