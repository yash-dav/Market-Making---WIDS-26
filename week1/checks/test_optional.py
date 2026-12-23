"""Checks for the OPTIONAL extras. Run with:  pytest week1 -k optional
Extras you haven't started yet show up as "skipped", not failed. 🙂
"""

import functools

import pytest
from orderbook import FIFOBook, call_auction
from orders_data import HARRIS_ORDERS


def attempt(fn, *args, **kwargs):
    """Run fn, but skip the test if that extra (or a function it needs) isn't written yet."""
    try:
        return fn(*args, **kwargs)
    except NotImplementedError as e:
        pytest.skip(f"not attempted yet ({e})")


def optional(test):
    """Skip (don't fail) a test whose extra, or a required function it needs, isn't written yet."""
    @functools.wraps(test)
    def wrapper():
        try:
            test()
        except NotImplementedError as e:
            pytest.skip(f"not attempted yet ({e})")
    return wrapper


def fills(book):
    return [(t["price"], t["qty"], t["buyer"], t["seller"]) for t in book.trades]


# ---------------- IOC and FOK ----------------

@optional
def test_optional_ioc():
    b = FIFOBook()
    b.add_limit("S", "sell", 100.0, 3)
    attempt(b.add_limit, "B", "buy", 100.0, 5, tif="IOC")
    assert fills(b) == [(100.0, 3, "B", "S")], "IOC trades what it can right now..."
    assert b.best_bid() is None, "...and the other 2 are cancelled, never rested"


@optional
def test_optional_fok_not_enough():
    b = FIFOBook()
    b.add_limit("S", "sell", 100.0, 3)
    b.add_limit("T", "sell", 100.5, 1)
    attempt(b.add_limit, "B", "buy", 100.5, 5, tif="FOK")
    assert b.trades == [], "Only 4 can fill at 100.5 or better, so a FOK for 5 must not trade AT ALL"
    assert b.best_bid() is None and b.depth("sell") == [(100.0, 3, 1), (100.5, 1, 1)], \
        "...and the book must be exactly as it was"


@optional
def test_optional_fok_enough():
    b = FIFOBook()
    b.add_limit("S", "sell", 100.0, 3)
    b.add_limit("T", "sell", 100.5, 4)
    b.add_limit("U", "sell", 101.0, 9)
    attempt(b.add_limit, "B", "buy", 100.5, 5, tif="FOK")
    assert fills(b) == [(100.0, 3, "B", "S"), (100.5, 2, "B", "T")], \
        "7 shares are available at 100.5 or better (the 101.0 ones don't count), so the FOK for 5 fills completely"


# ---------------- modify ----------------

@optional
def test_optional_modify_reduce_keeps_place():
    b = FIFOBook()
    a = b.add_limit("A", "sell", 100.0, 5)
    b.add_limit("B", "sell", 100.0, 5)
    assert attempt(b.modify, a, new_qty=2) is True
    b.add_market("M", "buy", 3)
    assert fills(b) == [(100.0, 2, "M", "A"), (100.0, 1, "M", "B")], \
        "Reducing the size keeps A at the FRONT of the queue (A fills its 2 first)"


@optional
def test_optional_modify_increase_loses_place():
    b = FIFOBook()
    a = b.add_limit("A", "sell", 100.0, 5)
    b.add_limit("B", "sell", 100.0, 5)
    assert attempt(b.modify, a, new_qty=8) is True
    b.add_market("M", "buy", 6)
    assert fills(b) == [(100.0, 5, "M", "B"), (100.0, 1, "M", "A")], \
        "Increasing the size sends A to the BACK of the queue, behind B"
    assert b.depth("sell") == [(100.0, 7, 1)], "A still has 7 of its new 8 shares in the book"


@optional
def test_optional_modify_price_can_trade():
    b = FIFOBook()
    b.add_limit("S", "sell", 100.0, 3)
    a = b.add_limit("B", "buy", 99.0, 5)
    assert attempt(b.modify, a, new_price=100.0) is True
    assert fills(b) == [(100.0, 3, "B", "S")], "Moving the bid up to 100.0 crosses S's ask, so it trades straight away"
    assert b.depth("buy") == [(100.0, 2, 1)] and 99.0 not in b.bids, "The rest (2) rests at the new price, 100.0"


@optional
def test_optional_modify_unknown_and_bad_qty():
    b = FIFOBook()
    assert attempt(b.modify, 42, new_qty=3) is False, "An unknown id returns False"
    a = b.add_limit("A", "sell", 100.0, 5)
    with pytest.raises(ValueError):
        b.modify(a, new_qty=0)


# ---------------- call auction ----------------

@optional
def test_optional_call_auction_harris():
    price, trades = attempt(call_auction, HARRIS_ORDERS)
    assert price == 20.0, "Harris 6.3.1: the clearing price is 20.0"
    assert sum(t["qty"] for t in trades) == 7, "...and 7 shares trade"
    assert all(t["price"] == 20.0 for t in trades), "Uniform pricing: EVERY trade at the one clearing price"
    assert [(t["buyer"], t["seller"], t["qty"]) for t in trades] == [
        ("Bif", "Sol", 1), ("Bif", "Sue", 3), ("Bob", "Sue", 2), ("Bea", "Sue", 1)], \
        "Harris 6.2.2.1: Bif (market) first, then Bob (20.1), then Bea (20.0, earlier than Ben)"


@optional
def test_optional_call_auction_no_trade():
    orders = [{"time": "1", "trader": "A", "side": "buy", "qty": 5, "price": 99.0},
              {"time": "2", "trader": "B", "side": "sell", "qty": 5, "price": 100.0}]
    assert attempt(call_auction, orders) == (None, []), "If no buy price reaches any sell price, nothing trades"
