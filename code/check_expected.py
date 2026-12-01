"""Compare the results/*.json files with the expected values (results/expected.md) and print PASS or FAIL."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RESULTS

def load(name):
    p = os.path.join(RESULTS, name)
    return json.load(open(p)) if os.path.exists(p) else None

checks = []
def check(label, ok, got):
    checks.append(ok); print("%-4s %-62s %s" % ("PASS" if ok else "FAIL", label, got))

near = lambda v, ref, tol: abs(v - ref) <= tol
f = load("fit.json")
if f:
    o, m = f["fit own 2014"], f["fit mick 2014"]
    check("fit, our measurement, 2014 noise (0.838 / 0.886)", near(o["updown"], 0.838, 0.005) and near(o["leftright"], 0.886, 0.005), "%.3f / %.3f" % (o["updown"], o["leftright"]))
    check("fit, Mick West's measurement, 2014 noise (0.989 / 0.940)", near(m["updown"], 0.989, 0.003) and near(m["leftright"], 0.940, 0.003), "%.3f / %.3f" % (m["updown"], m["leftright"]))
    o6 = f["fit own 2026"]
    check("today's noise fits worse (below 0.75 / 0.75)", o6["updown"] < 0.75 and o6["leftright"] < 0.75, "%.3f / %.3f" % (o6["updown"], o6["leftright"]))
    check("start frame 36 ranks first in both directions", f["rank ud"]["rank"] == 1 and f["rank lr"]["rank"] == 1, "%d of %d, %d of %d" % (f["rank ud"]["rank"], f["rank ud"]["starts"], f["rank lr"]["rank"], f["rank lr"]["starts"]))
    check("random settings stay below 0.55", f["random"]["best_updown"] < 0.55 and f["random"]["best_leftright"] < 0.55, "%.3f / %.3f (%d settings)" % (f["random"]["best_updown"], f["random"]["best_leftright"], f["random"]["settings"]))
r = load("replays.json")
if r:
    s1, s2 = r["segments"]
    check("replay 1 = frames 1242-1284, each held 5 times", s1["source_frames"] == [1242, 1284] and s1["hold_lengths"] == [5], "%s, holds %s" % (s1["source_frames"], s1["hold_lengths"]))
    check("replay 2 = frames 1263-1288, each held 20 times", s2["source_frames"] == [1263, 1288] and s2["hold_lengths"] == [20], "%s, holds %s" % (s2["source_frames"], s2["hold_lengths"]))
g = load("replay_grain.json")
if g:
    check("replays carry their source frames' grain (z above 30)", g["replay1 source grain"]["z"] > 30 and g["replay2 source grain"]["z"] > 30, "z %.1f / %.1f" % (g["replay1 source grain"]["z"], g["replay2 source grain"]["z"]))
    check("replays do not carry new grain (|z| below 3)", abs(g["replay1 new grain"]["z"]) < 3 and abs(g["replay2 new grain"]["z"]) < 3, "z %.1f / %.1f" % (g["replay1 new grain"]["z"], g["replay2 new grain"]["z"]))
    check("original frames carry grain number frame + 36 (z above 10)", g["originals"]["z"] > 10, "z %.1f" % g["originals"]["z"])
q = load("gap_check.json")
if q:
    pre = all(q[w]["up-down"]["rank"] == 1 for w in ("600-719", "1080-1199", "1160-1277"))
    check("method finds the wiggle before the flash (rank 1 in 3 windows)", pre, "")
    gw = q["1290-1488"]
    check("frames 1290-1488: no wiggle (rank of start 36 beyond 1,000)", gw["up-down"]["rank"] > 1000 and gw["left-right"]["rank"] > 1000, "ranks %d / %d" % (gw["up-down"]["rank"], gw["left-right"]["rank"]))
    check("frames 1290-1488: nearly motionless (steps below 0.2 px)", gw["step_mad_px"]["x"] < 0.2 and gw["step_mad_px"]["y"] < 0.2, "%.2f / %.2f px" % (gw["step_mad_px"]["x"], gw["step_mad_px"]["y"]))
c = load("closeups.json")
if c:
    good = sum(v["match"] >= 0.97 for v in c.values())
    check("close-ups found in earlier frames (at least 9 of 12 at 0.97+)", good >= 9, "%d of %d" % (good, len(c)))
s = load("search_top.json")
if s:
    u, l = s["up-down"][0], s["left-right"][0]
    check("search: up-down best = X Rotation, seed 1, 12 Hz, start 36", (u["prop"], u["seed"], u["freq"], u["start"]) == (10, 1, 12, 36), "%s" % u)
    check("search: left-right best = Y Rotation, seed 2, 13 Hz, start 36", (l["prop"], l["seed"], l["freq"], l["start"]) == (11, 2, 13, 36), "%s" % l)
print("\n%d of %d checks pass" % (sum(checks), len(checks)))
sys.exit(0 if all(checks) else 1)
