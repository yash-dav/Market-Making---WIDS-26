"""Automatic checks for your order book. Run with:  pytest week1 -k orderbook
You don't need to edit this file. Read a failing test: it shows exactly which orders went in.
"""

from collections import deque

import numpy as np
import pandas as pd
import pytest
from orderbook import Order, OrderBook, FIFOBook, ProRataBook, TRADE_COLUMNS
from orders_data import HARRIS_ORDERS, FIFO_VS_PRORATA, submit

BOTH = pytest.mark.parametrize("Book", [FIFOBook, ProRataBook], ids=["fifo", "prorata"])


def fills(book):
    """The trades so far as (price, qty, buyer, seller) tuples."""
    return [(t["price"], t["qty"], t["buyer"], t["seller"]) for t in book.trades]


def bought(book):
    out = {}
    for t in book.trades:
        out[t["buyer"]] = out.get(t["buyer"], 0) + t["qty"]
    return out


# ---------------- quotes and depth ----------------

@BOTH
def test_orderbook_empty_book(Book):
    b = Book()
    assert b.best_bid() is None and b.best_ask() is None, "An empty book has no best bid or ask: return None"
    assert b.spread() is None and b.mid() is None, "spread and mid are None unless both sides have orders"
    assert b.depth("buy") == [] and b.depth("sell") == [], "depth of an empty side is []"


@BOTH
def test_orderbook_quotes_and_depth(Book):
    b = Book()
    b.add_limit("A", "buy", 99.5, 10)
    b.add_limit("B", "buy", 99.0, 5)
    b.add_limit("C", "sell", 100.0, 7)
    b.add_limit("D", "sell", 100.5, 3)
    assert b.trades == [], "None of these orders cross, so nothing should trade"
    assert b.best_bid() == 99.5, "best bid is the HIGHEST buy price"
    assert b.best_ask() == 100.0, "best ask is the LOWEST sell price"
    assert np.isclose(b.spread(), 0.5) and np.isclose(b.mid(), 99.75)
    assert b.depth("buy") == [(99.5, 10, 1), (99.0, 5, 1)], "bids: best (highest) price first"
    assert b.depth("sell") == [(100.0, 7, 1), (100.5, 3, 1)], "asks: best (lowest) price first"
    assert b.depth("sell", levels=1) == [(100.0, 7, 1)], "levels=1 shows only the best level"
    b.add_limit("E", "buy", 99.5, 4)
    assert b.depth("buy")[0] == (99.5, 14, 2), "Orders at the same price add up: (price, total qty, n orders)"


@BOTH
def test_orderbook_one_sided_book(Book):
    b = Book()
    b.add_limit("A", "buy", 99.0, 5)
    assert b.best_bid() == 99.0 and b.best_ask() is None
    assert b.spread() is None and b.mid() is None, "With no asks there's no spread or mid"


@BOTH
def test_orderbook_ids_and_input_checks(Book):
    b = Book()
    ids = [b.add_limit("A", "buy", 99.0, 1), b.add_limit("B", "sell", 101.0, 1), b.add_limit("C", "buy", 98.0, 1)]
    assert ids == [1, 2, 3], "add_limit returns the new order's id: 1, 2, 3, ..."
    with pytest.raises(ValueError):
        b.add_limit("A", "hold", 99.0, 1)
    with pytest.raises(ValueError):
        b.add_limit("A", "buy", 99.0, 0)
    with pytest.raises(ValueError):
        b.add_market("A", "sell", -3)


# ---------------- matching ----------------

@BOTH
def test_orderbook_price_priority(Book):
    b = Book()
    b.add_limit("X", "sell", 101.0, 5)
    b.add_limit("Y", "sell", 100.0, 5)
    b.add_limit("Bob", "buy", 101.0, 1)
    assert fills(b) == [(100.0, 1, "Bob", "Y")], \
        "Bob's buy must hit the BEST (lowest) ask first, Y at 100, even though X arrived earlier. " \
        "And the trade is at the standing order's price, 100, not Bob's 101."


@BOTH
def test_orderbook_partial_fill_then_rest(Book):
    b = Book()
    b.add_limit("S", "sell", 100.0, 3)
    b.add_limit("B", "buy", 100.5, 5)
    assert fills(b) == [(100.0, 3, "B", "S")], "B buys all 3 that S offers, at S's price (100)"
    assert b.trades[0]["aggressor"] == "buy", "B's order arrived and took liquidity: aggressor is 'buy'"
    assert b.best_ask() is None, "S's order is fully filled, so the 100.0 level must be gone"
    assert b.depth("buy") == [(100.5, 2, 1)], "B's leftover 2 shares rest in the book at B's OWN price, 100.5"


