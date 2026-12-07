import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo


@app.cell
def _(L):
    L.header("101.04")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why collections?

    One variable holds one value. Real work involves *many* values: every product in a basket,
    every store in a region, every order in a day. Python has three everyday collections:

    | Type | Looks like | Ordered? | Can change? | Duplicates? | Use it for |
    |---|---|---|---|---|---|
    | `list` | `["mug", "kettle"]` | yes | **yes** | yes | a sequence you add to or edit |
    | `tuple` | `("S001", "Boston")` | yes | **no** | yes | a fixed record, e.g. a pair or a row |
    | `set` | `{"Kitchen", "Home"}` | no | yes | **no** | unique values, fast "is it in there?" |
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Lists: an ordered, changeable sequence

    Here is one Harbor Goods customer's basket. We create it with square brackets.
    """)
    return


@app.cell
def _():
    basket = ["Coastal Kettle", "Harbor Mug", "Summit Skillet"]
    print("basket:", basket)
    print("how many items:", len(basket))
    print("first item:", basket[0])  # positions (indexes) start at 0
    print("last item:", basket[-1])  # negative indexes count from the end
    return (basket,)


@app.cell
def _(mo):
    mo.md(r"""
    ### Slicing: `list[start:stop]`

    A slice takes a range of positions. `stop` is **not included**. That is why `basket[0:2]`
    returns two items. Move the slider to see how this works.
    """)
    return


@app.cell
def _(mo):
    stop = mo.ui.slider(0, 3, value=2, label="stop", show_value=True)
    stop
    return (stop,)


@app.cell
def _(basket, mo, stop):
    mo.md(f"`basket[0:{stop.value}]` → `{basket[0 : stop.value]}`")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### Changing a list

    Lists are **mutable**: you can change them in place. The methods you will use most:

    - `append(x)` adds one item to the end
    - `extend(items)` adds many items
    - `insert(i, x)` puts an item at position `i`
    - `remove(x)` deletes the first matching item
    - `pop()` removes and returns the last item
    - `sorted(lst)` returns a *new* sorted list; `lst.sort()` sorts *in place*
    """)
    return


@app.cell
def _(basket):
    cart = basket.copy()  # copy first, so we do not change `basket` from the cell above
    cart.append("Nordic Throw Blanket")
    cart.insert(0, "Gift Card")
    cart.remove("Harbor Mug")
    last = cart.pop()
    print("cart:", cart)
    print("popped:", last)
    print("sorted copy:", sorted(cart))
    return


@app.cell
def _(L):
    L.callout(
        "Mistake",
        "`new = old` does **not** copy a list. Both names point at the *same* list, so changing one "
        "changes the other. Use `old.copy()` or `list(old)` to make a real copy.",
    )
    return


@app.cell
def _():
    original = ["a", "b"]
    alias = original  # the same list, with two names
    alias.append("c")
    print("original changed too:", original)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Tuples: fixed records

    A tuple is like a list that cannot change. Use one when the *position* has meaning, such as
    `(store_id, city)` or `(latitude, longitude)`. You can **unpack** a tuple into separate names.
    """)
    return


@app.cell
def _():
    store = ("S001", "Boston", "MA")
    store_id, city, state = store  # unpacking
    print(f"{store_id} is in {city}, {state}")
    try:
        store[1] = "Cambridge"  # type: ignore[index]
    except TypeError as err:
        print("Tuples cannot change:", err)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Sets: unique values and fast membership

    A set keeps one copy of each value. It is perfect for questions like "which categories did this
    customer buy from?" or "is this product id valid?" Sets also support maths-style operations:
    `|` (union), `&` (intersection) and `-` (difference).
    """)
    return


@app.cell
def _():
    alice = {"Kitchen", "Home", "Outdoor"}  # the duplicate "Kitchen" is dropped
    bob = {"Electronics", "Home"}
    print("alice:", alice)
    print("both bought:", alice & bob)
    print("either bought:", alice | bob)
    print("only alice:", alice - bob)
    print("'Home' in bob?", "Home" in bob)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## On real data

    `data.load("orders")` gives a pandas table (we cover pandas in 101.18). For now we only need
    `.tolist()`, which turns a column into an ordinary Python **list**.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    channels = orders["channel"].tolist()
    print("orders:", len(channels))
    print("first five channels:", channels[:5])
    print("distinct channels:", sorted(set(channels)))
    print("web orders:", channels.count("web"))
    return (orders,)


@app.cell
def _(orders):
    stores_used = set(orders["store_id"].tolist())
    top3 = sorted(orders["order_total"].tolist(), reverse=True)[:3]
    print("stores with orders:", sorted(stores_used))
    print("three biggest orders ($):", top3)
    return


@app.cell
def _(L):
    q1 = L.quiz(
        "You need to keep a customer's order history and add to it every day. Which type?",
        ["list", "tuple", "set"],
        answer="list",
        why="A list keeps order and can change; a tuple cannot change and a set loses order and duplicates.",
    )
    q1.ui
    return (q1,)


@app.cell
def _(q1):
    q1.feedback()
    return


@app.cell
def _(L):
    q2 = L.quiz(
        "What does `[10, 20, 30, 40][1:3]` return?",
        ["[10, 20, 30]", "[20, 30]", "[20, 30, 40]"],
        answer="[20, 30]",
        why="Slices start at the first index and stop *before* the second: positions 1 and 2.",
    )
    q2.ui
    return (q2,)


@app.cell
def _(q2):
    q2.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Using `basket[len(basket)]` for the last item",
                "use `basket[-1]`. Indexes stop at `len - 1`",
            ),
            (
                "`x = lst.sort()` and expecting a list",
                "`.sort()` returns `None`. Use `x = sorted(lst)`",
            ),
            ("`{}` to create an empty set", "`{}` is an empty *dict*. Use `set()`"),
            (
                "Checking membership in a huge list in a loop",
                "convert it to a `set` once. Lookups become instant",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.04")
    return


if __name__ == "__main__":
    app.run()
