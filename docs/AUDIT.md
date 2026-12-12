# Does starting offset 36 win without filtering or a phase adjustment?

**Yes, on both axes over frames 0-1488. It also wins when we remove the first ten seconds.** This is a computational replication of a published hypothesis on the same video. The results vary by segment and estimator.

This responds to [the audit author's reply to Alex Boge](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/blob/5d5d65c7c518e65f16834a2464b20637aeecb507/RESPONSES%20-%20Camera%20Shake.md). The reply reports lag rankings at 23.976 fps and correlations at 24 fps. We computed the missing comparison using our own implementation of the described measurement, informed by [West's plain phase test](https://github.com/MickWest/MH370x-Camera-Shake/blob/main/tools/plain_phase.py). These ranks come from our run. The auditor's ranks may differ.

## The direct comparison

24 fps, zero phase shift, no blur beyond resizing, no drift removal, no step rejection. We ranked all integer starting offsets by absolute Pearson correlation of frame-to-frame displacements. Rows use inclusive frame numbers. We retain original time indices when dropping the opening segment.

| Frames | Vertical abs(r) | Rank of 36 | Horizontal abs(r) | Rank of 36 |
|---|---:|---:|---:|---:|
| 0-1488, auditor's reported magnitudes | 0.4719 | unreported | 0.2665 | unreported |
| 0-1488, our 1,488 steps | 0.472719 | 1/8,192 | 0.268689 | 1/7,562 |
| 240-1488, our 1,248 steps | 0.518482 | 1/8,192 | 0.291037 | 1/7,562 |
| 1200-1319 | 0.603858 | 1/8,192 | 0.149696 | 52/7,562 |
| 1290-1488 | 0.088438 | 3,911/8,192 | 0.063916 | 3,786/7,562 |
| 0-3281, including edits | 0.115840 | 1/8,192 | 0.055512 | 56/7,562 |

Our FFT gives the displacement to register the current image back to the preceding one. Signed correlations in the first test are -0.472719 and +0.268689, opposite in sign to the audit's convention. Outside offsets 34-38 the largest magnitudes were 0.230395 and 0.110316. No offsets were excluded from ranking.

![All starting offsets, grouped by maximum absolute correlation](../figures/audit_lags.svg)

**Why report both rank and magnitude?** A single linear predictor accounts for about 22% and 7% of the observed step variance here. That limits how much motion it explains. Rank asks which time alignment predicts the observed motion best. In a separate signal-level demonstration the script adds a known waveform to seeded Gaussian noise. It ranks first on each axis with R² of only 0.104 and 0.109. This illustrates the distinction only. It is no model of aircraft vibration.

## Robustness and limits

- Every packet presentation interval measured 1/24 s. That establishes file timing, without identifying the original composition clock. At 24000/1001 fps with zero delay, offset 35 wins both axes over 0-1488. At 24 fps, 36 wins both at all six tested delays (-0.25, 0, 0.125, 0.25, 0.375, 0.5 frames).
- At zero delay, 36 also wins both axes over 0-1488 with each global cutoff of 3, 4, 6, 8 and 12 times 1.4826 MAD about the median. Global clipping removes hundreds of observations. The unfiltered result is the primary one.
- **The concern about short windows is warranted.** In 1200-1319 a local six-scaled-MAD cutoff retains just 70 of 119 steps per axis. At zero delay, ranks fall to 7,421 and 2,971. With +0.25 frame and no clipping, ranks are 1 and 3. The plain FFT and West's blurred tracker differ. This test cannot establish which discarded steps are tracking errors. Our prior [cloud-only result](ENDING.md) used a different estimator and does not reproduce with this plain FFT.
- Including the edited ending weakens the match. [Source-frame comparisons and grain tests](ENDING.md) show earlier frames reused in close-ups and slow replays. This can happen with genuine footage too. Motion already present in a copied frame follows its source time. Testing a continuously advancing sequence across the final edit asks a different question.
- The settings and data were known before this check. Removing 0-239 tests dependence on those frames, without creating a prospective blind trial. Adjacent offsets are dependent. The rankings are descriptive, carry no calculated false-positive probability and should not be multiplied.

## What the software evidence supports

[Our earlier check](SHAKE.md) used 22 previously measured tracks. The initial search missed the settings. After receiving them, the cross-check fitted frames 0-159 and predicted 160-239 with 0.553 px RMS error. None of 999 phase-randomized controls did as well. [Original summary](../results/chatgpt_summary.md).

The earlier work reports emulation of compiled noise routines from CS6 and CC 12.2.1. This differs from launching the full 2014 application. The two builds agreed, so this evidence cannot identify a unique release. Today's run uses [our existing numerical implementation](../code/ae_noise.py). The match supports a procedural component in the motion. It cannot by itself establish how the underlying scene was made.

## Reproduction

Alex Boge's project, analysis and code by ChatGPT, December 12, 2026. Tested with Python 3.12.16, NumPy 2.3.5 and FFmpeg/ffprobe 7.1.6. From the repository root run `python code/audit.py videos/drone.mp4` in a fresh checkout. It verifies SHA-256 `f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251`. Two local runs gave byte-identical CSVs and plot. Different scaling builds can change weak peaks.

The script uses 640×360 grayscale, central 90% in each dimension, mean subtraction, a separable Hann window, normalized FFT cross-power and parabolic peak interpolation. Vertical settings are 12 Hz/property 10/seed 1 and horizontal are 13 Hz/property 11/seed 2. Cycle lengths round 4096 × fps / frequency to the nearest integer. A cutoff of zero keeps every step.

Outputs in the working directory correspond to [audit.csv](../results/audit.csv), [steps.csv](../results/audit_steps.csv), [vertical.csv](../results/audit_vertical.csv), [horizontal.csv](../results/audit_horizontal.csv) and [lags.svg](../figures/audit_lags.svg). Step row zero compares frames 0 and 1. In the two lag files, data row zero is offset zero.
