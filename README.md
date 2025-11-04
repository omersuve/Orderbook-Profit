# Order Book & Profit Analysis

Case study solutions for order book management and expected profit calculation in cryptocurrency trading.

## Project Structure

```
.
├── src/
│   ├── orderbook.py      # Order book maintenance and query functions
│   └── profit.py         # Expected profit calculation using statistical models
├── data/
│   ├── orderbooks.csv    # Order book data file
│   └── trades.csv        # Trade data file
├── analysis.ipynb        # Trade data analysis and visualization
├── README.md             # This file
└── requirements.txt      # Python dependencies
```

## Features

### Order Book Management (`src/orderbook.py`)

- Process order book updates from CSV data
- Extract top 10 bids and asks for any symbol
- Calculate amount ahead for a given price level
- Find nearest worse price for a given price

### Expected Profit Calculation (`src/profit.py`)

- Statistical model for expected execution amounts
- Exponential distribution-based probability calculations
- Trade data-driven parameter estimation (LAMBDA)
- Expected profit calculation for top 10 bids and asks

## Installation

Install required packages:

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install pandas sortedcontainers numpy matplotlib seaborn
```

## Dependencies

- Python 3.11
- pandas ~= 2.2.3
- sortedcontainers ~= 2.4.0
- numpy ~= 2.2.1
- matplotlib ~= 3.10.0
- seaborn ~= 0.13.2

## Usage

### Order Book Module

#### Command Line Usage

```bash
python src/orderbook.py <data_file> <timestamp> <symbol>
```

Example:
```bash
python src/orderbook.py data/orderbooks.csv 1727682228717 SEIUSDT
```

#### Programmatic Usage

```python
import sys
sys.path.append('src')
from orderbook import build_order_books_until_timestamp, get_top_10, calc_amount_ahead, nearest_worse_price, OrderBookSide

# Build order book until a specific timestamp
build_order_books_until_timestamp("data/orderbooks.csv", 1727682228717)

# Get top 10 bids and asks
top_10 = get_top_10("SEIUSDT")
print(f"Top 10 Bids: {top_10['top_bids']}")
print(f"Top 10 Asks: {top_10['top_asks']}")

# Calculate amount ahead
test_price = 0.475
amount_ahead_bids = calc_amount_ahead("SEIUSDT", OrderBookSide.BIDS, test_price)
amount_ahead_asks = calc_amount_ahead("SEIUSDT", OrderBookSide.ASKS, test_price)
print(f"Amount Ahead (BIDS): {amount_ahead_bids}")
print(f"Amount Ahead (ASKS): {amount_ahead_asks}")

# Find nearest worse price
nearest_bids = nearest_worse_price("SEIUSDT", OrderBookSide.BIDS, test_price)
nearest_asks = nearest_worse_price("SEIUSDT", OrderBookSide.ASKS, test_price)
print(f"Nearest Worse Price (BIDS): {nearest_bids}")
print(f"Nearest Worse Price (ASKS): {nearest_asks}")
```

### Profit Calculation Module

#### Command Line Usage

```bash
python src/profit.py <symbol>
```

Example:
```bash
python src/profit.py HMSTRUSDT
```

#### Programmatic Usage

```python
import sys
sys.path.append('src')
from profit import calculate_top_10_profits, calculate_lambda_from_trade_data
from orderbook import build_order_books_until_update, get_top_10

# Build order book until 2025th update
build_order_books_until_update("data/orderbooks.csv", 2025)

# Calculate LAMBDA from trade data
LAMBDA = calculate_lambda_from_trade_data("data/trades.csv")
print(f"LAMBDA parameter: {LAMBDA:.2f}")

# Get top 10 bids and asks
top_10 = get_top_10("HMSTRUSDT")

# Calculate expected profits
bid_profits, ask_profits = calculate_top_10_profits(top_10, "HMSTRUSDT", LAMBDA)

# Output results
print(f"Expected Profits for Top 10 Bids: {bid_profits}")
print(f"Expected Profits for Top 10 Asks: {ask_profits}")
```

## Key Functions

### Order Book Functions

- `build_order_books_until_timestamp(data_file, timestamp)` - Build order book up to a specific timestamp
- `build_order_books_until_update(data_file, update_limit)` - Build order book up to Nth update for each symbol
- `get_top_10(symbol)` - Get top 10 bids and asks for a symbol
- `calc_amount_ahead(symbol, side, price)` - Calculate total volume ahead of a price level
- `nearest_worse_price(symbol, side, price)` - Find nearest worse price level

### Profit Calculation Functions

- `calculate_lambda_from_trade_data(trades_file)` - Calculate LAMBDA parameter from trade data (median of notional order sizes)
- `calculate_expected_profit(mid_price, price, amount_ahead, bid_size, lambda_param)` - Calculate expected profit for an order
- `calculate_top_10_profits(top_10, symbol, lambda_param)` - Calculate expected profits for top 10 bids and asks

## Data Files

- `data/orderbooks.csv` - Order book update messages
- `data/trades.csv` - Trade execution data

**Note:** Data files are not included in this repository due to their size. You need to provide your own data files in the `data/` directory.

## Notes

- The LAMBDA parameter is automatically calculated from trade data (median of notional order sizes)
- Order book uses `SortedDict` for efficient price-level queries
- Binary search is used for fast price lookups in order book operations

