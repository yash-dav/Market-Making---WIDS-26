# Week 1: The order book 📒

**Goal:** see how an exchange matches buyers and sellers, then build your own order book, in two versions with different matching rules. Go at your own pace.

```
week1/
├── quiz.pdf     🧠 a short quiz on the reading
├── learn/       📖 the cheat sheet and the order book guide
├── tasks/       ✍️ your work: the only folder you edit
├── tools/       🧰 ready-made helpers: run them, but no need to edit
├── checks/      🤖 automatic checks: run them, but don't change anything here
└── src/         the LaTeX behind the PDFs (you can ignore this)
```

**What's in `tasks/`:**

| File | What it's for |
|---|---|
| `quiz_answers.txt` | your answers to the quiz (step 2) |
| `warmup1.py` | the warm-up: classes and pandas (step 4) |
| `orderbook.py` | your order book, the main task (step 5) |
| `experiment.py` | same orders, two rules, who wins? (step 6) |
| `answers.txt` | your answers to the experiment questions (step 6) |

**What's in `tools/`** (no need to edit these):

| File | What it's for |
|---|---|
| `demo.py` | run it to watch your order book work, order by order |
| `viz.py` | draws your book: in the terminal, or as a matplotlib chart |
| `orders_data.py` | ready-made lists of orders, including Harris's example |

## 0. Get this week's files
Your fork was made before Week 1 existed, so first bring it up to date:

1. Open **your fork** on GitHub and click **Sync fork** → **Update branch**.
2. In VS Code: `Ctrl+Shift+P` (`Cmd+Shift+P` on Mac) → **Git: Pull**.

You should now see a `week1/` folder next to `week0/`. Your Week 0 work stays exactly as it was.

## 1. Read
Larry Harris, *Trading and Exchanges* (the PDF is in the WhatsApp group). Page numbers are the book's own printed ones.

**Chapter 4: Orders and Order Properties**

| Section | Topic | Pages |
|---|---|---|
| 4.1 | What Are Orders, and Why Do People Use Them? | 68–69 |
| 4.2 | Some Important Terms | 69–71 |
| 4.3 | Market Orders | 71–73 |
| 4.3.1 | Market Orders Pay the Spread | 71 |
| 4.3.2 | Price Improvement | 71–72 |
| 4.3.3 | Market Impact | 72–73 |
| 4.3.4 | Execution Price Uncertainty | 73 |
| 4.4 | Limit Orders | 73–78 |
| 4.4.1 | Limit Price Placement | 73–75 |
| 4.4.2 | Standing Limit Orders Are Trading Options That Offer Liquidity | 75–76 |
| 4.4.3 | The Expected Compensation for Offering Liquidity | 76–77 |
| 4.4.4 | The Risks of Using Standing Limit Orders | 77 |
| 4.4.5 | Limit Orders Represent Absent Traders | 77–78 |
| 4.9 | Validity and Expiration | 82–83 |
| 4.10 | Quantity Instructions | 83–84 |
| 4.11.2 | Display Instructions | 84–85 |
| 4.12 | Summary | 86 |
| 4.13 | Some Points to Remember | 86–87 |

**Chapter 6: Order-Driven Markets**

| Section | Topic | Pages | |
|---|---|---|---|
| 6.2 | Rule-Based Order-Matching | 116–120 | read |
| 6.2.1 | Order Precedence Rules | 117–118 | read |
| 6.2.2 | The Matching Procedure | 118–120 | read |
| 6.2.3 | Trade Pricing Rules | 120 | read |
| 6.3.1 | Single Price Auction Example | 120–121 | skim |
| 6.3.2 | Supply and Demand | 121–122 | skim |
| 6.4.1 | Continuous Trading Example | 126–129 | read, and trace it on paper ✏️ |
| 6.4.2 | Discriminatory Versus Uniform Pricing Rules | 129–130 | skim |
| 6.4.3 | Continuous Markets Versus Call Markets | 130–132 | skim |
| 6.6 | Summary | 137 | read |
| 6.7 | Some Points to Remember | 137–138 | read |

The example in 6.4.1 is exactly what your order book will do, so it's worth working through slowly.

## 2. Quiz
Try **[quiz.pdf](quiz.pdf)**: 10 multiple choice and 5 short questions. Write your answers in [`tasks/quiz_answers.txt`](tasks/quiz_answers.txt).

There's no answer key and no marks. It's just a check for you: if a question makes you pause, go back to that part of the reading. Bring anything you're unsure about to the group. 🙂

