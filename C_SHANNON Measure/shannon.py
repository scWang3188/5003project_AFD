"""Shannon AFD scores for a pair of categorical columns."""

from functools import lru_cache

import numpy as np
import pandas as pd
from scipy.special import gammaln, xlogy


MEASURES = ("g1_shannon", "fi", "rfi_plus", "rfi_prime_plus", "sfi")
LN2 = np.log(2)


def entropy(counts, total):
    return np.log(total) - xlogy(counts, counts).sum() / total


@lru_cache(maxsize=256)
def expected_joint_entropy(n, left_hist, right_hist):
    """Expected joint entropy under uniform permutations of the RHS."""
    log_factorial = gammaln(np.arange(n + 1) + 1)
    right, multiplicity = np.asarray(right_hist).T
    expected_sum = 0.0
    for a, frequency in left_hist:
        # A cell count K has Hypergeom(n, a, b). K=0 and K=1 contribute zero.
        for start in range(0, len(right), max(1, 100_000 // a)):
            width = max(1, 100_000 // a)
            b = right[start:start + width, None]
            lower = np.maximum(2, a + b - n)
            upper = np.minimum(a, b)
            k = np.arange(lower.min(), upper.max() + 1)
            valid = (k >= lower) & (k <= upper)
            rows, columns = np.nonzero(valid)
            values = k[columns]
            margins = b[rows, 0]
            log_probability = (
                log_factorial[a] + log_factorial[n - a] + log_factorial[margins]
                + log_factorial[n - margins] - log_factorial[n]
                - log_factorial[values] - log_factorial[a - values]
                - log_factorial[margins - values] - log_factorial[n - a - margins + values]
            )
            expected_sum += frequency * np.sum(
                multiplicity[start + rows] * np.exp(log_probability) * xlogy(values, values)
            )
    return float(np.log(n) - expected_sum / n)


def histogram(counts):
    sizes, frequencies = np.unique(counts, return_counts=True)
    return tuple(zip(sizes.tolist(), frequencies.tolist()))


def score_pair(lhs, rhs, alpha=1.0):
    """Score equal-length columns after dropping rows missing either value."""
    if len(lhs) != len(rhs) or not np.isfinite(alpha) or alpha <= 0:
        raise ValueError("Expected equal-length columns and finite alpha > 0.")
    x, _ = pd.factorize(lhs)
    y, _ = pd.factorize(rhs)
    mask = (x >= 0) & (y >= 0) & (np.asarray(lhs) != "") & (np.asarray(rhs) != "")
    x, y = x[mask], y[mask]
    n = len(x)
    if not n:
        raise ValueError("No complete rows for this column pair.")
    _, x, a = np.unique(x, return_inverse=True, return_counts=True)
    _, y, b = np.unique(y, return_inverse=True, return_counts=True)
    nx, ny = len(a), len(b)
    if nx == n or ny == 1:
        return dict.fromkeys(MEASURES, 1.0)

    _, joint = np.unique(x.astype(np.int64) * ny + y, return_counts=True)
    hx, hy, hxy = (entropy(c, n) for c in (a, b, joint))
    conditional = max(0.0, hxy - hx)
    first, second = sorted((histogram(a), histogram(b)))
    expected_conditional = expected_joint_entropy(n, first, second) - hx
    bias_corrected = max(0.0, expected_conditional - conditional)

    total = n + alpha * nx * ny
    smoothed_x = entropy(a + ny * alpha, total)
    smoothed_y = entropy(b + nx * alpha, total)
    empty_cells = nx * ny - len(joint)
    smoothed_joint = entropy(joint + alpha, total) - empty_cells * xlogy(alpha, alpha) / total
    scores = (
        1 - conditional / LN2,
        1 - conditional / hy,
        bias_corrected / hy,
        bias_corrected / expected_conditional if expected_conditional > 0 else 0.0,
        1 - (smoothed_joint - smoothed_x) / smoothed_y,
    )
    return dict(zip(MEASURES, np.clip(scores, 0, 1).tolist()))
