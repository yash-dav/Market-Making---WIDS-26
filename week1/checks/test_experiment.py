"""Automatic checks for the experiment. Run with:  pytest week1 -k experiment"""

import pandas as pd
from experiment import fills_by_trader, run_both
from orders_data import FIFO_VS_PRORATA
from orderbook import TRADE_COLUMNS


def test_experiment_fills_by_trader():
    df = pd.DataFrame([
        {"price": 20.0, "qty": 1, "buyer": "Bea", "seller": "Sol", "buy_id": 1, "sell_id": 4, "aggressor": "sell", "time": 4},
        {"price": 20.1, "qty": 2, "buyer": "Bif", "seller": "Sam", "buy_id": 6, "sell_id": 2, "aggressor": "buy", "time": 6},
        {"price": 20.0, "qty": 2, "buyer": "Bea", "seller": "Sue", "buy_id": 1, "sell_id": 8, "aggressor": "sell", "time": 8},
    ])
    out = fills_by_trader(df)
    assert isinstance(out, dict), "Return a dict"
    assert {k: int(v) for k, v in out.items()} == {"Bea": 3, "Sol": 1, "Bif": 2, "Sam": 2, "Sue": 2}, \
        "Count every trade for BOTH its buyer and its seller"


def test_experiment_fills_by_trader_empty():
    assert fills_by_trader(pd.DataFrame(columns=TRADE_COLUMNS)) == {}, "No trades: return {}"


def test_experiment_run_both():
    fifo, prorata = run_both(FIFO_VS_PRORATA)
    assert {k: int(v) for k, v in fifo.items()} == {"Ann": 10, "Kim": 30, "Raj": 10, "Lee": 50}, \
        "FIFO fills (check your FIFOBook first: pytest week1 -k orderbook)"
    assert {k: int(v) for k, v in prorata.items()} == {"Ann": 5, "Kim": 15, "Raj": 30, "Lee": 50}, \
        "Pro-rata fills (check your ProRataBook first: pytest week1 -k orderbook)"
