import pandas as pd
import yfinance as yf
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from arch import arch_model

def load_stocks():

    """Load in SPY via the yfinance, and gather the price history"""

    spy = yf.download("SPY", period = "25y")

    return spy


def returns_calculation(stocks):

    """Load up the stock dataframe, extract the prices for each, and calculate the logrihmic price."""

    #Open and close from prices for stocks
    prices = stocks[['Close']]

    #Log returns
    prices['Returns'] = np.log(prices["Close"]) - np.log(prices["Close"].shift(1))

    
    return prices.dropna().drop(columns =["Close"])


def arch_modeling(returns):

    """Function will use the arch library to use ARCH and GARCH models to forecast volatility """

    pass


def main():

    stocks = load_stocks()

    log_returns = returns_calculation(stocks)

    

if __name__ == "__main__":

    main()


