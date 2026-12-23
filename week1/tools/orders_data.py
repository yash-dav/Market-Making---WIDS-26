"""Ready-made order lists to feed your book. You don't need to edit this file.

Each order is a dict. "price": None means a market order.
"""

# Harris, Trading and Exchanges, Ch 6 (Table 6-1). The nine orders behind the
# continuous trading example (6.4.1) and the single price auction (6.2.2.1).
HARRIS_ORDERS = [
    {"time": "10:01", "trader": "Bea", "side": "buy",  "qty": 3, "price": 20.0},
    {"time": "10:05", "trader": "Sam", "side": "sell", "qty": 2, "price": 20.1},
    {"time": "10:08", "trader": "Ben", "side": "buy",  "qty": 2, "price": 20.0},
    {"time": "10:09", "trader": "Sol", "side": "sell", "qty": 1, "price": 19.8},
    {"time": "10:10", "trader": "Stu", "side": "sell", "qty": 5, "price": 20.2},
    {"time": "10:15", "trader": "Bif", "side": "buy",  "qty": 4, "price": None},
    {"time": "10:18", "trader": "Bob", "side": "buy",  "qty": 2, "price": 20.1},
    {"time": "10:20", "trader": "Sue", "side": "sell", "qty": 6, "price": 20.0},
    {"time": "10:29", "trader": "Bud", "side": "buy",  "qty": 7, "price": 19.8},
]

# Three buyers at the same price: one early and small, one late and big.
# A seller then hits them all. FIFO and pro-rata reward different people!
FIFO_VS_PRORATA = [
    {"time": "09:30", "trader": "Ann", "side": "buy",  "qty": 10, "price": 100.0},
    {"time": "09:31", "trader": "Kim", "side": "buy",  "qty": 30, "price": 100.0},
    {"time": "09:32", "trader": "Raj", "side": "buy",  "qty": 60, "price": 100.0},
    {"time": "09:33", "trader": "Zed", "side": "sell", "qty": 20, "price": 100.5},
    {"time": "09:35", "trader": "Lee", "side": "sell", "qty": 50, "price": None},
]


def submit(book, order):
    """Send one order dict to a book: a limit order if it has a price, else a market order."""
    if order["price"] is None:
        return book.add_market(order["trader"], order["side"], order["qty"])
    return book.add_limit(order["trader"], order["side"], order["price"], order["qty"])
