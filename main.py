import pandas as pd
import yfinance as yf
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np


def load_stocks():

    """Load in SPY via the yfinance, and gather the price history"""

    spy = yf.download("SPY", period = "25y")

    
    return spy


def returns_calculation(stocks):

    """Load up the stock dataframe, extract the prices for each, and calculate the logrhimic close."""

    #Open and close from prices for stocks
    prices = stocks[['Close']]

    
    prices['Returns'] = np.log(prices["Close"]) - np.log(prices["Close"].shift(1))

    
    return prices.dropna().drop(columns =["Close"])


def main():

    stocks = load_stocks()

    log_returns = returns_calculation(stocks)

    print(log_returns)

if __name__ == "__main__":

    main()


