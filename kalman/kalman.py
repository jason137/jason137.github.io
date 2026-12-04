"""Kalman filter for a regression whose coefficients drift as random walks."""

from typing import NamedTuple

import numpy as np
from numba import njit


class FilterResult(NamedTuple):
    """Output of one filter run over T periods and k states.

    Attributes:
        forecast: (T,) forecast of y_t made with states through t-1.
        forecast_var: (T,) variance of that forecast.
        state: (T, k) state estimate after seeing y_t.
        state_var: (T, k) variance of each state after seeing y_t.
        gain: (T, k) Kalman gain applied at t (zero where y_t is missing).
    """

    forecast: np.ndarray
    forecast_var: np.ndarray
    state: np.ndarray
    state_var: np.ndarray
    gain: np.ndarray


@njit(cache=True)
def _filter_loop(y, X, q, r, m0, p0):
    """Run the predict/update recursion. See `run_filter` for arguments."""
    T, k = X.shape
    forecast = np.empty(T)
    forecast_var = np.empty(T)
    state = np.empty((T, k))
    state_var = np.empty((T, k))
    gain = np.zeros((T, k))
    m = m0.copy()
    P = np.diag(p0)
    Q = np.diag(q)
    for t in range(T):
        # Predict: states are random walks, so the mean carries over and
        # the uncertainty grows by the drift variance.
        P = P + Q
        h = X[t]
        Ph = P @ h
        forecast[t] = h @ m
        forecast_var[t] = h @ Ph + r
        # Update: skipped when the observation is missing.
        if not np.isnan(y[t]):
            K = Ph / forecast_var[t]
            m = m + K * (y[t] - forecast[t])
            P = P - np.outer(K, Ph)
            P = (P + P.T) / 2  # keep symmetric against rounding
            gain[t] = K
        state[t] = m
        state_var[t] = np.diag(P)
    return forecast, forecast_var, state, state_var, gain


def run_filter(y, X, q, r, m0, p0):
    """Filter y_t = X_t . state_t + noise, with random-walk states.

    Args:
        y: (T,) observations; NaN marks a missing period (predict only).
        X: (T, k) regressors known when y_t is forecast.
        q: (k,) drift variance of each state per period.
        r: Observation noise variance.
        m0: (k,) starting state means.
        p0: (k,) starting state variances.

    Returns:
        FilterResult with forecasts, state estimates, variances and gains.
    """
    as_float = lambda a: np.ascontiguousarray(a, dtype=np.float64)
    return FilterResult(*_filter_loop(
        as_float(y), as_float(X), as_float(q), float(r), as_float(m0), as_float(p0)))
