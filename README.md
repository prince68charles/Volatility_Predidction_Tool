# Forecasting SPY volatility with GARCH(1,1)

**Can GARCH predict how much SPY will move over the next 60 trading days more accurately than a forecast based on the previous 60 days?**

In this backtest, the historical benchmark had **16.2% lower mean absolute error** than GARCH. The gap narrowed to **1.3%** when measured by root mean squared error. The models also tended to miss in opposite directions. GARCH overestimated variance on average, while the benchmark underestimated it.

## Research objective

SPY is an exchange-traded fund that tracks the S&P 500. A portfolio manager might want to estimate how widely its returns could fluctuate over the next three months. The direction of those returns is a separate question. A large gain and a large loss both contribute to volatility.

This project produces a daily volatility forecast and evaluates how well the model predicts **total variance over 60 trading days**. The comparison asks whether fitting a statistical model adds predictive value beyond assuming that recent market conditions will continue.

## Data and model

[The Python script](main.py) requests 25 years of daily SPY data through `yfinance`. It uses the returned `Close` column to calculate each trading day's log return from consecutive closing prices.

$$
r_t = 100 \ln\left(\frac{P_t}{P_{t-1}}\right)
$$

Here, $P_t$ is the closing price and $r_t$ is the log return in percentage points. The script drops the first observation because it has no previous close. It stores returns as decimals and converts them to percentage units for fitting. For squared decimal returns, the equivalent scaling factor is 10,000.

### Why GARCH?

Market volatility often clusters. Large moves tend to occur near other large moves, while quieter periods also tend to persist. A GARCH(1,1) model captures this behaviour by updating its variance estimate each day.

$$
\sigma_t^2 = \omega + \alpha \epsilon_{t-1}^2 + \beta \sigma_{t-1}^2
$$

The model estimates a constant mean daily return. A shock is the difference between the observed return and that estimated mean.

- **$\omega$** contributes a constant amount to daily variance.
- **$\alpha$** controls the response to yesterday's squared shock.
- **$\beta$** controls how much of yesterday's variance estimate carries forward.

When $\alpha + \beta < 1$, forecasts tend towards a long-run variance level. The closer the sum is to one, the more slowly the expected effect of a shock fades.

## Daily volatility forecast

The full-sample model produces 60 daily variance forecasts. Taking the square root of each gives the daily volatility shown on the chart. The historical line represents the model's estimates of past volatility.

[View historical volatility](https://github.com/user-attachments/assets/4074fcee-c37d-4577-a997-703ecbd78f60) · [View the 60-day forecast](https://github.com/user-attachments/assets/c1df7d12-d17e-4f73-ac2e-e8d044bbd447)

In the original run, the forecast appeared to approach **1.24% daily volatility** near the end of the horizon. This is an approximate chart reading. It describes the estimated standard deviation of a single day's return. The model's theoretical long-run volatility would require a separate calculation from its fitted parameters.

## How the backtest works

To evaluate forecasts against outcomes already available, the backtest moves the forecast date into the past. At each cutoff, both models have access only to information available through that date.

| Setting | Value |
|---|---|
| Evaluation period | Final 300 trading days |
| Forecast horizon | 60 trading days |
| Time between forecasts | 5 trading days |
| Forecasts per model | 49 |
| GARCH training window | All available returns through each cutoff, expanding over time |

Each row of the backtest compares three quantities in **squared percentage points**.

| Quantity | Calculation |
|---|---|
| GARCH forecast | Fit GARCH at the cutoff and sum the next 60 predicted daily variances. |
| Historical benchmark | Sum the squared returns from the 60 trading days ending at the cutoff. |
| Realised variance proxy | Sum the squared returns from the following 60 trading days. |

For example, the first forecast uses data available 300 trading days before the end of the sample. The backtest scores it against the next 60 returns. It then advances the cutoff by five trading days, refits GARCH and repeats. The final forecast is scored against the last 60 returns in the dataset.

## Results

For each model, the signed error equals forecasted variance minus realised variance. A positive error means the model overestimated variance. The following results come from the original run, rounded to two decimal places.

| Metric | GARCH(1,1) | Historical benchmark |
|---|---:|---:|
| Mean absolute error (MAE) | 22.94 | 19.23 |
| Root mean squared error (RMSE) | 29.02 | 28.64 |
| Mean forecast error (MFE) | +8.84 | −8.51 |

**Average accuracy.** MAE measures the average size of a miss, regardless of direction. The benchmark reduced MAE by 3.72 squared percentage points relative to GARCH. These are errors in cumulative variance, so an MAE of 22.94 does not mean the forecast was off by 22.94%.

**Larger misses.** RMSE gives more weight to large errors. The two models scored within 0.38 squared percentage points of each other. The benchmark's advantage was much smaller under this measure.

**Directional bias.** MFE averages signed errors, so overestimates and underestimates can cancel. The two models had similar absolute bias in opposite directions. GARCH's positive MFE alone provides no evidence that it anticipated volatility spikes better during market stress.

## Conclusion and limitations

The historical benchmark was more accurate for this sample and horizon. One possible explanation is that recent returns better represented conditions during the evaluation period. Testing that explanation would require comparing GARCH training windows of different lengths over the same forecast dates.

Three limitations affect how broadly the results apply.

- **Overlapping forecasts.** Consecutive tests share 55 of 60 trading days. A single large market move can affect many scores, so the 49 comparisons are not independent.
- **Limited coverage.** The training history spans roughly 25 years, but the evaluation covers only the final 300 trading days of one ETF. A longer backtest could show whether the ranking holds across different market conditions.
- **Measurement uncertainty.** Daily squared returns provide a noisy estimate of realised variance. Intraday observations could help capture movements that disappear between closing prices.

## Running the project

The original environment used Python 3.9.6. From the project directory on macOS or Linux, install the dependencies and run the script. The dependency filename below matches the repository spelling.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirments.txt
python main.py
```

Internet access is required to download SPY data. Close the chart window to let the backtest continue. The script calculates the metrics table without printing it. To run the backtest separately and display the table, use the following command in the activated environment.

```bash
python -c "import main as m; r = m.returns_calculation(m.load_stocks()); print(m.performance_metrics(m.expanding_window_testing(r)))"
```

The data request uses a rolling 25-year period. The original run did not record a fixed end date or archive the price data, so later runs may produce different results. The chart uses weekday labels, which can include exchange holidays. The backtest uses actual trading observations.
