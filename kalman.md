---
title: Jason Dolatshahi
subtitle: Systematic Trading · Quantitative Research
article: true
nav:
  - name: Home
    url: index.html
  - name: Code
    url: https://github.com/jason137/jason137.github.io/tree/master/kalman
---

## Causal Filtering

In simple terms, a causal filter is a dynamic regression model that uses
recursive updates to produce forecasts in real
time.

The "causal" part of its name refers to the fact that it predicts values at
time `t` using
information up to time `t-1` only. Its recursive and causal nature ensures that
the filter's predictions remain current while maintaining a layer of structural
protection against lookahead bias.

It is called a "filter" because its purpose is to estimate a signal
in the presence of noise. Examples of causal filters include the exponentially
weighted moving average, recursive least squares, and the Kalman filter.

* * *

## The Kalman Filter

### Introduction

The Kalman filter was introduced in 1960, and was first applied at scale by
NASA to power the navigation systems for its Apollo space program, which led to
the moon landing in 1969.

Its simplicity and flexibility have made it
an indispensable piece of applied mathematics with applications across a wide
range of fields including navigation, robotics,
medical imaging, economics and finance.

### Description

The Kalman filter is implemented as a "state space model," meaning it starts
with an internal (theoretical) model of the dynamics of the system it aims to
measure and forecast. When these dynamics are linear and the errors are 
Gaussian, the Kalman filter provides the minimum-variance estimate of the
system's true state.

The state space formulation permits a wide range of modeling possibilities,
including noisy system behavior, noisy observations, and non-stationary
behavior.

The Kalman filter's forecasting machinery can be used to produce internal
monitoring and diagnostics that can alert the user to departures from expected 
behavior. It can also be used to implement adaptive behavior, allowing
the filter to change its decision rules in real time as a response to changes 
in its inputs (for example, trusting outliers less in a stable regime than it
would in a volatile regime).

* * *

## Example: Inflation Nowcast


**Is inflation really rising, or was this month a blip?**

Underlying inflation is hidden. Each monthly CPI print is a noisy reading of it: gasoline, used cars and airfares push it around.
A Kalman filter keeps a running guess of the hidden number and, each month, moves that guess part of the way toward the new print.
How far it moves depends on how unsure the guess is compared with how noisy the print is.

This note builds that filter twice on public data: once with nothing but the prints, and once with gasoline prices as a regressor.

### The Filter

The baseline model has one hidden state, the trend, which drifts slowly. The print is the trend plus noise.

```
print_t = trend_t + noise          noise variance r
trend_t = trend_{t-1} + drift      drift variance q
```

Each month the filter does four things.

```
P_pred = P + q                     less sure after a month passes
K      = P_pred / (P_pred + r)     how far to move
trend  = trend + K * (print - trend)
P      = (1 - K) * P_pred          more sure after seeing the print
```

- Only the ratio `q / r` matters. It is a view on how fast the trend moves compared with how noisy the prints are.
- Once `K` settles, this is an exponentially weighted moving average with weight `K`.
- The difference from a moving average is that `K` comes from the filter's own uncertainty. After a missing print it rises by itself, and with several hidden states each one gets its own speed.

### Baseline: One Hidden Level

![](kalman/figures/fig1_baseline.png){alt="Baseline filter at a twitchy and a sluggish setting"}

- Twitchy: the filter moves half of the way to every print, so it chases noise.
- Sluggish: it moves 4% of the way, so it is smooth but slow to accept the 2021 rise.
- Neither is wrong. The setting is a judgment about the world, and the filter makes that judgment explicit.

### Adding Gasoline

Much of the noise in the prints is gasoline. The second model lets the filter learn how much.

```
print_t = trend_t + beta_t * gas_t + noise
```

- `gas_t` is the monthly change in the average pump price.
- There are now two hidden states, the trend and the gas beta, each with its own drift variance. The beta is allowed to move far more slowly than the trend.
- Timing is honest: pump prices for a month are known when it ends, and the CPI for that month is released two weeks later. So this is a real forecast, made with states learned from earlier months only.

![](kalman/figures/fig2_gas.png){alt="Trend with gasoline explained, and the gas beta"}

| Check, Jan 1994 – Oct 2026 | Trend only | Trend + gas |
|:--|--:|--:|
| Forecast error, % per month | 0.35 | 0.17 |
| Correlation of trend with core CPI | 0.77 | 0.92 |
| Mean gap to core CPI, % per year | 0.61 | 0.29 |

- Gasoline alone halves the forecast error.
- The filtered trend lands close to core CPI, which the filter never sees. It gets there by learning one number instead of removing food and energy by hand.
- The gas beta settles near 0.045: a 10% move at the pump adds about 0.45% to that month's CPI. That is in line with gasoline's weight in the basket, roughly 3 to 5%.
- In the 1990s the beta is lower, between 0.01 and 0.02. Plain least squares on those years agrees, so it is a feature of the data.

* * *

## Caveats

- The variances are set by hand, not fitted. This is a toy for showing the mechanism.
- The data is not seasonally adjusted, so some seasonal pattern is treated as noise.
- Core CPI is drawn as a 12-month change, which lags the monthly trend by construction.
- October 2025 has no CPI print. The filter predicts through the gap without updating.

* * *

## Code and Data

- Code: [github.com/jason137/jason137.github.io/tree/master/kalman](https://github.com/jason137/jason137.github.io/tree/master/kalman). About 300 lines of Python; `poetry install`, then `poetry run python run.py`.
- Data: FRED series `CPIAUCNS`, `GASREGW` and `CPILFENS`, from the public download. No API key is needed.