## 3. Learn the Python you need
| What | Time |
|---|---|
| **Classes:** Corey Schafer's [OOP 1: Classes and Instances](https://youtu.be/ZDa-Z5JzLYM), [OOP 2: Class Variables](https://youtu.be/BJ-VvGyQxho) and [OOP 4: Inheritance](https://youtu.be/RSl87lqOXDE) | 45 min |
| **pandas:** [Kaggle Learn Pandas](https://www.kaggle.com/learn/pandas), the first four lessons | 1.5 h |
| **dict and deque:** page 3 of the [cheat sheet](learn/cheatsheet.pdf). Your order book is just a dict of queues | 10 min |

Keep **[learn/cheatsheet.pdf](learn/cheatsheet.pdf)** open while you code. It has the NumPy, pandas, dict and deque you'll need for this project.

Before you start the tasks, do spend some time going through the cheat sheet and trying out a few of its lines yourself. There's no need to memorise anything, but getting familiar with it now will make the rest of the project feel a lot smoother. 🙂

## 4. Warm-up
Fill in [`tasks/warmup1.py`](tasks/warmup1.py): four small classes and five short pandas functions. Check them with `pytest week1 -k warmup`.

## 5. Your order book
This is the main task. You'll write **one** matching engine and two books that differ in a single rule:

| | `FIFOBook` | `ProRataBook` |
|---|---|---|
| Market | continuous: an order trades the moment it arrives | same |
| First priority | **price**: the best price fills first | same |
| At the same price | **time**: the earliest order fills first | **size**: fills are split in proportion to order size |
| Trade price | the **standing** order's price (discriminatory) | same |

First read **[learn/orderbook_guide.md](learn/orderbook_guide.md)**. It explains what each function is responsible for. Then fill in each `# TODO` in [`tasks/orderbook.py`](tasks/orderbook.py), roughly in this order:

1. Quotes: `best_bid`, `best_ask`, `spread`, `mid`, `depth`
2. Matching: `_crosses`, `_match`, `add_limit`, `add_market`
3. `FIFOBook.allocate`
4. `cancel` and `trades_df`
5. `ProRataBook.allocate`

Check your work with `pytest week1 -k "not optional"`, and aim for all green ✅. (Tip: `pytest week1 -k harris` runs just the textbook example.)

If a check says *"Your code ran for over 5 s"*, a loop never ends, usually in `_match`. Make sure every round of the loop either fills something or stops.

### See your book in action 👀
Once step 3 works, run these from the repo folder (the same place you run `pytest`):

```
python week1/tools/demo.py --step                      # Harris's 9 orders into your FIFOBook, press Enter for each
python week1/tools/demo.py --compare --prorata --step  # the FIFO vs pro-rata example in your ProRataBook
python week1/tools/demo.py --plot                      # also draw the final book as a chart
```

For each order you'll see the trades it caused and the book after it, with the levels that changed marked. If something looks off, your matching has a bug, since the picture is drawn from *your* book.

Want to draw a book of your own? From a Python file in the repo folder:

```python
import sys
sys.path += ["week1/tasks", "week1/tools"]      # so Python finds your book and the helpers
from orderbook import FIFOBook
from viz import show, plot_depth

book = FIFOBook()
book.add_limit("Me", "buy", 99.5, 10)
book.add_limit("You", "sell", 100.0, 5)
show(book)                       # the book in the terminal
plot_depth(book)                 # a chart: size at each price
plot_depth(book, kind="depth")   # a depth chart, like exchanges show
```

## 6. The experiment
Fill in the two functions in [`tasks/experiment.py`](tasks/experiment.py) (check with `pytest week1 -k experiment`), then run

```
python week1/tasks/experiment.py
```

and answer the questions in [`tasks/answers.txt`](tasks/answers.txt).

## 7. Optional, only after everything above
**Extras for your book** (the guide, section 8, explains each). Check them with `pytest week1 -k optional`. The ones you haven't tried yet show as *skipped*.
- **IOC and FOK orders**, through `add_limit(..., tif="IOC")` or `tif="FOK"`
- **`modify`**: change a resting order, and see why a new price sends you to the back of the queue
- **`call_auction`**: a single price auction with uniform pricing

**More reading** from Harris, if you're curious:

| Section | Topic | Pages |
|---|---|---|
| 4.5 | Stop Orders | 78–80 |
| 4.6 | Market-if-Touched Orders | 80–81 |
| 4.7 | Tick-Sensitive Orders | 81–82 |
| 4.8 | Market-Not-Held Orders | 82 |
| 6.1 | Oral Auctions | 112–116 |
| 6.3.3 | Trader Surpluses | 122–126 |
| 6.5 | The Derivative Pricing Rule and Crossing Networks | 132–137 |

## 8. Push
```
git add .
git commit -m "Week 1 done"
git push
```
Next week, your market-making bot starts trading in this book. See you there! 🎉
