"""Watch YOUR order book work, one order at a time. 🎬

    python week1/tools/demo.py                 Harris's nine orders (6.4.1) into your FIFOBook
    python week1/tools/demo.py --step          press Enter for each order
    python week1/tools/demo.py --prorata       use your ProRataBook instead
    python week1/tools/demo.py --compare       the FIFO vs pro-rata example instead of Harris's
    python week1/tools/demo.py --plot          also draw the final book with matplotlib

Flags can be combined, e.g.  python week1/tools/demo.py --compare --prorata --step
You don't need to edit this file.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tasks"))  # finds your orderbook.py

from orderbook import FIFOBook, ProRataBook
from orders_data import HARRIS_ORDERS, FIFO_VS_PRORATA
from viz import replay, plot_depth

args = set(sys.argv[1:])
book = ProRataBook() if "--prorata" in args else FIFOBook()
orders = FIFO_VS_PRORATA if "--compare" in args else HARRIS_ORDERS
pause = None if "--step" in args else 1.5

print(f"Replaying {len(orders)} orders into your {type(book).__name__}...")
replay(book, orders, pause=pause)

print("\nAll trades:")
print(book.trades_df().to_string(index=False))

if "--plot" in args:
    plot_depth(book, kind="ladder")
