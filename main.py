import pandas as pd
import yfinance as yf
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from arch import arch_model


def load_stocks():

    """Load in SPY via the yfinance, and gather the price history"""

    spy = yf.download("SPY", period = "25y")

    return spy[['Close']]


def returns_calculation(stocks):

    """Load up the stock dataframe, extract the prices for each, and calculate the logrihmic price."""

    #Open and close from prices for stocks
    prices = stocks.copy()

    #Log returns
    prices['Returns'] = np.log(prices["Close"]) - np.log(prices["Close"].shift(1))

    
    return prices.dropna().drop(columns =["Close"])


def garch_modeling(returns):

    """Function will use the arch library to use ARCH and GARCH models to forecast volatility """

    #Scale log returns to a percentage
    copy = returns.copy()

    copy["Returns"] *= 100
    garch_model = arch_model(y=copy, mean="Constant", p=1,o=0,q=1)

    return garch_model


def fit_and_forecast(garch_returns):

    """Function will fit and forecast results so we can plot"""

    #Fit model
    fitted = garch_returns.fit()

    #Forecast 60 days ahead
    forecast = fitted.forecast(horizon=60)

    condtional_volatility = fitted.conditional_volatility
    future = forecast.variance

    origin_date = future.index[-1]
    horz = future.shape[1]
    
    future_dates = x_b = pd.date_range(
            start=origin_date+ pd.Timedelta(days=1), 
            periods=horz, 
            freq="B")
     
    time_series_future = future.iloc[-1]
    time_series_future.index = future_dates
    
    return time_series_future, condtional_volatility

def plot_data(fitted, forecast):

    historical_dates = fitted.index
    condtional_volatility = fitted.values

    forecasted_horizion = forecast.index
    forecasted_volatility = np.sqrt(forecast.values)
    
    
    plt.figure(figsize=(10,5))
    plt.plot(historical_dates, condtional_volatility, label = "Historical Volatility", color = "steelblue")
    plt.plot(forecasted_horizion, forecasted_volatility, label="Forecast volatility", color = "darkorange", linestyle ="--")
        
    
    plt.title("GARCH Volatility: Historical vs. Forecast")
    plt.ylabel("Volatility (%)")
    plt.xlabel("Dates")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()


def backtest(log_returns):

    """Backtesting function to test the usefulness of the volatility prediction model"""

    #Leave out the last 60 days
    held_out = log_returns.iloc[:-60]

    #Isolate the last 60 days
    isolated_days = log_returns.iloc[-60:]

    #Apply garch model, and forecast and fit it
    garch_model = garch_modeling(held_out)
    forecasted, _ =  fit_and_forecast(garch_model)

    #Calculate the relaized movument
    relaized_variance = sum(np.square(isolated_days.values))[0] * 10000

    #Calculate prediction
    forecasted_variance = sum(forecasted.values)

    #How far apart the realized and forecasted variance were
    absoulte_error = abs(relaized_variance - forecasted_variance)

    #True sign of the opperation
    sign_error = forecasted_variance - relaized_variance

    #Include Benchmark
    benchmark = sum(np.square(held_out.iloc[-60:].values))[0] * 10000

    benchmark_abe = abs(relaized_variance - benchmark)

    benchmark_sgne = benchmark - relaized_variance

    return relaized_variance, forecasted_variance, absoulte_error, sign_error, benchmark, benchmark_abe, benchmark_sgne
    

def expanding_window_testing(stock):

    """We will use the backtest function to implement an expanding window algorthim to test 300 trading days"""

    lst = []

    for i in range(300, 59, -5):

        results = {}    
        rv,fv,abe,se, bm, bme, bmse = backtest(stock[:len(stock)-(i-60)])

        results["Iteration"] = i
        results["Realized Variance"] = rv
        results["Forecasted Varaince"] = fv
        results["Benchmark"] = bm
        results["GARCH Absoulte Error"] = abe
        results["GARCH Sign Error"] = se
        results["Benchmark Absoulte Error"] = bme
        results["Benchmark Sign Error"] = bmse

        lst.append(results)

    return pd.DataFrame(lst)


def performance_metrics(backtested_dataframe):

    """Implement a MAE, RMSE, and MFE to test the performance of the model"""

    n = 1/len(backtested_dataframe)

    #First we find the metrics for the garch model

    #Find mean of error
    g_sum_of_error = np.sum(backtested_dataframe["GARCH Absoulte Error"])
    g_mae = n * g_sum_of_error

    #Find root mean squared error
    g_squared_sum_error = np.sum(np.square(backtested_dataframe["GARCH Absoulte Error"]))
    g_rmse = np.sqrt(n * g_squared_sum_error)

    #Find mean forecast error
    g_sign_error_mean = np.sum(backtested_dataframe["GARCH Sign Error"])
    g_mfe = g_sign_error_mean * n

    #Secondly, find the metrics for the benchmark model
    
    b_sum_of_error = np.sum(backtested_dataframe["Benchmark Absoulte Error"])
    b_mae = n * b_sum_of_error

    b_squared_sum_error = np.sum(np.square(backtested_dataframe["Benchmark Absoulte Error"]))
    b_rmse = np.sqrt(n*b_squared_sum_error)

    b_sign_error_mean = np.sum(backtested_dataframe["Benchmark Sign Error"])
    b_mfe = b_sign_error_mean * n

    metrics = pd.DataFrame()

    metrics.index = ["MAE", "RMSE", "MFE"]
    metrics["GARCH"] = [g_mae, g_rmse, g_mfe]
    metrics["Benchmark"] = [b_mae, b_rmse, b_mfe]
   

    return metrics
    

def main():

    stocks = load_stocks()

    log_returns = returns_calculation(stocks)
    backtesting_returns = log_returns.copy()

    garch_returns = garch_modeling(log_returns)

    future_forecast, past_days = fit_and_forecast(garch_returns)

    #plot_data(past_days, future_forecast)

    backtest_restuls = expanding_window_testing(backtesting_returns)

    metrics_dateframe = performance_metrics(backtest_restuls)

    print(metrics_dateframe)
    
if __name__ == "__main__":

    main()
