import pandas as pd
import yfinance as yf
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import warnings


def load_stocks():

    """Load in SPY via the yfinance, and gather the price history"""

    spy = yf.download("SPY", period = "25y")

    
    return spy



