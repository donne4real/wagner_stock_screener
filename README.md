# Stock Screener "Vibe Coder"

This Python script is a stock screener that analyzes tickers from NASDAQ and NYSE based on 5 investment philosophies.

## Features

- **Data Retrieval**: Fetches daily historical data (3 years) and fundamental info using `yfinance`.
- **Universe**: Dynamically fetches tickers using `yahoo_fin`.
- **Theories**:
    1.  **Value (Buffett)**: P/E < 15 and ROE > 15%.
    2.  **Deep Value (Graham)**: P/B < 1.0 and Debt/Equity < 50%.
    3.  **Growth (Lynch)**: PEG < 1.0 and YoY Revenue Growth > 20%.
    4.  **Momentum**: Price > 200-day SMA.
    5.  **Dividend Income**: Yield > 3% and Payout Ratio < 60%.
- **Output**: Exports a list of stocks that pass at least one theory to `screener_results.xlsx`.

## Prerequisites

You need Python installed. Then install the required libraries:

```bash
pip install yfinance pandas openpyxl yahoo_fin requests_html
```

## How to Run

1.  Open `stock_screener.py`.
2.  (Optional) Adjust the `limit` parameter in the `main()` function if you want to scan more stocks (default is 50 for testing).
3.  Run the script:

```bash
python stock_screener.py
```

4.  Check the generated `screener_results.xlsx` file.

## Notes

- The script uses `time.sleep(1)` between requests to respect Yahoo Finance's rate limits.
- Scanning the entire market (12,000+ stocks) will take a significant amount of time (hours).
- Ensure you have a stable internet connection.
