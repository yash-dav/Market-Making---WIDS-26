# Your order book: what each part does 📒

This page explains what every function in `tasks/orderbook.py` is responsible for: what goes in, what comes out, and what must be true afterwards. *How* you get there is up to you. Keep page 3 of the [cheat sheet](cheatsheet.pdf) (dict and deque) open alongside it.

## 1. The big picture

Your book is a **continuous** market: every order is matched the moment it arrives, exactly like Harris 6.4.1. Each side of the book is a **dict from price to a queue** of the orders waiting at that price, earliest first.

Here's Harris's book at 10:10, just before Bif's market order:

```
self.asks = {20.1: deque([Sam 2]),
             20.2: deque([Stu 5])}
self.bids = {20.0: deque([Bea 2, Ben 2])}     # Bea came first, so she's at the front
```

Two rules decide every trade:

- **Price priority:** an incoming order always trades with the **best** price on the other side first (the lowest ask, or the highest bid).
- **Trade price:** every trade happens at the price of the order that was **already standing** in the book, not the incoming one's. That's the *discriminatory* pricing rule from 6.2.3.

Your two books agree on all of that. They only disagree about **who fills first among orders at the same price**:

| | `FIFOBook` | `ProRataBook` |
|---|---|---|
| Same price | the **earliest** order fills first | fills are **split by size** |

So you write the matching engine once, in `OrderBook`, and each book only adds its own `allocate`.

### Things that must always be true
After **any** function finishes, your book should look like this. Most bugs break one of these, so they're worth checking when something goes wrong.

- The book is never **crossed**: the best bid is always below the best ask (otherwise those orders would have traded).
- No order with `qty == 0` is left in the book, and no **empty price level** is left in `bids` or `asks`.
- `self.orders` has exactly the orders resting in the book, no more, no less.
- Market orders never rest in the book.

## 2. Orders and trades

