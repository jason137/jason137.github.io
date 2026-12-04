"""Recursive least squares with exponential forgetting, predicting one period ahead."""

from typing import NamedTuple

import numpy as np
from numba import njit


class RlsResult(NamedTuple):
    """Output of one recursive regression over T periods and k regressors.

    Attributes:
        forecast: (T,) prediction of y_t from coefficients updated through t-1.
        params: (T, k) coefficients after seeing y_t.
    """

    forecast: np.ndarray
    params: np.ndarray


@njit(cache=True)
def _rls_loop(y, X, lam, theta0, P0):
    """Run the recursion. See `rls` for arguments."""
    T, k = X.shape
    forecast = np.empty(T)
    params = np.empty((T, k))
    theta = theta0.copy()
    P = P0.copy()
    for t in range(T):
        x = X[t]
        forecast[t] = x @ theta
        # Update: skipped when the observation is missing.
        if not np.isnan(y[t]):
            Px = P @ x
            K = Px / (lam + x @ Px)
            theta = theta + K * (y[t] - forecast[t])
            # Dividing by lam is the forgetting: old data loses weight each period.
            P = (P - np.outer(K, Px)) / lam
            P = (P + P.T) / 2  # keep symmetric against rounding
        params[t] = theta
    return forecast, params


def rls(y, X, span, theta0, p0):
    """Fit y on X by exponentially weighted recursive least squares.

    An observation j periods old carries weight lam**j, with
    lam = 1 - 2 / (span + 1): the usual moving-average convention under which
    a span of N periods has the same average data age as an N-period window.
    One forgetting rate applies to every coefficient.

    Args:
        y: (T,) observations; NaN marks a missing period (no update).
        X: (T, k) regressors known when y_t is predicted.
        span: Span in periods; sets the forgetting factor.
        theta0: (k,) starting coefficients.
        p0: (k,) starting coefficient variances, in units of the noise variance.

    Returns:
        RlsResult with one-step-ahead forecasts and the coefficient path.
    """
    as_float = lambda a: np.ascontiguousarray(a, dtype=np.float64)
    lam = 1.0 - 2.0 / (span + 1.0)
    return RlsResult(*_rls_loop(as_float(y), as_float(X), lam, as_float(theta0),
                                np.diag(as_float(p0))))
