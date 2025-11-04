from orderbook import build_order_books_until_update, get_top_10, calc_amount_ahead, OrderBookSide
import math
import pandas as pd
import sys

# Constants
update_number = 2025
orderbook_file = "data/orderbooks.csv"
trades_file = "data/trades.csv"


def calculate_lambda_from_trade_data(trades_file: str) -> float:
    """
    Calculate LAMBDA parameter from trade data.
    LAMBDA is the median of notional order sizes (price × quantity).
    This represents the typical trade size in USDT and is used as the scale parameter
    for the exponential distribution modeling expected execution amounts.
    """
    df = pd.read_csv(trades_file, skiprows=1, header=None,
                     names=["timestamp", "symbol", "price", "quantity", "buyer_maker"])
    df['notional'] = df['price'] * df['quantity']
    lambda_value = df['notional'].median()
    return lambda_value


# LAMBDA will be calculated in main when needed


def cumulative_probability(x, lambda_param: float):
    """
    Calculate cumulative probability using exponential distribution.
    
    Args:
        x: The value at which to evaluate the cumulative probability
        lambda_param: The scale parameter (LAMBDA) for the exponential distribution
    
    Returns:
        Cumulative probability P(X <= x)
    """
    if x < 0:
        return 0
    return 1 - math.exp(-x / lambda_param)


def inverse_cumulative_probability(target_probability, lambda_param: float):
    """
    Calculate inverse cumulative probability (quantile) for exponential distribution.
    
    Args:
        target_probability: The target cumulative probability
        lambda_param: The scale parameter (LAMBDA) for the exponential distribution
    
    Returns:
        The value x such that P(X <= x) = target_probability
    """
    if target_probability <= 0:
        return 0
    return -lambda_param * math.log(1 - target_probability)


def expected_partial_fill(amount_ahead, bid_size, price, lambda_param: float, threshold=0.99):
    """
    Calculate expected partial fill amount for an order.
    
    Args:
        amount_ahead: Total volume ahead of the order
        bid_size: Size of the order
        price: Price of the order
        lambda_param: LAMBDA parameter for exponential distribution
        threshold: Threshold for probability approximation
    
    Returns:
        Expected amount that will be filled
    """
    start = amount_ahead - bid_size
    end = amount_ahead

    prob_start = cumulative_probability(start * price, lambda_param)
    prob_end = cumulative_probability(end * price, lambda_param)

    target_probability = (prob_end + prob_start) / 2

    # If target_probability is too close to 1, get simply average
    if target_probability > threshold:
        return (start + end) / 2 - start

    expected_money_spend = inverse_cumulative_probability(target_probability, lambda_param)

    # Dividing it by price and subtract start to find the expected partial fill amount
    expected_fill = (expected_money_spend / price) - start
    return expected_fill


def calculate_expected_profit(mid_price, price, amount_ahead, bid_size, lambda_param: float):
    """
    Calculate expected profit for an order.
    
    Considers both complete fill and partial fill scenarios.
    
    Args:
        mid_price: Current mid-price (average of best bid and ask)
        price: Price of the order
        amount_ahead: Total volume ahead of the order
        bid_size: Size of the order
        lambda_param: LAMBDA parameter for exponential distribution
    
    Returns:
        Expected profit value
    """
    prob_complete = 1 - cumulative_probability(amount_ahead * price, lambda_param)
    profit_complete = abs(mid_price - price) * bid_size * prob_complete

    prob_partial = cumulative_probability(amount_ahead * price, lambda_param) - cumulative_probability(
        (amount_ahead - bid_size) * price, lambda_param)
    executed_amount_partial = expected_partial_fill(amount_ahead, bid_size, price, lambda_param)
    profit_partial = abs(mid_price - price) * executed_amount_partial * prob_partial

    total_profit = profit_complete + profit_partial
    return total_profit


def calculate_top_10_profits(top_10, symbol, lambda_param: float):
    """
    Calculate expected profits for top 10 bids and asks.
    
    Args:
        top_10: Dictionary containing top_bids and top_asks
        symbol: Trading symbol
        lambda_param: LAMBDA parameter for exponential distribution
    
    Returns:
        Tuple of (bid_profits, ask_profits) lists
    """
    bids = top_10["top_bids"]
    asks = top_10["top_asks"]

    if bids and asks:
        mid_price = (bids[0][0] + asks[0][0]) / 2
    else:
        mid_price = 0

    bid_p = []
    for bid in bids:
        bid_amount_ahead = calc_amount_ahead(symbol, OrderBookSide.BIDS, bid[0])
        bid_p.append(calculate_expected_profit(mid_price, bid[0], bid_amount_ahead, bid[1], lambda_param))

    ask_p = []
    for ask in asks:
        ask_amount_ahead = calc_amount_ahead(symbol, OrderBookSide.ASKS, ask[0])
        ask_p.append(calculate_expected_profit(mid_price, ask[0], ask_amount_ahead, ask[1], lambda_param))

    return bid_p, ask_p


if __name__ == "__main__":
    """
    Case Study 3: Order Profitability
    Takes input: symbol
    Calculates order book state at 2025th update and outputs expected profit for top 10 bids and asks
    """
    # Get input from command line arguments or user input
    if len(sys.argv) >= 2:
        symbol = sys.argv[1]
    else:
        # Interactive input if command line argument not provided
        symbol = input("Enter symbol (e.g., HMSTRUSDT): ").strip()
    
    # Build order book until 2025th update
    print(f"Building order book until {update_number}th update...")
    build_order_books_until_update(orderbook_file, update_number)
    
    # Calculate LAMBDA from trade data analysis
    print("Calculating LAMBDA parameter from trade data...")
    LAMBDA = calculate_lambda_from_trade_data(trades_file)
    print(f"LAMBDA calculated from trade data: {LAMBDA:.2f}\n")
    
    # Get top 10 bids and asks for the symbol
    top_10 = get_top_10(symbol)
    
    if not top_10["top_bids"] and not top_10["top_asks"]:
        print(f"Error: Symbol '{symbol}' not found in order book.")
        sys.exit(1)
    
    # Calculate expected profits
    bid_profits, ask_profits = calculate_top_10_profits(top_10, symbol, LAMBDA)
    
    # Output results
    print(f"Expected Profits for {symbol} (Order Book at {update_number}th update):\n")
    
    print("Top 10 Bids:")
    for i, ((price, volume), profit) in enumerate(zip(top_10["top_bids"], bid_profits), 1):
        print(f"  {i}. Price: {price:8f}, Volume: {volume:12.2f}, Expected Profit: {profit:.10f}")
    
    print("\nTop 10 Asks:")
    for i, ((price, volume), profit) in enumerate(zip(top_10["top_asks"], ask_profits), 1):
        print(f"  {i}. Price: {price:8f}, Volume: {volume:12.2f}, Expected Profit: {profit:.10f}")
