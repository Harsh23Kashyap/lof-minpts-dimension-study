"""Primary-endpoint analysis fixed in PROTOCOL.md: the ratio R of upper-tail LOF excess between two dimensions."""
import math
import statistics

from scipy import stats

TIE_LOW, TIE_HIGH = 0.8, 1.25
MAX_DISCORDANT = 1
MECH_RATIO_RANGE = (0.225, 0.275)
MECH_TRACK_RANGE = (2 / 3, 1.5)


def ratio_with_ci(high_d, low_d, level=0.95):
    """R = exp(mean log E_high - mean log E_low) with a pooled two-sample t interval on the log scale."""
    a = [math.log(v) for v in high_d]
    b = [math.log(v) for v in low_d]
    diff = statistics.mean(a) - statistics.mean(b)
    df = len(a) + len(b) - 2
    pooled = ((len(a) - 1) * statistics.variance(a) + (len(b) - 1) * statistics.variance(b)) / df
    se = math.sqrt(pooled * (1 / len(a) + 1 / len(b)))
    t = stats.t.ppf(0.5 + level / 2, df)
    return {"R": math.exp(diff), "ci": [math.exp(diff - t * se), math.exp(diff + t * se)], "log_R": diff,
            "half_width_log": t * se, "df": df}


def discordant(high_d, low_d, direction):
    """Pairs (by seed index) that go against `direction`: 'down' expects E_high < E_low, 'up' the reverse."""
    pairs = list(zip(high_d, low_d))
    return sum((h >= lo) if direction == "down" else (h <= lo) for h, lo in pairs)


def decide(high_d, low_d):
    r = ratio_with_ci(high_d, low_d)
    lo, hi = r["ci"]
    if hi < TIE_LOW and discordant(high_d, low_d, "down") <= MAX_DISCORDANT:
        label = "concentration supported"
    elif lo > TIE_HIGH and discordant(high_d, low_d, "up") <= MAX_DISCORDANT:
        label = "competing mechanism supported"
    elif TIE_LOW <= lo and hi <= TIE_HIGH:
        label = "tie"
    else:
        label = "inconclusive"
    return {**r, "discordant_down": discordant(high_d, low_d, "down"), "discordant_up": discordant(high_d, low_d, "up"),
            "label": label, "contains_quarter": lo <= 0.25 <= hi}


def mechanism_check(kd_high, kd_low, r_value):
    """k-distance spread ratio near the Gamma prediction (0.25 for 8 over 2 dimensions) and R tracking it."""
    kd_ratio = statistics.mean(kd_high) / statistics.mean(kd_low)
    track = r_value / kd_ratio
    return {"kdist_spread_ratio": kd_ratio, "R_over_kdist_ratio": track,
            "passed": MECH_RATIO_RANGE[0] <= kd_ratio <= MECH_RATIO_RANGE[1] and MECH_TRACK_RANGE[0] <= track <= MECH_TRACK_RANGE[1]}


def matching_minpts(grid_medians, reference):
    """Smallest MinPts whose cohort-median excess is at or below the reference (2-d, MinPts 10), or None."""
    for k in sorted(grid_medians):
        if grid_medians[k] <= reference:
            return k
    return None
