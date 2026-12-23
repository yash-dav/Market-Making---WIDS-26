"""
Week 1 experiment: same orders, two rules. Who wins? 🥊

Fill in the two functions, then run   python week1/tasks/experiment.py
and answer the questions in answers.txt.
Check your work with   pytest week1 -k experiment
What each function should do is in learn/orderbook_guide.md (section 7).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))  # finds the helpers in week1/tools

from orderbook import FIFOBook, ProRataBook
from orders_data import FIFO_VS_PRORATA, HARRIS_ORDERS, submit


def fills_by_trader(df):
    """Shares traded by each trader, buying or selling, as a dict."""
    # TODO
    raise NotImplementedError("write fills_by_trader")


def run_both(orders):
    """The same orders through a fresh FIFOBook and a fresh ProRataBook: (fifo_fills, prorata_fills)."""
    # TODO
    raise NotImplementedError("write run_both")


if __name__ == "__main__":
    for name, orders in [("FIFO vs pro-rata example", FIFO_VS_PRORATA), ("Harris's nine orders", HARRIS_ORDERS)]:
        fifo, prorata = run_both(orders)
        print(f"\n{name}")
        print(f"  {'trader':<8}{'FIFO':>6}{'pro-rata':>10}")
        for trader in sorted(fifo.keys() | prorata.keys()):
            print(f"  {trader:<8}{fifo.get(trader, 0):>6}{prorata.get(trader, 0):>10}")
