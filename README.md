# AI Stock Trading Analyst Agent

An AI-powered stock trading agent built using **LangChain** and **Gemini 2.5 Flash**. The agent utilizes custom financial tools to gather real-time data from the **Twelve Data API**, analyzes technical indicators, and produces formatted trading recommendations (`BUY`, `SELL`, or `HOLD`).

## Features

- **Multi-Tool Financial Analysis**: The agent queries and evaluates:
  1. **Current Stock Price** (real-time ticker lookup)
  2. **10-Day Closing Price History** (recent price trends)
  3. **Relative Strength Index (RSI)** (identifies overbought/oversold conditions)
  4. **Simple Moving Averages (50-day & 200-day SMAs)** (identifies long-term bull/bear trends)
- **Structured Recommendation Outputs**: Provides a clear decision, confidence score, visual highlights, and rationale.
- **Local & Colab Compatibility**: Adapted to run locally via `.env` files while preserving mock structures to avoid IDE linting warnings.

---

## Installation & Setup

### 1. Install Dependencies
Make sure you have Python installed, then run the following command to install the required packages:

```bash
pip install langchain langchain-google-genai python-dotenv requests tenacity
```

### 2. Configure API Keys
You will need two API keys:
1. **Gemini API Key**: Obtainable for free from [Google AI Studio](https://aistudio.google.com/).
2. **Twelve Data API Key**: Obtainable from [Twelve Data](https://twelvedata.com/).

Create a `.env` file in the root folder of the project (if it doesn't already exist) and paste your keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
TWELVE_DATA_API=your_twelve_data_api_key_here
```

---

## How to Run

Execute the main Python script in your terminal to see the agent in action:

```bash
python building_trading_agent.py
```

### Example Output
When executed, the agent will dynamically fetch data and print a structured report:

```text
DECISION: HOLD
CONFIDENCE: Low

Current Price: $312.81
Recent trend: The stock has shown an upward trend over the last 10 days.

RSI(14): 62.4 → Neutral
SMA: Could not fetch SMA for AAPL — Cannot determine Golden Cross / Death Cross without SMA data.

Rationale: The stock has shown an upward trend in recent days, and the RSI indicates a neutral position. However, without the 50-day and 200-day Simple Moving Averages, a comprehensive long-term trend analysis cannot be performed, leading to a cautious hold decision.
```

---

## Project Structure

- `building_trading_agent.py`: Main Python script containing the LangChain agent definition, custom tools, and prompt configuration.
- `.env`: Contains your secret API credentials (ignored by Git for security).
- `google/colab/`: Local fallback package mimicking Colab's `userdata` module to allow code buffers and notebooks to load cleanly without editor warnings.