**`Order`** (already written) holds `id`, `trader`, `side`, `price` (`None` for a market order), `qty` (shares **still unfilled**), `orig_qty` (size when sent) and `time` (when it arrived, by the book's clock).

**A trade** is a plain dict, so `pd.DataFrame(book.trades)` works straight away:

```python
{"price": 20.1, "qty": 2, "buyer": "Bif", "seller": "Sam",
 "buy_id": 6, "sell_id": 2, "aggressor": "buy", "time": 6}
```

`aggressor` is the side of the **incoming** order: the one who took liquidity and paid the spread. Here Bif's buy arrived and hit Sam's standing sell, so it's `"buy"`. You never build this dict yourself: `_record_trade(incoming, resting, qty)` does it for you.

## 3. Quotes

**`best_bid()` / `best_ask()`**: the highest buy price and the lowest sell price in the book, or `None` if that side is empty.

**`spread()` / `mid()`**: `ask − bid` and `(bid + ask) / 2`. Both are `None` unless **both** sides have orders.

**`depth(side, levels=5)`**: a summary of one side, best price first, as a list of `(price, total qty at that price, number of orders at that price)`. It's what the pictures in `tools/viz.py` are drawn from.

```python
# bids: Bea 2 and Ben 2 at 20.0, Bud 7 at 19.8
book.depth("buy")            # [(20.0, 4, 2), (19.8, 7, 1)]
book.depth("buy", levels=1)  # [(20.0, 4, 2)]
book.depth("sell")           # [] if there are no asks
```

## 4. Matching

**`_crosses(order, level_price)`**: `True` if `order` is willing to trade with orders resting at `level_price`. A buy is willing at its limit price or **lower**, a sell at its limit price or **higher**, and a market order at any price.

**`_match(order)`**: the heart of the book. It trades the incoming `order` against the other side **for as long as it can**: best price level first, then the next, until the order is filled, the other side runs out, or the next price doesn't cross any more.

At each price level it asks `self.allocate(...)` who should fill, then records each trade and takes the shares off **both** orders. When it's done, the book must still keep every rule in section 1, so orders that are fully filled and levels that are empty are gone.

What `_match` does **not** do is decide what happens to the incoming order's leftover shares. That's the caller's job: `add_limit` rests them, `add_market` throws them away.

**`allocate(queue, qty)`**: decides who fills at **one** price level. It gets the queue at that price (earliest first) and how many shares to hand out (never more than the queue holds), and returns a list of `(order, shares)` pairs whose shares add up to `qty`. It only **decides**. It doesn't change any order, and it leaves out orders that get nothing. Each book writes its own (section 6).

**`add_limit(trader, side, price, qty)`**: a limit order. Whatever crosses trades straight away, and whatever is left **rests** in the book at the order's own price, at the back of that price's queue. Returns the order's `id`, even if it filled completely. Make the order with `_new_order` (it checks the inputs and stamps the time) and rest it with `_rest`.

**`add_market(trader, side, qty)`**: a market order. It trades at whatever prices it has to until it's filled or the other side runs out. Anything left over is **dropped**: a market order never rests. Returns how many shares it got (0 if the other side was empty).

```python
# asks: 60 at 100.0, 100 at 100.1
book.add_market("M", "buy", 100)   # returns 100: 60 @ 100.0, then 40 @ 100.1
```

## 5. Cancel and the trade log

**`cancel(order_id)`**: removes a resting order's **unfilled** shares from the book. Returns `True` if the order was resting, `False` if not (an unknown id, or an order that already filled completely). Shares that already traded stay traded.

**`trades_df()`**: every trade so far as a DataFrame with the columns `TRADE_COLUMNS`, oldest first. With no trades yet, it's an empty DataFrame that still has those columns.

## 6. The two rules: `allocate`

**`FIFOBook.allocate`**: first come, first served. The front of the queue fills as much as it can before the next order gets anything.

```
queue [A 3, B 5], qty 4   ->   [(A, 3), (B, 1)]
```

**`ProRataBook.allocate`**: everyone at the price gets a share in proportion to their size (their **unfilled** qty). Shares are whole numbers, so:

1. each order first gets `floor(qty × its size ÷ total size at that price)`,
2. the few shares left over go out **one at a time, earliest order first**, to orders that still have room.

```
queue [A 60, B 40], qty 50          ->   [(A, 30), (B, 20)]
queue [A 5, B 5, C 5], qty 7        ->   2 each, plus 1 left over for A:  [(A, 3), (B, 2), (C, 2)]
queue [A 1, B 1, C 1], qty 2        ->   0 each, then 1 for A and 1 for B: [(A, 1), (B, 1)]
```

If the incoming order is bigger than the whole level, everyone at that price simply fills completely, and `_match` moves on to the next price.

## 7. The experiment (`tasks/experiment.py`)

**`fills_by_trader(df)`**: from a trades DataFrame, how many shares each trader traded, as a dict. A trade counts for **both** its buyer and its seller. An empty DataFrame gives `{}`. (The cheat sheet's *Summing up* box has a handy way to add two Series together.)

**`run_both(orders)`**: sends the same list of orders to a fresh `FIFOBook` and a fresh `ProRataBook`, and returns `(fifo_fills, prorata_fills)`. `submit(book, order)` from `tools/orders_data.py` sends one order.

## 8. Optional extras

**IOC and FOK** (`add_limit(..., tif="IOC")` or `tif="FOK"`):
- **IOC**, *immediate or cancel*: trades whatever it can right now, and the rest is cancelled instead of resting.
- **FOK**, *fill or kill*: fills **completely** right now, or does nothing at all and leaves the book exactly as it was.

**`modify(order_id, new_price=None, new_qty=None)`**: changes a resting order (`new_qty` is the new unfilled size; `None` means keep it). Returns `True`, or `False` if the order isn't resting.
- Only **reducing** the size at the same price keeps the order's place in the queue.
- Changing the price or **increasing** the size costs it its place: it gets a new time and goes in again like a new order (same id). If the new price crosses, it trades straight away.
- A new size of 0 or less raises `ValueError`.

**`call_auction(orders)`**: a single price auction with **uniform** pricing (6.2.2.1 and 6.3.1). It takes a list of order dicts (like those in `tools/orders_data.py`) and returns `(price, trades)`, with every trade at that one price:
- **The price:** of all the limit prices in the orders, the one where the most shares can trade, i.e. the biggest `min(demand, supply)`. Demand at `p` is all the buys at `p` or higher plus market buys, and supply is all the sells at `p` or lower plus market sells. On a tie, pick the smallest `|demand − supply|`, then the lowest price.
- **Who trades:** buyers from the highest price down against sellers from the lowest price up, with market orders first and earlier orders first at the same price.
- Each trade is a dict with `price`, `qty`, `buyer` and `seller`. If nothing can trade, it returns `(None, [])`.

Harris's nine orders should clear at **20.0** with **7** shares.
