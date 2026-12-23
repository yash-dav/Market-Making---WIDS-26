"""
Week 1: your own order book 📒

Before you start, read learn/orderbook_guide.md. It explains what every function here is
responsible for, with small examples. This file only has the code.

Already written for you: Order, the book's data in __init__, and the helpers
_new_order, _record_trade, _book_side and _rest. Read them first, you'll use them.
You write everything marked  # TODO  (replace the `raise NotImplementedError` line).

Check your work any time with:   pytest week1 -k "not optional"
Watch your book work with:        python week1/tools/demo.py --step
"""

from collections import deque

import pandas as pd

TRADE_COLUMNS = ["price", "qty", "buyer", "seller", "buy_id", "sell_id", "aggressor", "time"]


class Order:
    """One order. Already written."""

    def __init__(self, id, trader, side, price, qty, time):
        self.id = id              # given by the book: 1, 2, 3, ...
        self.trader = trader      # a name like "Bea"
        self.side = side          # "buy" or "sell"
        self.price = price        # the limit price, or None for a market order
        self.qty = qty            # shares STILL UNFILLED: goes down as the order fills
        self.orig_qty = qty       # the size when it was sent
        self.time = time          # when it arrived, by the book's clock (earlier = smaller)

    def filled(self):
        """How many shares of this order have traded so far."""
        return self.orig_qty - self.qty

    def __repr__(self):   # what print(order) shows
        price = "market" if self.price is None else self.price
        return f"Order(#{self.id} {self.trader} {self.side} {self.qty}/{self.orig_qty} @ {price}, t={self.time})"


class OrderBook:
    """The matching engine. FIFOBook and ProRataBook inherit all of this and only change `allocate`."""

    def __init__(self):
        # Already written. This is everything the book knows:
        self.bids = {}     # price -> deque of resting buy Orders, earliest first
        self.asks = {}     # price -> deque of resting sell Orders, earliest first
        self.orders = {}   # id -> Order, for every order resting in the book
        self.trades = []   # list of trade dicts, oldest first
        self.clock = 0     # goes up by 1 for every new order

    # ---------------- helpers: already written ----------------

    def _new_order(self, trader, side, price, qty):
        """Check the inputs (ValueError if they're wrong), tick the clock, and make an Order."""
        if side not in ("buy", "sell"):
            raise ValueError(f"side must be 'buy' or 'sell', got {side!r}")
        if qty <= 0:
            raise ValueError(f"qty must be positive, got {qty}")
        if price is not None and price <= 0:
            raise ValueError(f"price must be positive, got {price}")
        self.clock += 1
        return Order(self.clock, trader, side, price, qty, self.clock)

    def _record_trade(self, incoming, resting, qty):
        """Add one trade to self.trades, at the RESTING order's price."""
        buy, sell = (incoming, resting) if incoming.side == "buy" else (resting, incoming)
        self.trades.append({
            "price": resting.price, "qty": qty,
            "buyer": buy.trader, "seller": sell.trader,
            "buy_id": buy.id, "sell_id": sell.id,
            "aggressor": incoming.side, "time": incoming.time,
        })

    def _book_side(self, side):
        """self.bids for "buy", self.asks for "sell"."""
        return self.bids if side == "buy" else self.asks

    def _rest(self, order):
        """Put an order at the BACK of the queue at its price, and remember it in self.orders."""
        levels = self._book_side(order.side)
        levels.setdefault(order.price, deque()).append(order)
        self.orders[order.id] = order

    # ---------------- 1. quotes ----------------

    def best_bid(self):
        # TODO
        raise NotImplementedError("write best_bid")

    def best_ask(self):
        # TODO
        raise NotImplementedError("write best_ask")

    def spread(self):
        # TODO
        raise NotImplementedError("write spread")

    def mid(self):
        # TODO
        raise NotImplementedError("write mid")

    def depth(self, side, levels=5):
        # TODO
        raise NotImplementedError("write depth")

    # ---------------- 2. matching ----------------

    def _crosses(self, order, level_price):
        # TODO
        raise NotImplementedError("write _crosses")

    def _match(self, order):
        # TODO
        raise NotImplementedError("write _match")

    def allocate(self, queue, qty):
        # Nothing to write here: FIFOBook and ProRataBook each have their own allocate.
        raise NotImplementedError("allocate is written in FIFOBook and ProRataBook")

    def add_limit(self, trader, side, price, qty, tif="GTC"):
        if tif != "GTC":   # keep this line until you try the optional IOC/FOK extra
            raise NotImplementedError("optional: IOC and FOK orders")
        # TODO
        raise NotImplementedError("write add_limit")

    def add_market(self, trader, side, qty):
        # TODO
        raise NotImplementedError("write add_market")

    # ---------------- 4. cancel and the trade log ----------------

    def cancel(self, order_id):
        # TODO
        raise NotImplementedError("write cancel")

    def trades_df(self):
        # TODO
        raise NotImplementedError("write trades_df")

    # ---------------- optional ----------------

    def modify(self, order_id, new_price=None, new_qty=None):
        # OPTIONAL
        raise NotImplementedError("optional: modify")


class FIFOBook(OrderBook):
    """Price-time priority: at the same price, the earliest order fills first."""

    def allocate(self, queue, qty):
        # TODO (step 3)
        raise NotImplementedError("write FIFOBook.allocate")


class ProRataBook(OrderBook):
    """Pro-rata: at the same price, fills are split in proportion to order size."""

    def allocate(self, queue, qty):
        # TODO (step 5)
        raise NotImplementedError("write ProRataBook.allocate")


def call_auction(orders):
    # OPTIONAL
    raise NotImplementedError("optional: call_auction")
