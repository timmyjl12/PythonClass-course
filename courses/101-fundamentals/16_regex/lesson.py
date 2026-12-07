import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import re

    import marimo as mo

    from pyclass import data
    from pyclass import lesson as L

    return L, data, mo, re


@app.cell
def _(L):
    L.header("101.16")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## When to use regular expressions (and when not to)

    A **regular expression** (regex) is a tiny pattern language for matching text.
    Use it when plain string methods are not enough:

    - **Use plain string methods** (`in`, `.startswith()`, `.split()`, `.replace()`) for exact words or simple delimiters.
    - **Use regex** when the text follows a *shape*: a SKU like `HG-KIT-00001`, a phone number with optional punctuation, or mixed date formats.
    - **Do not use regex** to parse nested HTML, JSON, or CSV — use a real parser (`json`, `csv`, `pandas`).
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Always use raw strings: `r"..."`

    Regex uses backslashes like `\d` (digit) and `\w` (word character).
    In a normal Python string, `\t` means tab and `\b` means backspace.
    Prefixing the string with `r` tells Python to pass backslashes straight to the regex engine.
    """)
    return


@app.cell
def _(re):
    _sample = "Order ORD-2025-0042 arrived on 2025-03-15."
    _match = re.search(r"\d{4}-\d{2}-\d{2}", _sample)
    print("Found date:", _match.group(0) if _match else None)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## The six `re` functions you will use most

    | Function | What it does |
    |---|---|
    | `re.search(pat, text)` | Find the **first** match anywhere in `text` |
    | `re.match(pat, text)` | Match only at the **start** of `text` |
    | `re.fullmatch(pat, text)` | The **entire** string must match `pat` (best for validation) |
    | `re.findall(pat, text)` | Return a list of **all** matches |
    | `re.sub(pat, repl, text)` | Replace matches with `repl` |
    | `re.split(pat, text)` | Split `text` wherever `pat` matches |
    """)
    return


@app.cell
def _(re):
    _note = "Use SUMMER24 or VIP10 at checkout; expired: WINTER21."
    print("search:", re.search(r"[A-Z]+\d{2}", _note).group(0))
    print("findall:", re.findall(r"[A-Z]+\d{2}", _note))
    print("sub:", re.sub(r"[A-Z]+\d{2}", "<PROMO>", _note))
    print("split:", re.split(r"[,;]\s*", "Boston, MA; Austin, TX; Denver, CO"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Building blocks: character classes, quantifiers, and anchors

    - **Character classes:** `\d` digit, `\w` letter/digit/underscore, `\s` whitespace, `.` any char except newline, `[A-Z]` uppercase letter, `[^0-9]` anything *not* a digit.
    - **Quantifiers:** `+` (1 or more), `*` (0 or more), `?` (0 or 1), `{3}` (exact 3), `{2,4}` (2 to 4).
    - **Anchors:** `^` start of string, `$` end of string, `\b` word boundary.
    """)
    return


@app.cell
def _(data, re):
    products = data.load("products")
    _sku_re = re.compile(r"^HG-[A-Z]{3}-\d{5}$")
    _valid = [bool(_sku_re.fullmatch(s)) for s in products["sku"]]
    print(f"Checked {len(_valid)} Harbor Goods SKUs: {sum(_valid)} valid")
    print("Sample SKUs:", products["sku"].head(4).tolist())
    return (products,)


@app.cell
def _(mo):
    mo.md(r"""
    ## Groups, named groups, and `re.compile`

    Parentheses `( ... )` capture parts of a match. **Named groups** `(?P<name>...)` make complex patterns readable.
    When you reuse a pattern in a loop, compile it once with `re.compile(...)`.
    """)
    return


@app.cell
def _(products, re):
    _sku_parts = re.compile(r"^HG-(?P<dept>[A-Z]{3})-(?P<num>\d{5})$")
    for _sku in products["sku"].head(4):
        _m = _sku_parts.fullmatch(_sku)
        if _m:
            print(_sku, "-> dept:", _m.group("dept"), "num:", _m.group("num"))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Harbor Goods: parsing mixed date formats from raw orders

    In the `raw` variant of Harbor Goods orders, about 5% of dates arrive as `MM/DD/YYYY` or `DD-Mon-YYYY` instead of `YYYY-MM-DD`.
    Regex lets us inspect and classify those formats cleanly.
    """)
    return


@app.cell
def _(data, re):
    _raw_orders = data.load("orders", variant="raw")
    _iso_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    _non_iso = [d for d in _raw_orders["order_date"].astype(str) if not _iso_re.fullmatch(d)]
    print(f"Non-ISO dates in raw orders: {len(_non_iso)}")
    print("Examples:", _non_iso[:6])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Flags

    Pass flags like `re.IGNORECASE` (`re.I`) or `re.MULTILINE` (`re.M`) to change how matching behaves.
    """)
    return


@app.cell
def _(re):
    _text = "Promo: summer24 and BLACKFRI25"
    print("Case-sensitive:", re.findall(r"[A-Z]{3,}\d{2}", _text))
    print("IGNORECASE:    ", re.findall(r"[A-Z]{3,}\d{2}", _text, flags=re.IGNORECASE))
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Try it: interactive pattern tester

    Edit the pattern or sample text below to see live matches.
    """)
    return


@app.cell
def _(mo):
    pattern_input = mo.ui.text(value=r"HG-[A-Z]{3}-\d{5}", label="Regex pattern", full_width=True)
    text_input = mo.ui.text(
        value="SKUs: HG-KIT-00001, HG-OUT-00002, bad-sku-99, HG-APP-00003",
        label="Text to search",
        full_width=True,
    )
    mo.vstack([pattern_input, text_input])
    return pattern_input, text_input


@app.cell
def _(mo, pattern_input, re, text_input):
    try:
        _found = re.findall(pattern_input.value, text_input.value)
        _out = mo.md(f"**Matches ({len(_found)}):** `{_found}`")
    except re.error as _exc:
        _out = mo.md(f"**Invalid regex:** `{_exc}`")
    _out
    return


@app.cell
def _(L):
    q_regex = L.quiz(
        "Which function should you use to check that an entire string is a valid SKU?",
        [
            "re.search()",
            "re.match()",
            "re.fullmatch()",
            "re.findall()",
        ],
        answer="re.fullmatch()",
        why="re.fullmatch() requires the entire string to match, so trailing junk like 'HG-KIT-00001-EXTRA' is rejected.",
    )
    q_regex.ui
    return (q_regex,)


@app.cell
def _(q_regex):
    q_regex.feedback()
    return


@app.cell
def _(L):
    L.mistakes(
        [
            (
                "Forgetting the `r` prefix on regex strings",
                r"Write `r'\d+'` instead of `'\d+'` so Python does not interpret backslashes as escape sequences.",
            ),
            (
                "Using `re.match()` to validate a whole string",
                "`re.match()` only anchors the start. Use `re.fullmatch()` (or `^...$`) to reject trailing characters.",
            ),
            (
                "Using regex when a plain string method is clearer",
                "Prefer `'@' in email` or `s.startswith('HG-')` whenever no pattern matching is needed.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("101.16")
    return


if __name__ == "__main__":
    app.run()
