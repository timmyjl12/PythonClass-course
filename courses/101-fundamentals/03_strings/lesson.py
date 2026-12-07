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
    L.header("101.03")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Quotes and escapes

    A **string** (`str`) is a sequence of characters: names, emails, SKUs, notes. You can wrap a string in
    single quotes (`'...'`) or double quotes (`"..."`). Pick one style and use the other when the text itself
    contains a quote.

    Special characters use a backslash **escape**: `\n` for a new line and `\t` for a tab.
    """)
    return


@app.cell
def _():
    store_name = "Harbor Goods Co."
    motto = 'Gear that lasts — "built for weekends"'
    two_lines = "Line 1\nLine 2"
    print(store_name)
    print(motto)
    print(two_lines)
    return motto, store_name, two_lines


@app.cell
def _(mo):
    mo.md(r"""
    ## Indexing and slicing

    Every character has a position (**index**) starting at `0`. Negative indices count from the end (`-1` is
    the last character).

    A **slice** `s[start:stop]` takes characters from `start` up to (but not including) `stop`.
    """)
    return


@app.cell
def _():
    sku = "HG-KIT-00042"
    print("first char:", sku[0])
    print("last char: ", sku[-1])
    print("prefix:    ", sku[:2])
    print("category:  ", sku[3:6])
    print("number:    ", sku[-5:])
    print("length:    ", len(sku))
    return (sku,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Checking membership with `in`

    Use `in` (or `not in`) to check whether one string appears inside another. It is case-sensitive.
    """)
    return


@app.cell
def _(sku):
    print("KIT" in sku)
    print("kit" in sku)
    print("OUT" not in sku)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Common string methods

    Strings come with dozens of built-in **methods** (functions attached to the string, called with a dot).
    Here are the ones you will use every day:

    - `.strip()` — removes spaces and newlines from both ends
    - `.lower()` / `.upper()` / `.title()` — changes case
    - `.replace(old, new)` — swaps text
    - `.split(sep)` — breaks a string into a list of parts
    - `sep.join(parts)` — glues a list of strings back together
    - `.startswith(prefix)` / `.endswith(suffix)` — checks the start or end
    - `.find(sub)` — index of the first match, or `-1` if not found
    """)
    return


@app.cell
def _():
    raw = "  ada lovelace  "
    print("strip: ", repr(raw.strip()))
    print("title: ", repr(raw.strip().title()))
    print("upper: ", repr(raw.strip().upper()))
    _csv = "a,b,c"
    print("split: ", _csv.split(","))
    print("join:  ", " - ".join(["HG", "KIT", "00042"]))
    print("replace:", "Harbor Shop".replace("Shop", "Goods"))
    print("starts:", "HG-KIT-00042".startswith("HG-"))
    print("find:  ", "ada@harbor.example".find("@"))
    return (raw,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Try it: live text cleaner

    Type a messy name or email below to see how `.strip()`, `.title()`, `.lower()`, and `.split()` clean it up.
    """)
    return


@app.cell
def _(mo):
    sample_input = mo.ui.text(value="  jAnE   dOe  ", label="Type messy text:")
    sample_input
    return (sample_input,)


@app.cell
def _(mo, sample_input):
    _raw = sample_input.value
    _cleaned = " ".join(_raw.split()).title()
    mo.md(
        f"- **Raw:** `{_raw!r}`\n"
        f"- **Stripped:** `{_raw.strip()!r}`\n"
        f"- **Cleaned Title Case:** `{_cleaned!r}`\n"
        f"- **Lowercase:** `{_cleaned.lower()!r}`"
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## f-strings: formatting, alignment, and `=` debugging

    An **f-string** starts with `f"..."` and evaluates expressions inside `{...}`:

    - **Alignment & width:** `{name:<15}` (left), `{price:>8.2f}` (right), `{code:^10}` (center)
    - **Zero-padding:** `{42:05d}` → `'00042'`
    - **Debugging with `=`:** `f"{qty=}"` prints `'qty=3'` — great for quick checks
    """)
    return


@app.cell
def _():
    item = "Camp Mug"
    qty = 2
    price = 14.5
    print(f"{item:<15} x{qty}  ${qty * price:>7.2f}")
    print(f"SKU number: {42:05d}")
    print(f"{qty=}, {price=}")
    return item, price, qty


@app.cell
def _(mo):
    mo.md(r"""
    ## Multi-line strings

    Triple quotes (`'''...'''`) let a string span multiple lines. They are handy for emails, SQL queries, and
    docstrings.
    """)
    return


@app.cell
def _():
    receipt = """Harbor Goods Co.
----------------
Camp Mug x2   $29.00
Thank you!"""
    print(receipt)
    return (receipt,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Strings are immutable

    You cannot change a character inside an existing string. Every string method returns a **new** string and
    leaves the original untouched.
    """)
    return


@app.cell
def _():
    word = "cat"
    try:
        word[0] = "b"  # type: ignore[index]
    except TypeError as exc:
        print(f"TypeError: {exc}")

    new_word = "b" + word[1:]
    print("original:", word, "| new:", new_word)
    return new_word, word


@app.cell
def _(mo):
    mo.md(r"""
    ## Real data: Harbor Goods product names

    Let's look at a few product names and SKUs from Harbor Goods.
    """)
    return


@app.cell
def _(data):
    products = data.load("products", size="tiny")
    for _, _row in products.head(5).iterrows():
        print(f"{_row['sku']:<12} | {_row['category']:<10} | {_row['product_name']}")
    return (products,)


@app.cell
def _(L):
    q = L.quiz(
        "What does `s = '  hi  '; s.strip(); print(repr(s))` print?",
        ["'hi'", "'  hi  '", "It raises a TypeError"],
        answer="'  hi  '",
        why="Strings are immutable, so `s.strip()` returns a new string. You must assign it (`s = s.strip()`) to keep the change.",
    )
    q.ui
    return (q,)


@app.cell
def _(q):
    q.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Calling `s.strip()` without saving the result",
                "strings are immutable — write `s = s.strip()`",
            ),
            ("Using `in` without normalising case", "compare `needle.lower() in haystack.lower()`"),
            (
                "Building strings with `+` and forgetting spaces or `str()`",
                "use an f-string like `f'{name}: {qty}'`",
            ),
            ("Off-by-one slices", "remember `s[start:stop]` excludes `stop`"),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.03")
    return


if __name__ == "__main__":
    app.run()
