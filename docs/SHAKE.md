# The camera shake

## What is tested

Mick West found that the shake of frames 0-239 is two After Effects expressions: `wiggle(12, ...)` on X Rotation of
layer 2 (seed 1) for the up-down shake and `wiggle(13, ...)` on Y Rotation of layer 3 (seed 2) for the left-right shake,
with the noise table of After Effects before CC 2014, in a 23.976 fps timeline whose frame 36 is the video's first frame.

## Our code

- `code/ae_noise.py`: `wiggle()` and its noise, written for this repository from Ken Perlin's reference `noise3` and
  the machine code of After Effects CC 12.2.1 (`BEE.dylib`). The 2014 table reads its gradient numbers as unsigned
  32-bit values (instructions at 0xcf123, 0xcf161 and 0xcf178: a 32-bit add, then a 64-bit conversion), so every
  negative value becomes about 4.3 billion; the final factor is 3.0 (0x36dec8). It reproduces the values Mick West
  publishes for both tables to 4e-7.
- `code/measure_shake.py`: our measurement, by phase correlation of image patches (Mick West measured edge crossings).
  It agrees with his measurement at r 0.84 (up-down) and 0.86 (left-right).
- `code/fit_shake.py`: the fit (two sizes and a slow drift per direction), the rank of start frame 36, a chance level
  from 2,000 random settings, and ChatGPT's Zoom candidate.
- `code/search.py`: 49,600 settings, each at every start frame of one noise cycle.

## Results

| | Up-down | Left-right |
|---|---|---|
| Fit, our measurement, 2014 noise | 0.838 | 0.886 |
| Fit, our measurement, today's noise | 0.471 | 0.639 |
| Fit, Mick West's measurement, 2014 noise | 0.989 | 0.940 |
| Start frame 36 among one noise cycle | 1st of 8,183 | 1st of 7,554 |
| Best start more than 2 frames away | 0.35 | 0.28 |
| Best of 2,000 random settings | about 0.39 | about 0.46 |

The broad search on our measurement ranks the same two settings first. The runners-up are relatives of the winners:
neighbouring property numbers (which read almost the same stretch of noise), 15 Hz at 30 fps (the same step through the
noise per frame as 12 Hz at 24 fps), and the next seed one frame earlier. This search was run after Mick West's settings
were known.

## ChatGPT's separate check

ChatGPT measured the motion itself (22 tracks) and ran Adobe's own noise routines from the Windows builds of CS6 11.0.2
and CC 12.2.1 in an emulator; both builds give the same noise. Its own first search did not contain start frame 36 or
13 Hz and did not find the settings; its best lead (a Zoom wiggle) does not fit our measurement (r -0.20 and 0.05;
`results/claude_crosscheck_of_chatgpt_stage2.md`). Given the two settings, it scored them on its frozen tracks, fitted
on frames 0-159 and predicted frames 160-239: held-out error 0.553 px (its pre-set limit 0.592 px; none of 999
scrambled controls reached it), position correlations +0.988 (upper edge, vertical) and -0.942 (full frame,
horizontal) after removing drift and the odd-even frame component. Its own summary: `results/chatgpt_summary.md`.

## Verification of Mick West's repository

His quick suite (`bash tools/run.sh quick`, then `tools/compare_expected.py`) gives 19 pass, 0 fail, 3 not run (the
hour-long full searches): `results/mick_suite_compare.md`. The Adobe files and their fingerprints: `results/hashes.txt`.
