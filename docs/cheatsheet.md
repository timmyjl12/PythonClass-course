# Python cheat sheet

A one-page reminder of the fundamentals. Each line points to the lesson that teaches it.

## Values and names (101.02, 101.03)

```python
qty = 3                      # int
price = 19.99                # float
name = "Harbor Mug"          # str
in_stock = True              # bool
promo = None                 # "no value"
f"{name}: ${qty * price:,.2f}"   # f-string with money formatting → 'Harbor Mug: $59.97'
int("42"), float("3.5"), str(7)  # conversions
```

## Collections (101.04, 101.05)

```python
basket = ["mug", "kettle"]          # list: ordered, changeable
basket.append("lamp"); basket[-1]   # add; last item
basket[0:2]                         # slice: items 0 and 1
store = ("S001", "Boston")          # tuple: fixed record
store_id, city = store              # unpacking
cats = {"Home", "Kitchen"}          # set: unique values
cats & {"Home"}                     # intersection
prices = {"mug": 9.99}              # dict: key → value
prices.get("lamp", 0.0)             # safe lookup with default
for k, v in prices.items(): ...     # loop over pairs
```

## Decisions and loops (101.06, 101.07)

```python
if total >= 50: fee = 0
elif channel == "store": fee = 0
else: fee = 5.99

match event["event_type"]:
    case "purchase": ...
    case "page_view" | "product_view": ...
    case _: ...

for i, item in enumerate(basket): ...
for sku, qty in zip(skus, qtys): ...
squares = [n * n for n in range(10) if n % 2 == 0]
by_id = {p["id"]: p for p in products}
```

## Functions, errors and classes (101.08, 101.09, 101.12)

```python
def line_total(qty: int, price: float, discount: float = 0.0) -> float:
    """Price for one order line."""
    return round(qty * price * (1 - discount), 2)

try:
    value = float(text.replace("$", "").replace(",", ""))
except ValueError as err:
    print("not a number:", err)

from dataclasses import dataclass

@dataclass
class LineItem:
    sku: str
    qty: int
    price: float

    @property
    def total(self) -> float:
        return self.qty * self.price
```

## Files (101.11)

```python
from pathlib import Path
import csv, json

text = Path("notes.txt").read_text(encoding="utf-8")
with open("stores.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
data = json.loads(Path("config.json").read_text())
```

## pandas (101.18, 102.03)

```python
from pyclass import data
orders = data.load("orders")
orders.head(); orders.info(); orders.describe()
done = orders[orders["status"] == "completed"]
done.groupby("channel").agg(orders=("order_id", "count"), sales=("net_sales", "sum"))
monthly = done.set_index("order_date")["net_sales"].resample("MS").sum()
monthly.pct_change(12)                        # year-over-year
orders.merge(stores, on="store_id", how="left")
```

## Testing (101.14)

```python
def test_line_total():
    assert line_total(2, 10.0, 0.5) == 10.0
```
Run with `uv run pytest`.

## The course runner

`uv run course next` · `start <id>` · `check <id>` · `hint <id>` · `progress` · `doctor`
