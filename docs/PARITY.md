# A response to Arwen: Does the camera-shake match survive removing the odd-even beat?

Alex Boge (@AlexBoge) · December 14, 2026 · Computation and code by ChatGPT

**Yes.** We removed the alternating component from both the measured motion and the predicted waveform. We then left out the opening ten seconds. At 24 fps with no fractional timing adjustment, the same starting offset Mick West identified, frame 36, still ranked first on both axes.

## Why we ran this test

On December 12, I opened [issue #1](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/issues/1) in Arwen's camera-shake repository. Arwen had addressed my earlier criticism in a [separate response document](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/blob/461a94c5444ddd6169550b3e5bc515b0a5be40ff/RESPONSES%20-%20Camera%20Shake.md?plain=1#L211). I then posted [six follow-up questions](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/issues/1#issuecomment-7663076174) in the issue. On December 14, Arwen [closed it as completed](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/issues/1#event-39310342645) without commenting in the thread. My follow-up was the only comment at closure.

When I checked the closure, I found three additional documents Arwen had published between my follow-up and the closure. All three focus on Mick West's work. They raise questions we can test against the data, so we decided to answer them here on our own initiative.

- [Overfitting, selective windows and generator tuning](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/blob/1aef7c190f216b1fa8e98f45b0153f1a05e29f95/Mick%20West_OverFitting_Proof.md)
- [How Arwen says West customized wiggle()](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/blob/1aef7c190f216b1fa8e98f45b0153f1a05e29f95/how_wiggle_was_Manipulated_by_mick_west.md)
- [Reverse engineering and the proposed verification protocol](https://github.com/arwenevenstarmh370x/MW-Repo-Audit-Camera-Shake/blob/1aef7c190f216b1fa8e98f45b0153f1a05e29f95/MW_after_effects_wiggle_Reverse_Engineering_Deception.md?plain=1#L178-L185)

The third document gives us a particularly useful test in Section 7, item 3. Remove the odd-even beat and measure what remains.

## 1. How much survives in the first ten seconds?

At 12 noise cells per second and 24 frames per second, the sampling point advances half a cell per frame. If two otherwise unrelated signals both alternate high and low, that shared rhythm can boost their correlation.

We estimated the amplitude of the alternating sequence `+1, -1, +1, -1, ...` separately in each series. With an intercept, this is equivalent to subtracting the even samples' mean from the even samples and the odd samples' mean from the odd samples. A fixed difference between those groups can no longer drive the result.

We compared [West's wing and nose positions](https://github.com/MickWest/MH370x-Camera-Shake/blob/439dfa72e73138f36c087e24973b69d95f1f7515/data/measured_shake.csv) with samples 36-275 of the reported [CS6](https://github.com/MickWest/MH370x-Camera-Shake/blob/439dfa72e73138f36c087e24973b69d95f1f7515/aftereffects/runs/wiggle_values_11.0.4x2_20261204_233516.txt) and [CS5.5](https://github.com/MickWest/MH370x-Camera-Shake/blob/439dfa72e73138f36c087e24973b69d95f1f7515/aftereffects/runs/wiggle_values_10.5x253_20261205_113742.txt) rotation outputs. The selected numbers agree exactly across the two files. We count this as one numerical comparison. We used one published rotation sequence per axis, all 240 frames and no fractional shift. This comparison reads the published numbers directly, without generating a waveform in Python.

| Measurement | Before removing alternation | After removing alternation |
|---|---:|---:|
| Vertical position | +0.98646 | +0.98508 |
| Horizontal position | -0.91742 | -0.91758 |
| Vertical frame-to-frame change | +0.98210 | +0.97362 |
| Horizontal frame-to-frame change | -0.92543 | -0.92608 |

For positions, we projected out quadratic drift from both series in the baseline, then fitted the drift and alternation jointly. For frame-to-frame changes we removed only the mean in the baseline and added the alternating term in the second comparison. The alternating term accounted for 9.77% of the measured vertical position variance remaining after quadratic detrending.

**The alternating component is measurable. It cannot explain the close agreement in the remaining motion.** This test removes a constant odd-even bias. Time-varying oscillations can remain.

## 2. What happens after frame 239?

We used the [previously published FFT measurements](../results/audit_steps.csv) and [legacy noise model](../code/ae_noise.py) from our [earlier replication](AUDIT.md). These are registration shifts from each frame back to the preceding one, so signs differ from the position comparison. We retained the original time indices and all 1,248 steps within frames 240-1488. We used one predictor per axis, no cross-axis mixing, no drift fit and no outlier rejection.

For every candidate starting offset, we removed the odd-even component from the measured and predicted steps separately. We then ranked the absolute Pearson correlations. The vertical settings were 12 Hz, property 10, seed 1. The horizontal settings were 13 Hz, property 11, seed 2.

| Axis at 24 fps, zero delay | r at 36 before | r at 36 after | Rank after |
|---|---:|---:|---:|
| Vertical | -0.518482 | -0.435752 | 1 of 8,192 |
| Horizontal | +0.291037 | +0.291073 | 1 of 7,562 |

The vertical correlation weakened. The horizontal correlation barely changed. Neither axis selected a different offset.

**The clock matters.** At 24000/1001 fps and zero delay over the same interval, the residual correlations at 36 fell to -0.07268 and +0.04483. Offset 35 won on both axes. The file's presentation timestamps advance at 24 fps. They cannot identify the clock of an original composition.

**The result varies by interval.** At 24 fps after removing alternation, frame 36 ranked first vertically and 55th horizontally over frames 1200-1319. Across all 3,282 frames, it ranked first and 56th, with small correlations of -0.10990 and +0.05546. The [edited ending](ENDING.md) includes earlier frames held for multiple display intervals. A continuous waveform through the entire edit is a different prediction from motion already present in the copied frames.

## 3. Did deleting five frames produce the headline scores?

We separately reproduced [West's two-predictor position calculation](https://github.com/MickWest/MH370x-Camera-Shake/blob/439dfa72e73138f36c087e24973b69d95f1f7515/tools/fit_wiggle.py?plain=1#L66-L78) using 24000/1001 fps and zero delay. This diagnostic uses the numerical model and both axes. It is separate from the tests above.

| Score | All 240 frames | Excluding 34-38 after fitting |
|---|---:|---:|
| Horizontal | 0.939515 | 0.973599 |

The all-frame result already rounds to 0.940. The vertical all-frame result is 0.988559, which rounds to 0.989. West's [optional horizontal mask](https://github.com/MickWest/MH370x-Camera-Shake/blob/439dfa72e73138f36c087e24973b69d95f1f7515/tools/fit_wiggle.py?plain=1#L135-L146) improves the horizontal score, but neither original score depends on it. The quarter-frame timing experiment also appears separately in the code.

## What remains open

The reported historical output files let us check numerical agreement. They cannot authenticate the application that produced them. We did not launch CC 12.2.1. The earlier [compiled-routine check](SHAKE.md) has a narrower scope than a full application run.

This is a retrospective test on known footage. Starting offsets are correlated, and the initial search considered many settings. First place alone supplies no false-positive probability. The results support a specific waveform match beyond a simple alternating beat. They cannot identify the exact software release, date the render or establish how the underlying scene was made.

Arwen, can you publish your own results for Section 7, item 3, with both clocks and the original frame indices preserved? For the Cessna comparison, please include the source clip, chosen interval, settings, rejected samples and the score on a later interval with those settings frozen. That would let us test both explanations under the same conditions.

## Reproduce the calculations

Run `python code/parity.py` from the repository root with Python 3 and NumPy. The [script](../code/parity.py) checks the two local inputs and retrieves three pinned text files from West's repository on first use. To run offline, put the three linked measurement and rotation files in one directory with their original filenames and run `python code/parity.py --inputs DIRECTORY`. SHA-256 checks normalize line endings and strip surrounding whitespace.

The script writes [position results](../results/parity_positions.csv) and [step results](../results/parity_steps.csv) to `out/` and compares them with the committed tables. We tested with NumPy 2.3.5 using the pinned files locally. The step table includes both clock rates, a separate +0.25-frame comparison and all seven intervals. A value of 1 in `parity_removed` means we removed the alternating component. The script also checks selected offsets against direct least-squares residuals.
