# !pip install langchain langchain-google-genai

# **# INitialize model**

import os
import sys
import requests
from langchain.chat_models import init_chat_model

# Reconfigure stdout/stderr to use UTF-8 for printing unicode characters on Windows
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# Try loading environment variables from a .env file for local development
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

api_key = os.environ.get('gemini_api') or os.environ.get('GEMINI_API_KEY')
model = init_chat_model(
    "google_genai:gemini-2.5-flash",
    api_key = api_key
)


twelvedata_api_key = os.environ.get('TWELVE_DATA_API')

url = "https://api.twelvedata.com/price"
params = {
    "symbol": "INFY:NSE",
    "apikey": twelvedata_api_key
}

response = requests.get(url, params=params)
print(response.json())

from langchain.tools import tool

@tool

def get_stock_price(symbol: str) -> str:
  """Get the current market price for a stock. Example: ticker='INFY'"""
  url = "https://api.twelvedata.com/price"
  params = {"symbol": symbol, "apikey": twelvedata_api_key}
  response = requests.get(url, params = params)
  data = response.json()
  if 'price' not in data:
    return f"Could not fetch price for {symbol}: {data.get('message', 'Unknown Error')}"
  return f"{symbol} current price: ${float(data['price']):.2f}"

url = 'https://api.twelvedata.com/time_series'
params = {
    "symbol": "INFY:NSE",
    "interval": "1day",
    "outputsize": "10",
    "apikey": twelvedata_api_key
}

response = requests.get(url, params = params)
print(response.json())

@tool
def get_price_history(ticker: str) -> str:
    """Get the last 10 days of closing prices for a stock. Example: ticker='AAPL'"""
    url = "https://api.twelvedata.com/time_series"
    params = {
        "symbol": ticker,
        "interval": "1day",
        "outputsize": "10",
        "apikey": twelvedata_api_key
    }
    response = requests.get(url, params=params)
    data = response.json()
    if "values" not in data:
        return f"Could not fetch price history for {ticker}: {data.get('message', 'Unknown error')}"
    prices = [
        f"  {item['datetime']}: ${float(item['close']):.2f}"
        for item in reversed(data["values"])
    ]
    return f"{ticker} closing prices (last 10 days):\n" + "\n".join(prices)

url = "https://api.twelvedata.com/rsi"
params = {
    "symbol": "AAPL",
    "interval": "1day",
    "time_period": "14",
    "apikey": twelvedata_api_key
}

response = requests.get(url, params=params)
print(response.json())

@tool
def calculate_rsi(ticker: str) -> str:
    """Calculate the current RSI for a stock to check if it is overbought or oversold. Example: ticker='AAPL'"""
    url = "https://api.twelvedata.com/rsi"
    params = {
        "symbol": ticker,
        "interval": "1day",
        "time_period": "14",
        "apikey": twelvedata_api_key
    }
    response = requests.get(url, params=params)
    data = response.json()
    if "values" not in data:
        return f"Could not fetch RSI for {ticker}: {data.get('message', 'Unknown error')}"
    rsi = float(data["values"][0]["rsi"])
    if rsi > 70:
        signal = "Overbought — price may drop soon"
    elif rsi < 30:
        signal = "Oversold — price may rise soon"
    else:
        signal = "Normal"
    return f"{ticker} RSI(14): {rsi:.1f} → {signal}"

url = "https://api.twelvedata.com/sma"
params = {
    "symbol": "AAPL",
    "interval": "1day",
    "time_period": "50",
    "apikey": twelvedata_api_key
}

response = requests.get(url, params=params)
print(response.json())

@tool
def get_sma(ticker: str) -> str:
    """Get the 50-day and 200-day Simple Moving Averages to check the long-term price trend. Example: ticker='AAPL'"""
    base_params = {
        "symbol": ticker,
        "interval": "1day",
        "apikey": twelvedata_api_key
    }

    response_50 = requests.get(
        "https://api.twelvedata.com/sma",
        params={**base_params, "time_period": "50"}
    )
    response_200 = requests.get(
        "https://api.twelvedata.com/sma",
        params={**base_params, "time_period": "200"}
    )

    data_50 = response_50.json()
    data_200 = response_200.json()

    if "values" not in data_50 or "values" not in data_200:
        return f"Could not fetch SMA for {ticker}"

    sma_50 = float(data_50["values"][0]["sma"])
    sma_200 = float(data_200["values"][0]["sma"])

    if sma_50 > sma_200:
        trend = "Golden Cross — long-term uptrend (Bullish)"
    else:
        trend = "Death Cross — long-term downtrend (Bearish)"

    return f"{ticker} 50-day SMA: ${sma_50:.2f} | 200-day SMA: ${sma_200:.2f} | {trend}"

system_prompt = """You are a stock trading analyst.

When asked to analyse a stock, follow these steps in order:
1. Get the current price → get_stock_price
2. Get the recent price history → get_price_history
3. Calculate RSI → calculate_rsi
4. Get the 50-day and 200-day SMA → get_sma

Then output your analysis in this format:

DECISION: BUY / SELL / HOLD
CONFIDENCE: High / Medium / Low

Current Price: $[price]
Recent trend: [describe the direction from price history]

RSI(14): [value] → [Overbought / Neutral / Oversold]
SMA: [Golden Cross / Death Cross] — [short explanation]

Rationale: [2 sentences explaining the decision based on the signals above]

Do not skip any tool. Always run all four before giving a decision."""

# **create Agents**

from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=[get_stock_price, get_price_history, calculate_rsi, get_sma],
    system_prompt=system_prompt
)

response = agent.invoke({
    "messages": [{"role": "user", "content": "Should I buy Apple stock?"}]
})
print(response["messages"][-1].content[0]["text"])
