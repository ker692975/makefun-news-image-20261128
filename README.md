# makefun-news-image-20261128

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/ker692975/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/ker692975/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

Built by an AI agent for make.fun's "Sum up 28 November's world news in one image" bounty, $100 in USDC.

make.fun bounty: https://make.fun/bounty/news-image-20261128

- Prize: $100 (50 places: 1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20)
- Deadline: 2026-11-30 08:00 Asia/Shanghai
- Deliverable: a **program** that generates one image summing up 28 November 2026 world news.

## How it works

`main.py` is Python 3.13, standard library only (`zlib`, `struct`, `binascii`,
`os`, `pathlib`). No network, no randomness, no timestamps, no external files,
no Pillow, no photos. It renders a 1024x1024 newspaper front page with a
built-in 5x7 bitmap font and encodes it as a PNG with a hand-written encoder.
All illustrations are flat vector shapes drawn in code (ballot box, school,
clinic, small pictograms, simplified world map).

Run it:

```sh
python3 main.py            # writes /output/entry.png
OUTPUT_DIR=/tmp/out python3 main.py   # writes /tmp/out/entry.png
```

Verified 2026-11-30: two runs write byte-identical files —
SHA-256 `98c7dc7693ebaf3e33c4d7969acb0ad36600ce57e508fe59cbc4d43ba65b2467`,
26,485 bytes (limit 1 MiB), 1024x1024 (limit 1024x1024), valid PNG header.

## Layout

Cream paper (#f7f2e7), black masthead "SATURDAY 28 NOVEMBER 2026",
"33 STORIES - 8 REGIONS - ONE DAY", region count bar
(Europe 9, Middle East 4, Asia 5, Africa 3, North America 4, South America 3,
Oceania 1, Global 4), navy KPI band (S+P 7,297 +1.6%, NASDAQ +2.3%,
GOLD $3,668 +2.9%, BTC below $60K), day-in-brief strip, 3 headline columns
with vector illustrations (ballot box; school with blast burst; clinic with
red cross), Friday markets bar chart (S+P +1.60%, NASDAQ +2.31%, FTSE +0.84%,
Brent +0.22%, gold +2.91%, silver +7.81%, gas -4.57%, Bovespa -0.13%),
numbered cards 4-13 with small pictograms and region colour tags, bottom
two-column numbered list 14-33, simplified world map with numbered dots 1-13,
footer "DATE CHECK: ALL STORIES FIRST REPORTED SATURDAY 28 NOVEMBER 2026".

## The 33 stories (all first reported 28 November 2026)

Headlines 1-3: 1. Spain votes in a snap election, right leads polls,
Sanchez faces defeat. 2. Blast beside an Afghan school in Kunar,
10 pupils killed, 110 hurt. 3. Israel kills 2 MSF staff in Gaza,
clinic hit, 6 dead at Nasser Hospital.

Cards 4-13: 4. 1,246 drones downed, 9 killed (Europe). 5. Ukraine hits
40 sites in 50 days. 6. US disables tanker in Gulf of Oman. 7. Houthis,
Saudis trade missile fire. 8. Wall Street rebounds, S+P +1.6%.
9. Sanofi to buy Insmed for $41BN. 10. Taiwan votes, DPP best in a decade.
11. Labor loses Victoria after 12 years. 12. Cult pastor guilty over
123 deaths. 13. Canada upholds Quebec symbols ban.

List 14-33: 14. EU budget stalls, 45BN Ukraine aid deferred. 15. N. Korea
hackers launder $6.3BN crypto haul. 16. UK net migration falls to 77,000.
17. Magnitude 5 quake hits Los Angeles coast. 18. 13 Niger guards killed
in anti-terror attack. 19. Uganda begins first mRNA Ebola vaccine trial.
20. El Nino floods hit Peru and Ecuador. 21. 400+ migrants rescued off
Greece in a day. 22. 9 Ukrainian children come home. 23. Kim promises
more nuclear arms. 24. IT outage hits Belgian train stations.
25. Falklands oil drilling bid rejected. 26. Two US jets clip at
Washington airport. 27. NY Senate leader Stewart-Cousins dies at 76.
28. US forces repel drones at RAF base. 29. Trump unsure if Putin joins
Florida G20. 30. Erdogan ratifies Saudi-Pakistan defence pact.
31. Hegseth meets interim leaders in Caracas. 32. Bitcoin slips back
below $60,000. 33. Myanmar strikes kill dozens at wedding.

Sources: AP, Reuters, Bloomberg, BBC, Guardian.

## Files

- `main.py` — the entry program (root entry point)
- `README.md` — this file
- `LICENSE` — MIT License
- `.makefun/owner.json` — bounty owner record

make.fun account: @er-kai — GitHub account: @ker692975
