import pandas as pd
import ast
from enum import Enum
from sortedcontainers import SortedDict

order_books = {}


class OrderBookSide(Enum):
    BIDS = "bids"
    ASKS = "asks"


def get_order_books():
    return order_books


def binary_search_bids(keys, target_price):
    left, right = 0, len(keys) - 1
    while left <= right:
        mid = (left + right) // 2
        if keys[mid] >= target_price:
            left = mid + 1
        else:
            right = mid - 1
    return left, right


def binary_search_asks(keys, target_price):
    left, right = 0, len(keys) - 1
    while left <= right:
        mid = (left + right) // 2
        if keys[mid] <= target_price:
            left = mid + 1
        else:
            right = mid - 1
    return left, right


def process_message(symbol, message, side):
    price, volume = float(message[0]), float(message[1])
    if symbol not in order_books:
        order_books[symbol] = {OrderBookSide.BIDS: SortedDict(lambda x: -x), OrderBookSide.ASKS: SortedDict()}
    if volume == 0:
        if price in order_books[symbol][side]:
            del order_books[symbol][side][price]
    else:
        order_books[symbol][side][price] = volume


def build_order_books_until_timestamp(data_file: str, timestamp: int):
    global order_books
    order_books.clear()

    df = pd.read_csv(data_file)

    filtered = df[df["timestamp"] <= timestamp]

    for _, row in filtered.iterrows():
        symbol = row["symbol"]
        bids = ast.literal_eval(row[OrderBookSide.BIDS.value])
        asks = ast.literal_eval(row[OrderBookSide.ASKS.value])

        for bid in bids:
            process_message(symbol, bid, OrderBookSide.BIDS)
        for ask in asks:
            process_message(symbol, ask, OrderBookSide.ASKS)


def build_order_books_until_update(data_file: str, update_limit: int):
    global order_books
    order_books.clear()  # Reset the order books

    df = pd.read_csv(data_file)

    # Dictionary to track updates per symbol
    symbol_updates = {}

    # Process up to the target update number
    for _, row in df.iterrows():
        symbol = row["symbol"]

        # Initialize the update counter for the symbol
        if symbol not in symbol_updates:
            symbol_updates[symbol] = 0

        # Stop processing this symbol if it has reached the update limit
        if symbol_updates[symbol] >= update_limit:
            continue

        # Parse bids and asks
        bids = ast.literal_eval(row[OrderBookSide.BIDS.value])
        asks = ast.literal_eval(row[OrderBookSide.ASKS.value])

        # Update the order book for the symbol
        for bid in bids:
            process_message(symbol, bid, OrderBookSide.BIDS)
        for ask in asks:
            process_message(symbol, ask, OrderBookSide.ASKS)

        # Increment the update counter for the symbol
        symbol_updates[symbol] += 1

        # Stop processing if all symbols have reached the update limit
        if all(count >= update_limit for count in symbol_updates.values()):
            break


def get_top_10(symbol):
    global order_books
    if symbol in order_books:
        top_bids = list(order_books[symbol][OrderBookSide.BIDS].items())[:10]
        top_asks = list(order_books[symbol][OrderBookSide.ASKS].items())[:10]
        return {"top_bids": top_bids, "top_asks": top_asks}
    return {"top_bids": [], "top_asks": []}


def calc_amount_ahead(symbol: str, side: OrderBookSide, price: float):
    global order_books
    if symbol not in order_books:
        return "symbol does not exist!"

    order_book_side = order_books[symbol][side]
    if not order_book_side:
        return 0.0

    keys = list(order_book_side.keys())
    total_volume = 0.0

    if side == OrderBookSide.BIDS:
        if price > keys[0]:
            return None

        left, _ = binary_search_bids(keys, price)

        # Sum volumes from the found index
        for i in range(0, left):
            total_volume += order_book_side[keys[i]]

    elif side == OrderBookSide.ASKS:
        if price < keys[0]:
            return None

        left, _ = binary_search_asks(keys, price)

        # Sum volumes from the found index
        for i in range(0, left):
            total_volume += order_book_side[keys[i]]

    return total_volume


def nearest_worse_price(symbol: str, side: OrderBookSide, price: float):
    global order_books
    if symbol not in order_books:
        return "symbol does not exist!"

    order_book_side = order_books[symbol][side]
    if not order_book_side:
        return None

    keys = list(order_book_side.keys())

    if side == OrderBookSide.BIDS:
        if price > keys[0]:
            return None

        left, right = binary_search_bids(keys, price)

        if right < 0:
            return None

        return keys[left]

    elif side == OrderBookSide.ASKS:
        if price < keys[0]:
            return None

        left, _ = binary_search_asks(keys, price)

        if left >= len(keys):
            return None

        return keys[left]


if __name__ == "__main__":
    """
    Case Study 1: Order Book Maintenance
    Takes input: data file name, timestamp, and symbol
    Outputs: Top 10 bids and asks for the given symbol
    """
    import sys
    
    # Get input from command line arguments or user input
    if len(sys.argv) >= 4:
        data_file = sys.argv[1]
        timestamp = int(sys.argv[2])
        symbol = sys.argv[3]
    else:
        # Interactive input if command line arguments not provided
        data_file = input("Enter data file name (e.g., orderbooks.csv): ").strip()
        timestamp = int(input("Enter timestamp: ").strip())
        symbol = input("Enter symbol (e.g., SEIUSDT): ").strip()
    
    # Build order book until the given timestamp
    build_order_books_until_timestamp(data_file, timestamp)
    
    # Get and report top 10 bids and asks
    top_10 = get_top_10(symbol)
    
    print(f"\nTop 10 Bids for {symbol}:")
    for i, (price, volume) in enumerate(top_10['top_bids'], 1):
        print(f"  {i}. Price: {price}, Volume: {volume}")
    
    print(f"\nTop 10 Asks for {symbol}:")
    for i, (price, volume) in enumerate(top_10['top_asks'], 1):
        print(f"  {i}. Price: {price}, Volume: {volume}")
