"""See your order book. 👀  You don't need to edit this file.

Everything here only *reads* your book (depth, best_bid, best_ask, ...), so what you
see is what YOUR code built. If a picture looks wrong, your matching has a bug.

    show(book)                     print the book as a ladder
    replay(book, orders)           send orders one at a time and watch the book change
    plot_depth(book)               matplotlib chart (kind="ladder" or kind="depth")
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                      # this folder
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tasks"))  # your code

try:                                   # avoid crashes on terminals that can't print ▇
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass

_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
if _COLOR and os.name == "nt":
    os.system("")                      # turns on colours in the Windows terminal


def _c(text, code):
    return f"\033[{code}m{text}\033[0m" if _COLOR else text


def _green(t): return _c(t, "32")
def _red(t): return _c(t, "31")
def _yellow(t): return _c(t, "33;1")
def _dim(t): return _c(t, "2")


def _fmt(x):
    """20 -> '20.0', 20.15 -> '20.15', None -> '-'."""
    if x is None:
        return "-"
    s = f"{x:.4f}".rstrip("0")
    return s + "0" if s.endswith(".") else s


def _names(book, side, price):
    """Who is waiting at this price, e.g. 'Bea 2, Ben 2' (earliest first)."""
    levels = book.bids if side == "buy" else book.asks
    try:
        return ", ".join(f"{o.trader} {o.qty}" for o in levels[price])
    except Exception:
        return ""


def _snapshot(book, levels):
    snap = {("buy", p): q for p, q, _ in book.depth("buy", levels)}
    snap.update({("sell", p): q for p, q, _ in book.depth("sell", levels)})
    return snap


def show(book, levels=5, changed=()):
    """Print the book: asks on top (highest first), bids below (best first)."""
    asks = book.depth("sell", levels)[::-1]
    bids = book.depth("buy", levels)
    biggest = max([q for _, q, _ in asks + bids] or [1])
    width = 20

    def line(side, p, q, n):
        bar = "█" * max(1, round(width * q / biggest))
        bar = _red(bar.ljust(width)) if side == "sell" else _green(bar.ljust(width))
        mark = _yellow(" ◀ changed") if (side, p) in changed else ""
        who = _dim(f"({_names(book, side, p)})")
        return f"  {_fmt(p):>9} │ {bar} {q:>5}  {who}{mark}"

    print(_red("               ASKS (sellers)"))
    if not asks:
        print(_dim("            (no sellers)"))
    for p, q, n in asks:
        print(line("sell", p, q, n))
    print("  " + "─" * 12 + f" spread {_fmt(book.spread())} · mid {_fmt(book.mid())} " + "─" * 12)
    for p, q, n in bids:
        print(line("buy", p, q, n))
    if not bids:
        print(_dim("            (no buyers)"))
    print(_green("               BIDS (buyers)"))


def describe_order(o):
    price = "market" if o["price"] is None else _fmt(o["price"])
    when = f"{o['time']}  " if "time" in o else ""
    return f"{when}{o['trader']}  {o['side'].upper()} {o['qty']} @ {price}"


def describe_trade(t):
    return (f"{t['buyer']} buys {t['qty']} from {t['seller']} @ {_fmt(t['price'])}"
            f"   (aggressor: {t['aggressor']})")


def replay(book, orders, pause=1.5, levels=5):
    """Send `orders` to `book` one at a time, showing the trades and the book after each.

    pause: seconds to wait between orders. Use pause=None to press Enter for each step,
           or pause=0 to run straight through.
    """
    from orders_data import submit

    for i, o in enumerate(orders, 1):
        before = _snapshot(book, levels)
        n_trades = len(book.trades)
        print("\n" + "═" * 60)
        print(_yellow(f"[{i}/{len(orders)}] ") + describe_order(o))
        submit(book, o)
        new = book.trades[n_trades:]
        for t in new:
            print("  → trade: " + describe_trade(t))
        if not new:
            print(_dim("  → no trade" + (", the order rests in the book" if o["price"] is not None else "")))
        after = _snapshot(book, levels)
        changed = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
        print()
        show(book, levels, changed)
        if i < len(orders):
            if pause is None:
                input(_dim("\n  press Enter for the next order..."))
            elif pause:
                time.sleep(pause)
    print("\n" + "═" * 60)
    print(f"Done: {len(book.trades)} trades, {sum(t['qty'] for t in book.trades)} shares in total.")


def plot_depth(book, kind="ladder", levels=10, ax=None, title=None, show_plot=True):
    """Draw the book with matplotlib.

    kind="ladder": size at each price (bids green on the left, asks red on the right)
    kind="depth":  cumulative depth chart, as exchanges show it
    """
    import matplotlib.pyplot as plt
    import numpy as np

    green, red, grey = "#2e9e5b", "#d64545", "#555555"
    bids = book.depth("buy", levels)
    asks = book.depth("sell", levels)
    own_fig = ax is None
    if own_fig:
        _, ax = plt.subplots(figsize=(7, 4.5))
    mid = book.mid()

    if kind == "ladder":
        h = 0.7 * min(np.diff(sorted(p for p, _, _ in bids + asks)), default=1) or 0.5
        for p, q, _ in bids:
            ax.barh(p, -q, height=h, color=green)
            ax.text(-q, p, f"{q} ", va="center", ha="right", color=green)
        for p, q, _ in asks:
            ax.barh(p, q, height=h, color=red)
            ax.text(q, p, f" {q}", va="center", ha="left", color=red)
        ax.axvline(0, color="black", lw=0.8)
        if mid is not None:
            ax.axhline(mid, color=grey, ls="--", lw=1)
            ax.text(ax.get_xlim()[1], mid, f"mid {_fmt(mid)}, spread {_fmt(book.spread())}",
                    va="bottom", ha="right", fontsize=9, color=grey)
        ax.set_yticks([p for p, _, _ in bids + asks])
        ax.set_xticks(ax.get_xticks())
        ax.set_xticklabels([f"{abs(x):g}" for x in ax.get_xticks()])
        ax.set_xlabel("quantity  (← bids  |  asks →)")
        ax.set_ylabel("price")
    elif kind == "depth":
        prices = sorted(p for p, _, _ in bids + asks)
        gaps = [b - a for a, b in zip(prices, prices[1:]) if b > a]
        tick = min(gaps) if gaps else (0.01 * prices[0] if prices else 1)   # one extra step at each end
        if bids:
            bx = [p for p, _, _ in bids][::-1]
            by = list(np.cumsum([q for _, q, _ in bids])[::-1])
            bx, by = [bx[0] - tick] + bx, [by[0]] + by
            ax.step(bx, by, where="pre", color=green, lw=2, label="bids: buy at this price or higher")
            ax.fill_between(bx, by, step="pre", color=green, alpha=0.2)
            ax.vlines(bx[-1], 0, by[-1], color=green, lw=2)
        if asks:
            sx = [p for p, _, _ in asks]
            sy = list(np.cumsum([q for _, q, _ in asks]))
            sx, sy = sx + [sx[-1] + tick], sy + [sy[-1]]
            ax.step(sx, sy, where="post", color=red, lw=2, label="asks: sell at this price or lower")
            ax.fill_between(sx, sy, step="post", color=red, alpha=0.2)
            ax.vlines(sx[0], 0, sy[0], color=red, lw=2)
        if mid is not None:
            ax.axvline(mid, color=grey, ls="--", lw=1)
        ax.set_xlabel("price")
        ax.set_ylabel("total quantity up to this price")
        ax.legend(frameon=False, fontsize=9)
    else:
        raise ValueError("kind must be 'ladder' or 'depth'")

    ax.set_title(title or f"{type(book).__name__}: {kind}")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if own_fig and show_plot:
        plt.tight_layout()
        plt.show()
    return ax
