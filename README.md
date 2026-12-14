# MH370 "drone" video: the camera shake and the edits

The thermal "drone" video of MH370 and three orbs (posted on YouTube by "RegicideAnon" on 12 June 2014) has been shown
to carry a camera shake made by Adobe After Effects' `wiggle()` expression
([Mick West, MH370x-Camera-Shake](https://github.com/MickWest/MH370x-Camera-Shake)). This repository checks that work,
confirms it with separate code and measurements, and adds new evidence of how the video was edited together.

**Analysis directed by Alex Boge, carried out with Claude (Anthropic) and ChatGPT (OpenAI) working separately. See [Reproduce it](#reproduce-it) for the original study and the additional tests.**

## December 14 - A response to Arwen

[Does the match survive removing the odd-even beat?](docs/PARITY.md) We ran the test Arwen proposed in Section 7. After removing the alternating component and excluding the opening ten seconds, offset 36 still ranked first on both axes at 24 fps. At 23.976 fps, offset 35 won. See the [earlier replication](docs/AUDIT.md) for the original comparison.

## The results in brief

1. **The camera shake is software.** Three separate measurements of the shake, made with three different methods and
   three different sets of code, all match the same two After Effects `wiggle()` waveforms, starting at the same
   timeline frame.
2. **New: the video's ending was edited together from the finished footage.**
   - The slow-motion replays are frames of the main sequence, each shown exactly 5 or 20 times, and they carry the
     **grain of the frame they were copied from**, not new grain (z = 52.8 and 40.9 against 0.2 and 0.3).
   - The orb close-ups are digital enlargements (mostly about 6x) of earlier frames of the same video (image match up
     to 0.998). In one close-up the crop runs past the edge of the source frame, and that part of the picture is
     black. A camera zoom cannot show what is outside its own frame.
   - So the main sequence, with its shake, grain and on-screen reticle, was finished first; the ending was then cut
     from that finished footage.
3. **Mick West's work checks out.** His published test suite passes (19 of 19), Adobe's 2014 installer downloaded
   fresh from Adobe matches his fingerprints, and the machine code he describes is where he says it is.
4. **Open questions answered.** Several items that his repository lists as untested are now covered (see
   [Open questions](#open-questions-from-mick-wests-repository)).

![The orb close-ups are enlargements of earlier frames](figures/zoom_blowups.png)

## 1. The camera shake: three measurements, one answer

The two expressions found by Mick West are `wiggle(12, ...)` on X Rotation (seed 1) for the up-down shake and
`wiggle(13, ...)` on Y Rotation (seed 2) for the left-right shake, with the noise of After Effects before CC 2014, in a
23.976 fps timeline whose frame 36 is the video's first frame.

| Measurement | Method | Up-down | Left-right |
|---|---|---|---|
| Mick West | edge positions of the drone's wing and nose | r 0.989 | r 0.940 |
| This repository (Claude) | phase correlation of image patches; own noise code | r 0.84 | r 0.89 |
| ChatGPT | its own 22 tracks; fitted on frames 0-159, scored only on held-out frames 160-239 | r +0.988 (upper edge) | r -0.942 (full frame) |

(r is a correlation; 1 means the same shape. ChatGPT's values are after removing slow drift and the alternation
between odd and even frames. Its held-out error, 0.553 px, met its pre-set accuracy limit, which none of 999 scrambled
controls reached.)

- **A broad search on our own measurement** (49,600 settings, each at every start frame of the noise cycle) puts these
  same two settings first in both directions. Random settings reach about 0.4.
- **The noise is Adobe's.** Our noise code was written from Adobe's 2014 machine code (`BEE.dylib`, After Effects CC
  12.2.1) and reproduces Mick West's published values. ChatGPT separately ran Adobe's own noise routines from the
  Windows builds of CS6 (2012) and CC 12.2.1 (2014) in an emulator; both builds give the same noise.

Details: [docs/SHAKE.md](docs/SHAKE.md).

## 2. New: how the ending was built

The video is 3,282 frames long. Mick West's measurements cover frames 0-1319; after that his tools found nothing.
This is what the rest contains:

| Frames | What it is | How we know |
|---|---|---|
| 0 to about 1280 | The main sequence, with the `wiggle()` shake | Section 1 |
| about 1290 to 1488 | Clouds after the flash; the up-down wiggle continues | Start frame 36 ranks first of 8,192 (r 0.57), and first in each half, with a 24 fps clock; the left-right wiggle is not detected here |
| about 1500 to 2370 | Orb close-ups: enlargements of earlier frames | 9 of 12 sampled close-ups found inside an earlier frame (match 0.97 to 0.998), mostly at about 6x; black area where the crop runs past the frame edge |
| 2370 to 2583 | Replay at 5x slow motion | Original frames 1242-1284, each shown exactly 5 times, no blending |
| 2612 to 3131 | Replay at 20x slow motion | Original frames 1263-1288, each shown exactly 20 times, no blending |

**The grain proves the order of work.** The video's grain is the output of the Add Grain generator, numbered frame
+ 36 (Mick West's [MH370-Noise-Generator](https://github.com/MickWest/MH370-Noise-Generator)). If the replays had been
re-rendered with grain added afterwards, each replay frame would carry a new grain number. Instead it carries the
grain of its source frame:

| | Grain of the source frame | New grain |
|---|---|---|
| Replay 1 (37 frames) | **z = 52.8** | z = 0.2 |
| Replay 2 (18 frames) | **z = 40.9** | z = 0.3 |
| Original frames (check) | z = 19.8 | |

(z: how far the score stands above 48 control grain numbers; above about 4 is far beyond chance. The grain generator
here is our own, written from the published algorithm description, and matches Mick West's generator on every tested
region.)

Details: [docs/ENDING.md](docs/ENDING.md).

## 3. Verification of Mick West's repository

- **Test suite:** `bash tools/run.sh quick` and `tools/compare_expected.py`: 19 pass, 0 fail (the three hour-long full
  searches were not run). Output: [results/mick_suite_compare.md](results/mick_suite_compare.md).
- **Adobe's files:** After Effects CC 12.2.1 update for Mac, downloaded on 30 November 2026 from
  [Adobe's server](https://download.adobe.com/pub/adobe/aftereffects/mac/12.x/AfterEffects_CC_12_2_1_ftr.dmg):
  installer `76c48c74...ef9`, archive `80694b9a...4d0`, `BEE.dylib` `994fe3ef...8e0` (full hashes in
  [results/hashes.txt](results/hashes.txt)). All three match his document.
- **Machine code:** the unsigned conversion of the gradient numbers (the 2014 bug), the final factor 3.0, the start
  value of the generator, the seven `wiggle()` constants and the layer index counted from 0 are at the addresses he
  gives.

## Open questions from Mick West's repository

| His open item | Status here |
|---|---|
| "No one has hashed a second full download" of the 2014 installer | Done; it matches |
| Earlier versions than CC 12.2.1 were not read | CS6 (11.0.2) has the same noise (ChatGPT, emulator) |
| Frames after 1319: nothing found | The up-down wiggle is found in frames 1290-1488 (clouds after the flash); after that, the video is enlarged and slowed-down copies of earlier frames |
| One emulator run of each test, by one AI agent | A second, separate emulator run (ChatGPT, Windows builds) |

## Reproduce it

Run the [December 14 test](docs/PARITY.md#reproduce-the-calculations) separately with `python code/parity.py`. The [December 12 replication](docs/AUDIT.md) uses `python code/audit.py videos/drone.mp4`. The commands below cover the original study.

Everything runs on a normal computer with Python 3, FFmpeg and the packages in `requirements.txt`.

```
pip install -r requirements.txt
bash run_all.sh quick      # about 5 minutes: measurement, fits, replays, replay grain, frames 1290-1488, checks
bash run_all.sh full       # adds the close-ups and the broad search (about 45 minutes in all)
```

The last step, `code/check_expected.py`, compares every result with [results/expected.md](results/expected.md) and
prints PASS or FAIL. On GitHub, the **verify** workflow (Actions tab) runs the same steps on GitHub's own machines.

| Folder | Contents |
|---|---|
| `code/` | All analysis code, written for this repository |
| `data/` | Our shake measurement; Mick West's measurement (MIT license, for comparison) |
| `results/` | Result files, expected values, hashes, Mick West's suite output, ChatGPT's summary and our cross-check |
| `docs/` | Details: [SHAKE.md](docs/SHAKE.md), [ENDING.md](docs/ENDING.md) |
| `figures/` | Graphics |
| `videos/` | The drone video (SHA-256 `f11499cc...d251`) |

## Limits

- The search in section 1 was run after Mick West's settings were known, so it confirms them rather than discovering
  them; ChatGPT's own first search (which did not include start frame 36 or 13 Hz) did not find them.
- 3 of the 12 sampled close-ups matched only weakly (0.81 to 0.87) and are left unresolved.
- In frames 1290-1488 only the up-down wiggle is detected. These nearly featureless cloud frames depend on the measurement method: a whitened phase correlation locks onto the video's compression grid there (`code/gap_check.py`).
- The video is YouTube's re-encode (Wayback Machine copy, SHA-256 `f11499cc...d251`).
- Nothing here says who made the video, and nothing here is about the fate of MH370 itself.

## Credits and sources

- Alex Boge: direction, review and publication.
- Claude (Anthropic) and ChatGPT (OpenAI): analysis and code, working separately; ChatGPT's own summary is in
  [results/chatgpt_summary.md](results/chatgpt_summary.md).
- Mick West: the original camera-shake and grain findings this work builds on.
- In memory of the 239 people aboard Malaysia Airlines Flight 370.

The MIT license covers the code, documents, figures and measurements made for this repository. It does not cover the
drone video or Adobe's software.
