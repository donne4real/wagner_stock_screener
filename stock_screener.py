import yfinance as yf
import pandas as pd
import time
import os
from yahoo_fin import stock_info as si

# Function to fetch tickers (already verified)
def get_tickers(limit=None):
    """
    Fetches ticker symbols for NASDAQ and NYSE.

    Args:
        limit (int, optional): Limit the number of tickers for testing purposes.
                               If None, fetches all.

    Returns:
        list: A list of ticker symbols.
    """
    try:
        print("Fetching NASDAQ tickers...")
        nasdaq = si.tickers_nasdaq()
        print(f"Found {len(nasdaq)} NASDAQ tickers.")

        print("Fetching NYSE/Other tickers...")
        # tickers_other() includes NYSE and other exchanges, but not NASDAQ.
        other = si.tickers_other()
        print(f"Found {len(other)} NYSE/Other tickers.")

        all_tickers = list(set(nasdaq + other)) # Combine and remove duplicates just in case
        # Filter out empty strings or non-string types
        all_tickers = [t for t in all_tickers if isinstance(t, str) and t.strip()]
        print(f"Total unique tickers: {len(all_tickers)}")

        if limit:
            print(f"Limiting to first {limit} tickers for testing.")
            return all_tickers[:limit]

        return all_tickers

    except Exception as e:
        print(f"Error fetching tickers: {e}")
        # Fallback list for demonstration if API fails
        fallback = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'BRK-B', 'JPM', 'JNJ']
        print(f"Using fallback list: {fallback}")
        return fallback

def check_theories(ticker_symbol):
    """
    Checks the ticker against 5 investment philosophies.

    Args:
        ticker_symbol (str): The stock ticker symbol.

    Returns:
        dict: A dictionary containing results for each theory (PASS/FAIL)
              and the ticker symbol. Returns None if data is insufficient.
    """
    try:
        ticker = yf.Ticker(ticker_symbol)

        # Fetch fundamental info
        # Note: 'info' dictionary can be slow to fetch.
        info = ticker.info

        # Check if we got valid info (sometimes yfinance returns empty info)
        if not info or 'regularMarketPrice' not in info:
             # Try to see if we have other critical keys, sometimes regularMarketPrice is missing but others are there
             if 'symbol' not in info:
                 # Likely invalid ticker or no data
                 return None

        # Fetch 3 years of history for Momentum calculation
        history = ticker.history(period="3y")

        if history.empty:
            return None

        # Calculate 200-day Simple Moving Average (SMA)
        # We need at least 200 days of data
        if len(history) < 200:
             sma_200 = None
        else:
             sma_200 = history['Close'].rolling(window=200).mean().iloc[-1]

        current_price = history['Close'].iloc[-1]

        # Initialize results dictionary
        results = {
            'Ticker': ticker_symbol,
            'Price': current_price,
            'Value (Buffett)': 'FAIL',
            'Deep Value (Graham)': 'FAIL',
            'Growth (Lynch)': 'FAIL',
            'Momentum': 'FAIL',
            'Dividend Income': 'FAIL'
        }

        # --- Theory 1: Value (Buffett) ---
        # P/E Ratio < 15 and ROE > 15%
        pe = info.get('trailingPE')
        roe = info.get('returnOnEquity')

        if pe is not None and roe is not None:
            # ROE is typically decimal (0.15 for 15%)
            if pe < 15 and roe > 0.15:
                results['Value (Buffett)'] = 'PASS'

        # --- Theory 2: Deep Value (Graham) ---
        # Price/Book < 1.0 and Debt-to-Equity < 0.5
        pb = info.get('priceToBook')
        de = info.get('debtToEquity')

        if pb is not None and de is not None:
            # DebtToEquity is typically percentage (50 for 50%)
            # Graham wanted < 0.5 (which is 50% usually represented as 50)
            if pb < 1.0 and de < 50:
                results['Deep Value (Graham)'] = 'PASS'

        # --- Theory 3: Growth (Lynch) ---
        # PEG Ratio < 1.0 and YoY Revenue Growth > 20%
        peg = info.get('pegRatio')
        rev_growth = info.get('revenueGrowth')

        if peg is not None and rev_growth is not None:
            # Revenue Growth is decimal (0.20 for 20%)
            if peg < 1.0 and rev_growth > 0.20:
                results['Growth (Lynch)'] = 'PASS'

        # --- Theory 4: Momentum ---
        # Current Price > 200-day SMA
        if sma_200 is not None:
            if current_price > sma_200:
                results['Momentum'] = 'PASS'

        # --- Theory 5: Dividend Income ---
        # Yield > 3% and Payout Ratio < 60%
        div_yield = info.get('dividendYield')
        payout = info.get('payoutRatio')

        if div_yield is not None and payout is not None:
            # Dividend Yield seems to be percentage (3 for 3%) based on recent checks (e.g. VZ 7.06)
            # Payout Ratio is decimal (0.60 for 60%)
            if div_yield > 3 and payout < 0.60:
                results['Dividend Income'] = 'PASS'

        return results

    except Exception as e:
        # print(f"Error processing {ticker_symbol}: {e}") # Optional: suppress noisy errors
        return None

def main():
    # 1. Get Tickers
    # NOTE: For demonstration/testing purposes, we limit the screener to the first 50 tickers.
    # To screen the ENTIRE market (thousands of stocks), remove the 'limit=50' argument.
    # Warning: Screening all stocks will take several hours due to rate limiting (time.sleep).
    tickers = get_tickers(limit=50)

    # 2. Process Stocks
    data = []
    print(f"Processing {len(tickers)} stocks...")

    for i, symbol in enumerate(tickers):
        print(f"[{i+1}/{len(tickers)}] Checking {symbol}...", end=" ", flush=True)

        try:
            result = check_theories(symbol)
            if result:
                # Check if it passed at least one theory
                passed_any = any(val == 'PASS' for key, val in result.items() if key != 'Ticker' and key != 'Price')

                if passed_any:
                    data.append(result)
                    print("PASSED at least one theory.")
                else:
                    print("No theories passed.")
            else:
                print("Skipped (No Data).")

        except Exception as e:
            print(f"Error: {e}")

        # Sleep to avoid rate limiting
        time.sleep(1) # 1 second delay

    # 3. Create DataFrame and Export
    if data:
        df = pd.DataFrame(data)

        # Reorder columns for better readability
        cols = ['Ticker', 'Price', 'Value (Buffett)', 'Deep Value (Graham)', 'Growth (Lynch)', 'Momentum', 'Dividend Income']
        # Ensure all cols exist (in case no data for some cols, though we init them)
        df = df[cols]

        output_file = "screener_results.xlsx"
        print(f"Saving results to {output_file}...")
        df.to_excel(output_file, index=False)
        print("Done!")
    else:
        print("No stocks passed the criteria.")

if __name__ == "__main__":
    main()
