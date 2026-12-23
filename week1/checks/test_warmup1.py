"""Automatic checks for the Week 1 warm-up. Run with:  pytest week1 -k warmup
You don't need to edit this file.
"""

import numpy as np
import pandas as pd
import pytest
from warmup1 import (Quote, Order, Account, LimitedAccount,
                     trades_to_df, big_trades, volume_by_side, vwap, running_position)


# ---------- Part A: classes ----------

def test_warmup_quote():
    q = Quote(99.5, 100.0)
    assert q.bid == 99.5 and q.ask == 100.0, "Store the prices as q.bid and q.ask"
    assert np.isclose(q.mid(), 99.75), "mid is (bid + ask) / 2"
    assert np.isclose(q.spread(), 0.5), "spread is ask - bid"
    assert q.is_crossed() is False, "99.5 bid, 100.0 ask is a normal (not crossed) quote"
    assert Quote(100.0, 100.0).is_crossed() is True, "bid == ask counts as crossed"
    assert Quote(101.0, 100.0).is_crossed() is True, "bid > ask is crossed"


def test_warmup_order_ids():
    Order.next_id = 1
    a = Order("buy", 100.0, 5)
    b = Order("sell", 101.0, 3)
    c = Order("buy", 99.0, 1)
    assert (a.id, b.id, c.id) == (1, 2, 3), "Ids should go 1, 2, 3 across all orders"
    assert Order.next_id == 4, "After three orders, Order.next_id should be 4"
    assert (a.side, a.price, a.qty) == ("buy", 100.0, 5), "Store side, price and qty on the order"
    assert a.is_buy() is True and b.is_buy() is False, "is_buy is True only for 'buy'"


def test_warmup_order_checks():
    Order.next_id = 1
    with pytest.raises(ValueError):
        Order("hold", 100.0, 5)
    with pytest.raises(ValueError):
        Order("buy", 100.0, 0)
    with pytest.raises(ValueError):
        Order("sell", 100.0, -2)


def test_warmup_account():
    acc = Account(cash=1000)
    assert acc.cash == 1000 and acc.position == 0, "Start with the given cash and position 0"
    acc.buy(100.0, 3)
    assert np.isclose(acc.cash, 700) and acc.position == 3, "Buying 3 @ 100 spends 300 cash, position +3"
    acc.sell(110.0, 1)
    assert np.isclose(acc.cash, 810) and acc.position == 2, "Selling 1 @ 110 adds 110 cash, position -1"
    assert np.isclose(acc.value(105.0), 1020.0), "value = cash + position * mark_price = 810 + 2 * 105"
    acc.sell(100.0, 5)
    assert acc.position == -3, "Going short (negative position) is allowed"
    with pytest.raises(ValueError):
        acc.buy(100.0, 0)


def test_warmup_limited_account():
    acc = LimitedAccount(cash=0, limit=5)
    assert isinstance(acc, Account), "LimitedAccount should inherit from Account"
    assert acc.limit == 5 and acc.position == 0 and acc.cash == 0, "Call super().__init__ and store limit"
    acc.buy(100.0, 4)
    assert acc.position == 4, "A buy inside the limit should work"
    with pytest.raises(ValueError):
        acc.buy(100.0, 2)
    assert acc.position == 4 and np.isclose(acc.cash, -400), \
        "A rejected trade must change NOTHING: position and cash stay the same"
    acc.sell(100.0, 9)
    assert acc.position == -5, "Selling down to exactly -limit is fine"
    with pytest.raises(ValueError):
        acc.sell(100.0, 1)
    assert np.isclose(acc.value(100.0), -400 + 900 - 500), "value() should still work (inherited)"
    assert "value" not in LimitedAccount.__dict__, \
        "Don't rewrite value() in LimitedAccount: inherit it from Account"


# ---------- Part B: pandas ----------

TRADES = [
    {"price": 100.0, "qty": 2, "side": "buy"},
    {"price": 101.0, "qty": 5, "side": "buy"},
    {"price": 99.0, "qty": 3, "side": "sell"},
    {"price": 103.0, "qty": 1, "side": "buy"},
]


def test_warmup_trades_to_df():
    df = trades_to_df(TRADES)
    assert isinstance(df, pd.DataFrame), "Return a pandas DataFrame"
    assert list(df.columns) == ["price", "qty", "side", "value"], \
        "Columns should be price, qty, side, value (in that order)"
    assert len(df) == 4, "One row per trade"
    assert np.allclose(df["value"], [200.0, 505.0, 297.0, 103.0]), "value = price * qty"
    empty = trades_to_df([])
    assert len(empty) == 0 and list(empty.columns) == ["price", "qty", "side", "value"], \
        "An empty list should still give the four columns (hint: the columns= argument)"


def test_warmup_big_trades():
    df = trades_to_df(TRADES)
    out = big_trades(df, 3)
    assert list(out["qty"]) == [5, 3], "Keep rows with qty >= 3, in their original order"
    assert list(out.columns) == list(df.columns), "Keep all the columns"
    assert len(big_trades(df, 100)) == 0, "No trade that big should give an empty DataFrame"


def test_warmup_volume_by_side():
    df = trades_to_df(TRADES)
    out = volume_by_side(df)
    assert isinstance(out, dict), "Return a dict (use .to_dict())"
    assert {k: int(v) for k, v in out.items()} == {"buy": 8, "sell": 3}, "buy: 2 + 5 + 1 = 8, sell: 3"


def test_warmup_vwap():
    df = trades_to_df([{"price": 100.0, "qty": 2, "side": "buy"},
                       {"price": 103.0, "qty": 1, "side": "sell"}])
    assert np.isclose(vwap(df), 101.0), "(100*2 + 103*1) / 3 = 101.0"
    assert np.isclose(vwap(trades_to_df(TRADES)), (200 + 505 + 297 + 103) / 11), \
        "vwap is sum(price * qty) / sum(qty) over all trades"
    empty = trades_to_df(TRADES).iloc[0:0]
    assert vwap(empty) is None, "With no trades, return None (don't divide by zero!)"


def test_warmup_running_position():
    df = trades_to_df(TRADES)
    pos = running_position(df)
    assert isinstance(pos, pd.Series), "Return a pandas Series"
    assert list(pos) == [2, 7, 4, 5], "buy 2 -> 2, buy 5 -> 7, sell 3 -> 4, buy 1 -> 5"
    assert list(pos.index) == list(df.index), "Keep the same index as df"
