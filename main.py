import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import numpy as np
from arch import arch_model


def load_stocks():

    """Load in SPY via the yfinance, and gather the price history"""

    #Load spy stock through yfinance library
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

    #Use arch library to establish the garch(1,1) model
    garch_model = arch_model(y=copy, mean="Constant", p=1,o=0,q=1)

    return garch_model


def fit_and_forecast(garch_returns):

    """Function will fit and forecast results so we can plot"""

    #Fit model
    fitted = garch_returns.fit()

    #Forecast 60 days ahead
    forecast = fitted.forecast(horizon=60)

    #Find the codntional volatiltiy
    condtional_volatility = fitted.conditional_volatility

    #Establish the forecasted variance
    future = forecast.variance


    origin_date = future.index[-1]

    horz = future.shape[1]
    
    future_dates = pd.date_range(
            start=origin_date+ pd.Timedelta(days=1), 
            periods=horz, 
            freq="B")
     
    time_series_future = future.iloc[-1]
    time_series_future.index = future_dates
    
    return time_series_future, condtional_volatility

def plot_data(fitted, forecast):
    
    """Plot the historical and forecasted data using matplotlib"""

    #Gather last 25 years and the volatility
    historical_dates = fitted.index
    condtional_volatility = fitted.values

    #Gather the next 60 days and the forecasted volatility of those days
    forecasted_horizion = forecast.index
    forecasted_volatility = np.sqrt(forecast.values)
    
    #Plot both the past and future dates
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

    #Calulate benchmark Absoulte Error and Sign Error
    benchmark = sum(np.square(held_out.iloc[-60:].values))[0] * 10000

    benchmark_abe = abs(relaized_variance - benchmark)

    benchmark_sgne = benchmark - relaized_variance

    return relaized_variance, forecasted_variance, absoulte_error, sign_error, benchmark, benchmark_abe, benchmark_sgne
    

def expanding_window_testing(stock):

    """We will use the backtest function to implement an expanding window algorthim to test 300 trading days"""

    #Intiliaze list to store every iteration of data
    lst = []

    #Loop from previous days, incrementing back every 5 days (week of trading days)
    for i in range(300, 59, -5):

        results = {}   

        #Gather results for each iteration of days 
        rv,fv,abe,se, bm, bme, bmse = backtest(stock[:len(stock)-(i-60)])

        #Store results for iteration
        results["Iteration"] = i
        results["Realized Variance"] = rv
        results["Forecasted Varaince"] = fv
        results["Benchmark"] = bm
        results["GARCH Absoulte Error"] = abe
        results["GARCH Sign Error"] = se
        results["Benchmark Absoulte Error"] = bme
        results["Benchmark Sign Error"] = bmse

        lst.append(results)

    #Convert data into dataframe
    return pd.DataFrame(lst)


def performance_metrics(backtested_dataframe):

    """Test the performance of both the GARCH model and historical benchmark. Will use the following 3 metrics:
        
        1. Mean of error (MAE)
        2. Root mean squared error (RMSE)
        3. Mean forecast error (MFE)

    """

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


    #Store all results in a pandas dataframe for analyzation
    metrics = pd.DataFrame()

    metrics.index = ["MAE", "RMSE", "MFE"]
    metrics["GARCH"] = [g_mae, g_rmse, g_mfe]
    metrics["Benchmark"] = [b_mae, b_rmse, b_mfe]
   
    return metrics
    
def main():

    stocks = load_stocks()

    #Calculate log returns and save a copy for backtesting
    log_returns = returns_calculation(stocks)
    backtesting_returns = log_returns.copy()

    garch_returns = garch_modeling(log_returns)

    future_forecast, past_days = fit_and_forecast(garch_returns)

    #Plot the forecast and hisotorical data
    plot_data(past_days, future_forecast)

    backtest_restuls = expanding_window_testing(backtesting_returns)

    metrics_dateframe = performance_metrics(backtest_restuls)

    
if __name__ == "__main__":

    main()