@BOTH
def test_orderbook_market_walks_the_book(Book):
    b = Book()
    b.add_limit("S1", "sell", 100.0, 60)
    b.add_limit("S2", "sell", 100.1, 100)
    got = b.add_market("M", "buy", 100)
    assert got == 100, "add_market returns how many shares it got"
    assert fills(b) == [(100.0, 60, "M", "S1"), (100.1, 40, "M", "S2")], \
        "A market order takes the best level first (all 60 at 100.0), then 40 more at 100.1: each at its own price"
    df = b.trades_df()
    assert np.isclose((df["price"] * df["qty"]).sum() / df["qty"].sum(), 100.04), "average price 100.04 (quiz Q1!)"
    assert b.depth("sell") == [(100.1, 60, 1)], "60 shares should be left at 100.1"
    assert b.best_bid() is None, "A market order never rests in the book"


@BOTH
def test_orderbook_market_bigger_than_book(Book):
    b = Book()
    b.add_limit("S", "sell", 100.0, 5)
    assert b.add_market("M", "buy", 8) == 5, "Only 5 shares exist, so the market order gets 5"
    assert b.best_ask() is None and b.best_bid() is None, "The book is empty now: the other 3 are dropped, not rested"
    assert b.add_market("M", "buy", 3) == 0, "A market order into an empty side gets 0"
    assert b.add_market("M", "sell", 3) == 0


@BOTH
def test_orderbook_sell_side_matching(Book):
    b = Book()
    b.add_limit("B1", "buy", 99.0, 4)
    b.add_limit("B2", "buy", 99.5, 2)
    b.add_limit("S", "sell", 99.0, 5)
    assert fills(b) == [(99.5, 2, "B2", "S"), (99.0, 3, "B1", "S")], \
        "A sell hits the HIGHEST bid first (99.5), then 99.0, each at the bid's own price"
    assert b.trades[0]["aggressor"] == "sell"
    assert b.depth("buy") == [(99.0, 1, 1)] and b.best_ask() is None


@BOTH
def test_orderbook_trade_record(Book):
    b = Book()
    sid = b.add_limit("Sam", "sell", 20.1, 2)
    bid = b.add_limit("Bif", "buy", 20.1, 2)
    t = b.trades[0]
    assert t == {"price": 20.1, "qty": 2, "buyer": "Bif", "seller": "Sam",
                 "buy_id": bid, "sell_id": sid, "aggressor": "buy", "time": 2}, \
        "Use self._record_trade(incoming, resting, qty) to add trades"


@BOTH
def test_orderbook_no_trade_when_not_crossing(Book):
    b = Book()
    b.add_limit("S", "sell", 100.0, 5)
    b.add_limit("B", "buy", 99.9, 5)
    assert b.trades == [], "A buy at 99.9 can't trade with a sell at 100.0"
    assert b.best_bid() == 99.9 and b.best_ask() == 100.0


def test_orderbook_fifo_time_priority():
    b = FIFOBook()
    b.add_limit("A", "sell", 100.0, 3)
    b.add_limit("B", "sell", 100.0, 5)
    b.add_market("M", "buy", 4)
    assert fills(b) == [(100.0, 3, "M", "A"), (100.0, 1, "M", "B")], \
        "FIFO: same price, so A (who came first) fills completely before B gets anything"
    assert b.depth("sell") == [(100.0, 4, 1)], "Only B's 4 shares should be left"


def test_orderbook_fifo_allocate():
    b = FIFOBook()
    q = deque([Order(1, "A", "sell", 100.0, 3, 1), Order(2, "B", "sell", 100.0, 5, 2)])
    out = [(o.trader, n) for o, n in b.allocate(q, 4)]
    assert out == [("A", 3), ("B", 1)], "FIFO allocate: [A 3, B 5] with qty 4 -> [(A, 3), (B, 1)]"
    assert [o.qty for o in q] == [3, 5], "allocate only DECIDES: it must not change the orders"


# ---------------- cancel ----------------

@BOTH
def test_orderbook_cancel(Book):
    b = Book()
    a = b.add_limit("A", "sell", 100.0, 5)
    c = b.add_limit("C", "sell", 100.0, 5)
    assert b.cancel(a) is True, "cancel returns True when the order was in the book"
    assert b.depth("sell") == [(100.0, 5, 1)], "A's order must leave the book"
    assert a not in b.orders, "...and self.orders"
    assert b.cancel(a) is False, "Cancelling twice returns False"
    assert b.cancel(999) is False, "An unknown id returns False"
    b.add_market("M", "buy", 3)
    assert fills(b) == [(100.0, 3, "M", "C")], "A cancelled order must never trade"
    assert b.cancel(c) is True
    assert b.best_ask() is None and b.asks == {}, "When the last order at a price goes, delete that price level"


@BOTH
def test_orderbook_cancel_partly_filled(Book):
    b = Book()
    s = b.add_limit("S", "sell", 100.0, 5)
    b.add_market("M", "buy", 2)
    assert b.depth("sell") == [(100.0, 3, 1)]
    assert b.cancel(s) is True, "A partly filled order can be cancelled"
    assert len(b.trades) == 1 and b.best_ask() is None, "Trades that happened stay; only the unfilled 3 go"
    f = b.add_limit("F", "sell", 101.0, 2)
    b.add_market("M", "buy", 2)
    assert b.cancel(f) is False, "A fully filled order isn't in the book any more: False"


