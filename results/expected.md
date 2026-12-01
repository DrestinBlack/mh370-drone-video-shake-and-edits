# Expected results

`python3 code/check_expected.py` compares the files in `results/` with these values.

| Check | Expected |
|---|---|
| Fit, our measurement, 2014 noise (up-down / left-right) | r 0.838 / 0.886 (plus or minus 0.005) |
| Fit, Mick West's measurement, 2014 noise | r 0.989 / 0.940 |
| Fit with today's noise | below 0.75 in both directions (0.471 / 0.639) |
| Start frame 36 among all start frames of one noise cycle | rank 1 of 8,183 (up-down) and 1 of 7,554 (left-right) |
| Best of 2,000 random settings at every start frame | below 0.55 (about 0.39 / 0.46) |
| Replay 1 | frames 2370-2583 show original frames 1242-1284, each held 5 times |
| Replay 2 | frames 2612-3131 show original frames 1263-1288, each held 20 times |
| Replay grain: source frame's grain | z 52.8 (replay 1), 40.9 (replay 2) |
| Replay grain: new grain | z 0.2, 0.3 |
| Original frames' grain at frame + 36 | z 19.8 |
| Frames 1-239, same method as for 1290-1488 | up-down wiggle at start 36: rank 1 |
| Frames 1290-1488 (24 fps clock) | up-down wiggle at start 36: rank 1 (r 0.571), and rank 1 in each half |
| Close-ups | 9 of 12 found in an earlier frame at match 0.97 or more |
| Broad search (49,600 settings) | best: X Rotation, seed 1, 12 Hz, start 36 (r 0.825); Y Rotation, seed 2, 13 Hz, start 36 (r 0.879) |
