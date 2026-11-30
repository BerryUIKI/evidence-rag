"""Minimum detectable effect analysis (SPEC §10.1, `mde_protocol.md`).

    ./.venv/Scripts/python.exe experiments/calibration/mde_analysis.py

WHY THIS RUNS BEFORE ANY EXPERIMENT
-----------------------------------
With a fixed comparison count and a multiplicity correction, the smallest
difference a design can detect is substantially larger than an uncorrected one.
If that minimum exceeds the effect the method could plausibly produce, the
experiment cannot test its own hypothesis — and finding that out in Week 6 costs
a scheduled week and invalidates the pilot.

`mde_protocol.md` requires this in Week 3, before the pilot. This is it.

WHAT IT DOES
------------
1. Reads the per-query calibration rows.
2. Computes the **paired** difference B3 − B1 per query — not two independent
   standard deviations. The two conditions ran on the same queries, so their
   errors are correlated; using the unpaired variance would overstate the noise
   and inflate the MDE, which is the expensive direction of that mistake.
3. Simulates the planned analysis under a range of true effects: paired t-test,
   Holm correction over the pre-registered comparison count.
4. Reports the MDE at α = 0.05, power 0.80, in coverage points.

THE COMPARISON COUNT
--------------------
12, from `hypotheses.md`: 3 hypotheses × 2 benchmarks × 2 Tier-1 ablations. A
change to that number invalidates this analysis; the script takes it as a
parameter and prints it into the report so a stale run is recognisable.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats


def holm_reject(pvalues: np.ndarray, alpha: float) -> np.ndarray:
    """Holm step-down. Returns a boolean array of rejections, indexed like input."""
    m = len(pvalues)
    order = np.argsort(pvalues)
    reject = np.zeros(m, dtype=bool)
    for rank, idx in enumerate(order):
        if pvalues[idx] <= alpha / (m - rank):
            reject[idx] = True
        else:
            break
    return reject


def holm_reject_rows(pvalues: np.ndarray, alpha: float) -> np.ndarray:
    """Vectorised Holm over a 2-D array of p-values, one experiment per row.

    Returns a boolean array of the same shape. Sorting each row, comparing against
    the descending thresholds, and taking a cumulative AND reproduces the
    step-down rule exactly: once a comparison fails, every later (larger) p-value
    fails too.
    """
    trials, m = pvalues.shape
    order = np.argsort(pvalues, axis=1)
    ordered = np.take_along_axis(pvalues, order, axis=1)
    thresholds = alpha / (m - np.arange(m))
    passes = ordered <= thresholds
    # cumprod along the sorted order: False everywhere after the first failure
    survives = np.cumprod(passes, axis=1).astype(bool)
    reject_ordered = survives
    reject = np.zeros((trials, m), dtype=bool)
    np.put_along_axis(reject, order, reject_ordered, axis=1)
    return reject



def simulate_mde(
    sd: float,
    n: int,
    comparisons: int,
    alpha: float = 0.05,
    power: float = 0.80,
    trials: int = 4000,
    grid_points: int = 40,
    seed: int = 20261201,
) -> dict:
    """Find the smallest true effect whose detection rate reaches `power`.

    Each simulated experiment draws `comparisons` independent paired effects: one
    real effect (`delta`) and `comparisons - 1` nulls. That models the family the
    Holm correction actually sees — correcting over a set that contains only one
    true alternative is the realistic case here, since a single method is being
    compared against one baseline on one metric.
    """
    rng = np.random.default_rng(seed)
    t_crit = stats.t.ppf(1 - alpha / 2, df=n - 1)
    se = sd / np.sqrt(n)

    def power_at(delta: float) -> float:
        noise = rng.standard_normal((trials, comparisons))
        effects = noise.copy()
        effects[:, 0] += delta / se  # express the effect in standard-error units
        pvals = 2 * (1 - stats.t.cdf(np.abs(effects), df=n - 1))
        reject = holm_reject_rows(pvals, alpha)
        return float(reject[:, 0].mean())

    # coarse scan then bisection on the crossing
    upper = max(6 * sd / np.sqrt(n) * 3, 0.01)
    while power_at(upper) < power and upper < 5.0:
        upper *= 1.5
    lo, hi = 0.0, upper
    for _ in range(grid_points):
        mid = (lo + hi) / 2
        if power_at(mid) >= power:
            hi = mid
        else:
            lo = mid

    return {
        "mde": hi,
        "mde_points": round(hi * 100, 3),
        "power_at_mde": round(power_at(hi), 3),
        "power_at_half_mde": round(power_at(hi / 2), 3),
        "alpha": alpha,
        "target_power": power,
        "comparisons": comparisons,
        "n": n,
        "trials": trials,
        "critical_t_uncorrected": round(float(t_crit), 4),
    }


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--calibration", default="datasets/audit/reports/endpoint_calibration.json")
    p.add_argument("--endpoint-k", default="10")
    p.add_argument("--comparisons", type=int, default=12)
    p.add_argument("--alpha", type=float, default=0.05)
    p.add_argument("--power", type=float, default=0.80)
    p.add_argument("--report", default="datasets/audit/reports/mde_analysis.json")
    args = p.parse_args(argv[1:])

    cal = json.loads(Path(args.calibration).read_text(encoding="utf-8"))
    rows = cal.get("per_query") or []
    if not rows:
        raise SystemExit(
            "calibration report has no per_query rows; re-run "
            "experiments/calibration/endpoint_calibration.py with the current script"
        )

    if "B3" not in rows[0]:
        raise SystemExit("calibration report has no B3 rows; run without --no-dense")

    k = args.endpoint_k
    b1 = np.array([r["B1"][k] for r in rows], dtype=np.float64)
    b3 = np.array([r["B3"][k] for r in rows], dtype=np.float64)
    paired = b3 - b1
    n = len(paired)

    # Both unpaired and paired variances are reported. The paired one is what the
    # analysis uses; the unpaired one is what an incautious analysis would use,
    # and showing both makes the difference concrete rather than asserted.
    sd_paired = float(paired.std(ddof=1))
    sd_unpaired = float(np.sqrt(b1.var(ddof=1) + b3.var(ddof=1)))

    observed = float(paired.mean())

    paired_result = simulate_mde(
        sd_paired, n, args.comparisons, args.alpha, args.power
    )
    unpaired_result = simulate_mde(
        sd_unpaired, n, args.comparisons, args.alpha, args.power
    )

    # Effective sample size from the discrete outcome distribution: for a binary
    # outcome at rate p the variance is p(1-p), so a metric whose per-query values
    # are mostly 0 or 1 carries less information than n suggests.
    frac_zero = float((b3 == 0).mean())
    frac_one = float((b3 == 1.0).mean())

    report = {
        "endpoint": "gold_relative_coverage",
        "k": int(k),
        "queries": n,
        "comparison_count": args.comparisons,
        "observed_paired_difference_B3_minus_B1": round(observed, 6),
        "sd_paired": round(sd_paired, 6),
        "sd_unpaired": round(sd_unpaired, 6),
        "variance_inflation_if_unpaired": round(
            (sd_unpaired / sd_paired) ** 2 if sd_paired else None, 3
        ),
        "b3_frac_at_zero": round(frac_zero, 4),
        "b3_frac_at_one": round(frac_one, 4),
        "mde_paired": paired_result,
        "mde_if_unpaired": unpaired_result,
        # mde_protocol.md prefers reducing the comparison count over every other
        # lever, so the cost of each count is measured rather than argued.
        "mde_by_comparison_count": {
            str(m): simulate_mde(sd_paired, n, m, args.alpha, args.power,
                                 trials=2000)["mde_points"]
            for m in (3, 6, 12, 21)
        },
        "correlation_B1_B3": round(float(np.corrcoef(b1, b3)[0, 1]), 4),
    }

    out = Path(args.report)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"endpoint: gold_relative_coverage at K={k}, n={n} queries")
    print(f"observed B3-B1 paired difference: {observed:+.4f} ({observed*100:+.2f} points)")
    print(f"correlation(B1, B3): {report['correlation_B1_B3']}")
    print()
    print(f"sd paired   = {sd_paired:.4f}")
    print(f"sd unpaired = {sd_unpaired:.4f}  "
          f"({report['variance_inflation_if_unpaired']}x the variance)")
    print()
    print(f"comparisons = {args.comparisons}, Holm, alpha={args.alpha}, power={args.power}")
    print(f"  MDE (paired, used)     = {paired_result['mde_points']:.2f} coverage points")
    print(f"  MDE (if unpaired)      = {unpaired_result['mde_points']:.2f} coverage points")
    print()
    print(f"B3 per-query: {frac_zero*100:.0f}% at 0.0, {frac_one*100:.0f}% at 1.0")
    print()
    print("MDE by comparison count (the cheapest lever in mde_protocol.md):")
    for m, v in report["mde_by_comparison_count"].items():
        print(f"  {m:>2} comparisons -> {v:.2f} coverage points")
    print(f"\nreport written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
