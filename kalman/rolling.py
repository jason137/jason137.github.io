"""Rolling least squares benchmark, predicting each month from earlier months only."""

from typing import NamedTuple

import numpy as np
from statsmodels.regression.rolling import RollingOLS


class RollingResult(NamedTuple):
    """Output of one rolling regression over T periods and k regressors.

    Attributes:
        forecast: (T,) prediction of y_t from coefficients fitted through t-1.
        params: (T, k) coefficients fitted on the window ending at t.
    """

    forecast: np.ndarray
    params: np.ndarray


def rolling_ols(y, X, window, min_obs):
    """Fit y on X over a trailing window and predict one period ahead.

    The coefficients used to predict period t are fitted on the window that
    ends at t-1, so the prediction never sees y_t. Until `window` periods
    exist the window grows from `min_obs`. Missing y values are left out of
    each window.

    Args:
        y: (T,) observations; NaN marks a missing period.
        X: (T, k) regressors known when y_t is predicted.
        window: Window length in periods.
        min_obs: Fewest observations a window may hold.

    Returns:
        RollingResult; `forecast` is NaN until the first window is full enough.
    """
    fit = RollingOLS(y, X, window=window, min_nobs=min(min_obs, window),
                     expanding=True, missing="drop").fit(params_only=True)
    params = np.asarray(fit.params)
    forecast = np.full(len(y), np.nan)
    forecast[1:] = np.sum(X[1:] * params[:-1], axis=1)
    return RollingResult(forecast, params)
