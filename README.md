This is a program constructed to estimate future volatility based on the past 25 years of trading data of the SPY stock.


**Initial Process**

First, I started off my extracting the last 25 years (6920 trading days) of prices for the SPY stock through the yfinance tool. I then isolated the closing prices and proceeded to take the logarithmic returns of the closing price so we can use a time series analysis to start our prediction. 

**GARCH Process**

After calculating the logarithmic returns of SPY, we then scaled the returns to a percentage and used the arch library to fit the data into a GARCH(1,1) model to forecast volatility. I chose the GARCH model specifically because GARCH captures volatility clustering, i.e quiet periods followed by huge shifts in volatility (shock). This was useful because in the past 25 years, we have endured 3 major market shifts in volatility. 2001, 2008, and 2020.  


**Fitting and Forecasting**

After establishing the GARCH model, the model was then fit over the last 25 years, and foretasted 60 days into the future. 

Historical Data
<img width="1800" height="1094" alt="image" src="https://github.com/user-attachments/assets/4074fcee-c37d-4577-a997-703ecbd78f60" />


#Foretasted Data 
<img width="1800" height="1094" alt="image" src="https://github.com/user-attachments/assets/c1df7d12-d17e-4f73-ac2e-e8d044bbd447" />