@BOTH
def test_orderbook_trades_df(Book):
    b = Book()
    empty = b.trades_df()
    assert isinstance(empty, pd.DataFrame) and len(empty) == 0, "No trades: an empty DataFrame"
    assert list(empty.columns) == TRADE_COLUMNS, "Even when empty, it needs the columns TRADE_COLUMNS"
    b.add_limit("S", "sell", 100.0, 2)
    b.add_market("M", "buy", 2)
    df = b.trades_df()
    assert list(df.columns) == TRADE_COLUMNS and len(df) == 1 and df["qty"].iloc[0] == 2


# ---------------- pro-rata ----------------

def test_orderbook_prorata_split():
    b = ProRataBook()
    b.add_limit("A", "buy", 100.0, 60)
    b.add_limit("B", "buy", 100.0, 40)
    b.add_market("S", "sell", 50)
    assert bought(b) == {"A": 30, "B": 20}, "Pro-rata: A holds 60% of the level so gets 30, B gets 20"
    assert b.depth("buy") == [(100.0, 50, 2)], "Both keep their unfilled shares in the book"


def test_orderbook_prorata_leftovers_in_time_order():
    b = ProRataBook()
    for name in "ABC":
        b.add_limit(name, "buy", 100.0, 5)
    b.add_market("S", "sell", 7)
    assert bought(b) == {"A": 3, "B": 2, "C": 2}, \
        "floor(7 * 5/15) = 2 each, that's 6. The 1 left over goes to the EARLIEST order, A"


def test_orderbook_prorata_tiny_orders():
    b = ProRataBook()
    for name in "ABC":
        b.add_limit(name, "buy", 100.0, 1)
    b.add_market("S", "sell", 2)
    assert bought(b) == {"A": 1, "B": 1}, "floor gives everyone 0, then the 2 leftovers go to A, then B"


def test_orderbook_prorata_spills_to_next_level():
    b = ProRataBook()
    b.add_limit("A", "buy", 100.0, 10)
    b.add_limit("B", "buy", 100.0, 10)
    b.add_limit("C", "buy", 99.5, 10)
    b.add_market("S", "sell", 25)
    assert bought(b) == {"A": 10, "B": 10, "C": 5}, \
        "25 is more than the 20 at 100.0, so both fill completely, then 5 more at 99.5"
    assert b.depth("buy") == [(99.5, 5, 1)]


def test_orderbook_prorata_allocate():
    b = ProRataBook()
    q = deque([Order(1, "A", "buy", 100.0, 7, 1), Order(2, "B", "buy", 100.0, 2, 2), Order(3, "C", "buy", 100.0, 1, 3)])
    out = b.allocate(q, 5)
    assert sum(n for _, n in out) == 5, "The shares handed out must add up to qty"
    assert [(o.trader, n) for o, n in out] == [("A", 4), ("B", 1)], \
        "floors: A 3, B 1, C 0. The 1 left over goes to A (earliest). C gets 0, so it's left out"
    assert [o.qty for o in q] == [7, 2, 1], "allocate only DECIDES: it must not change the orders"


# ---------------- the textbook ----------------

HARRIS_TRADES = [
    (20.0, 1, "Bea", "Sol"),   # 10:09 Sol sells to Bea
    (20.1, 2, "Bif", "Sam"),   # 10:15 Bif's market buy walks the book...
    (20.2, 2, "Bif", "Stu"),   #       ...through two levels
    (20.1, 2, "Bob", "Sue"),   # 10:20 Sue sells to Bob first (highest bid)...
    (20.0, 2, "Bea", "Sue"),   #       ...then Bea (earlier at 20.0)...
    (20.0, 2, "Ben", "Sue"),   #       ...then Ben
]


@BOTH
def test_orderbook_harris_continuous_example(Book):
    b = Book()
    for o in HARRIS_ORDERS:
        submit(b, o)
    assert fills(b) == HARRIS_TRADES, \
        "Your book should give exactly Harris's trades in 6.4.1. Watch it with: python week1/tools/demo.py --step"
    assert b.depth("buy") == [(19.8, 7, 1)], "At the end Bud is still bidding 7 at 19.8"
    assert b.depth("sell") == [(20.2, 3, 1)], "...and Stu still offers 3 at 20.2"


def test_orderbook_fifo_vs_prorata_winners():
    results = {}
    for Book in (FIFOBook, ProRataBook):
        b = Book()
        for o in FIFO_VS_PRORATA:
            submit(b, o)
        results[Book.__name__] = bought(b)
    assert results["FIFOBook"] == {"Ann": 10, "Kim": 30, "Raj": 10}, \
        "FIFO: Ann and Kim came first, so they fill completely; Raj gets what's left"
    assert results["ProRataBook"] == {"Ann": 5, "Kim": 15, "Raj": 30}, \
        "Pro-rata: 50 shares split 10:30:60, so Raj (the biggest) gets the most"
