# How the ending was built

## The parts of the video

| Frames | Content | Script |
|---|---|---|
| 0 to about 1280 | The main sequence, with the `wiggle()` shake | `code/fit_shake.py`, `code/gap_check.py` |
| about 1290 to 1488 | Clouds after the flash, nearly motionless, no shake detected | `code/gap_check.py` |
| about 1500 to 2370 | Orb close-ups enlarged from earlier frames | `code/closeups.py` |
| 2370 to 2583 | Replay at 5x slow motion | `code/replays.py` |
| 2612 to 3131 | Replay at 20x slow motion | `code/replays.py` |

## Replays

Every replay frame was compared with original frames 1225-1299. Replay 1 shows frames 1242-1284 and replay 2 frames
1263-1288 (the moments around the airliner's disappearance), at the same scale (match 0.88 to 0.999; the lower values
are the nearly blank frames after the flash). Each original frame is shown exactly 5 times in replay 1 and exactly 20
times in replay 2, with no blended in-between frames. Those are the slow-downs of 500 % and 2000 %.

## The grain of the replays

The grain of the main sequence is Add Grain's noise with frame number = video frame + 36 (Mick West's grain
repository). `code/addgrain_noise.py` is our own generator for that noise, written from the published algorithm
description; it matches the grain repository's generator on every tested region (largest difference 2.3e-4).
`code/replay_grain.py` predicts the grain for a given frame number, fits three channel weights, and scores the match
with the replay frame's fine detail. Each hypothesis is scored against 48 control frame numbers (shifted by -24 to +24),
pooled over the replay frames.

| | Grain number = source frame + 36 | Grain number = replay frame + 36 |
|---|---|---|
| Replay 1 (37 frames) | z 52.8 (best of all shifts) | z 0.2 |
| Replay 2 (18 frames) | z 40.9 (best of all shifts) | z 0.3 |
| Original frames 1244-1280 (check) | z 19.8 | |

So the replays were not re-rendered with grain added afterwards: they are the finished frames, grain included, shown
5 or 20 times.

## Close-ups

`code/closeups.py` searches original frames 0-1300 at zooms from 1x to 8x for each sampled close-up.

| Close-up | Source frame | Zoom | Match |
|---|---|---|---|
| 1506 | 398 | 1.32x | 0.972 |
| 1542 | 413 | 1.41x | 0.981 |
| 1686 | 443 | 6.06x | 0.996 |
| 1758 | 504 | 6.06x | 0.989 |
| 1830 | 600 | 4.92x | 0.988 |
| 2046 | 730 | 6.06x | 0.990 |
| 2154 | 592 | 3.48x | 0.975 |
| 2226 | 838 | 6.06x | 0.996 |
| 2334 | 1249 | 3.73x | 0.985 |
| 1938, 2118, 2298 | unresolved | | 0.87, 0.82, 0.81 |

6.06x is the step of the zoom grid nearest 6; a finer fit gives 6.14x (1686) and 6.04x (2226), match 0.998. In close-up
2226 the crop box runs from x 880 to 1039 of the 960-pixel-wide source frame; the part beyond the edge is black in the
close-up. The on-screen reticle is enlarged with the picture (`figures/zoom_blowups.png`).

## Frames 1290-1488

`code/gap_check.py` measures frame-to-frame motion (phase correlation of blurred frames, with the screen-fixed reticle
removed) and scores the two wiggles' predicted steps at every start frame. Before the flash the method finds the wiggle
at start frame 36 in every window tested (rank 1 in frames 1-239, 600-719, 1080-1199 and 1160-1277). In frames
1290-1488 start frame 36 ranks 6,215th of 8,192 (up-down) and 7,215th of 7,561 (left-right), and the frame steps are
0.08-0.11 px, against 15-36 px in the windows just before the flash. The picture is nearly still; a much weaker wiggle
below what the measurement can detect cannot be ruled out.
