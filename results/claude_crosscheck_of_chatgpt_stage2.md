# Claude's cross-check of ChatGPT's Stage 2 (frames 0-239)
2026-11-30, after reading Stage-2-findings.md. The ZIP (100.7 MB, stated SHA-256 3dce211c...848cb8) was not downloaded or hashed by Claude: too large for this connector.

## 1. Locked before seeing Stage 2 (see CLAUDE_FINDINGS_LOCKED_2026-11-30.md)
Claude's own search (own measurement, own code, 49,600 settings x every start frame) recovered:
- up-down: X Rotation (10), seed 1, 12 Hz, 23.976 fps, start 36 (r 0.825)
- left-right: Y Rotation (11), seed 2, 13 Hz, 23.976 fps, start 36 (r 0.879)
That grid INCLUDED ChatGPT's candidate (Zoom 12, seed 8, 12 Hz, 24 fps, every start); it did not reach the top 12 (cutoff r 0.636).

## 2. Tested afterward: ChatGPT's Zoom candidate (Zoom 12, seed 8, 12/s, 24 fps, start offset 24, 1 octave, 2014 noise)
Read as video frame n -> comp time (n + 24) / 24 s. Scores (parabola drift removed):

| Measurement | Metric | ChatGPT Zoom | Mick's setting |
|---|---|---|---|
| Claude, up-down (wing band) | positions r | -0.195 | +0.825 |
| Claude, left-right (nose) | positions r | +0.052 | -0.879 (Y Rot) |
| Mick, up-down | positions r | -0.219 | +0.976 |
| Claude, up-down, frames 160-239 only | positions r | -0.349 | +0.782 |
| Claude, up-down | frame-step r | -0.425 | +0.810 (rank 1) |
| Mick, up-down | frame-step r | -0.523 | +0.982 (rank 1) |
| Claude, left-right | frame-step r | +0.042 | n/a |

Rank of start 24 for ChatGPT's setting among all 8,192 starts (positions): 568th (Claude), 379th (Mick).
Under the opposite offset sign (start -24) or seeds 7/9, nothing improves (|r| <= 0.53 in steps).

## 3. Reading
- ChatGPT's Zoom candidate does not predict Claude's independently measured wing-band or nose motion. Left-right: no relation at all.
- Its partial agreement in frame steps (about -0.4 to -0.5) is what any 12 Hz wiggle of the 2014 noise at 24 fps gives: at that rate every other frame lands near a noise grid point, and the 2014 table's all-positive gradients make an odd-even alternation (Mick: odd frames 0.58 px lower). A search on frame steps rewards matching that alternation, so it can land on 12 Hz and the 2014 noise without finding the right property, seed or start.
- Why ChatGPT's search did not find the X/Y Rotation settings is open: either its declared grid did not contain them (check: property IDs 10 and 11, seeds 1-2, 23.976 fps, start offset 36), or its tracks (for example whole-frame phase, held-out RMS 0.047 px) carry little of the shake.

## 4. Suggested follow-up for ChatGPT (now that both sides' results are locked)
1. State whether the grid contained X Rotation seed 1 12 Hz and Y Rotation seed 2 13 Hz at 23.976 fps, start offset 36.
2. Score exactly those two settings on all 22 frozen tracks with the frozen pipeline, training 0-159 and held-out 160-239, with the same chance controls, and report the results next to the Zoom candidate.
