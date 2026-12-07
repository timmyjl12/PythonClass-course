import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell
def _():
    from datetime import date, datetime, timedelta, timezone
    from zoneinfo import ZoneInfo

    import marimo as mo
    import pandas as pd

    from pyclass import data
    from pyclass import lesson as L

    return L, ZoneInfo, data, date, datetime, mo, pd, timedelta, timezone


@app.cell
def _(L):
    L.header("102.02")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Why dates deserve their own lesson

    Retail runs on calendars: Black Friday spikes, fiscal years that start in February, stores in
    four US time zones, and daylight saving transitions that make a day 23 or 25 hours long.

    Modern Python has `zoneinfo` built into the standard library (Python 3.9+), replacing older
    third-party libraries like `pytz` and `pendulum` for almost all time-zone work.
    """)
    return


@app.cell
def _(data):
    orders = data.load("orders")
    customers = data.load("customers")
    stores = data.load("stores")
    print("orders date dtype:", orders["order_date"].dtype)
    orders[["order_id", "order_date", "store_id", "net_sales"]].head()
    return customers, orders, stores


@app.cell
def _(mo):
    mo.md(r"""
    ## 1 · `datetime` vs `pd.Timestamp` and `pd.to_datetime`

    Python's standard `date` and `datetime` represent single points in time. Inside a DataFrame,
    pandas uses `pd.Timestamp` (stored as `datetime64[ns]`). When parsing known formats, pass an
    explicit `format=` string so parsing is fast and catches typos.
    """)
    return


@app.cell
def _(datetime, pd):
    _py_dt = datetime(2024, 11, 29, 9, 30)
    _pd_ts = pd.Timestamp("2024-11-29 09:30:00")
    _parsed = pd.to_datetime(pd.Series(["2024-01-15", "2024-06-30"]), format="%Y-%m-%d")
    print("Python datetime:", repr(_py_dt))
    print("pandas Timestamp:", repr(_pd_ts))
    print("Parsed Series:", _parsed.tolist())
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2 · The `.dt` accessor

    Every datetime Series exposes `.dt` for vectorised calendar attributes: `.dt.year`,
    `.dt.month`, `.dt.day_name()`, `.dt.quarter`, and `.dt.isocalendar()`.
    """)
    return


@app.cell
def _(orders):
    _by_dow = (
        orders.assign(day_name=orders["order_date"].dt.day_name())
        .groupby("day_name")["net_sales"]
        .sum()
        .round(2)
    )
    _by_dow
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3 · Date ranges and business days

    `pd.date_range` generates regular calendars; `pd.bdate_range` keeps only weekdays (Mon–Fri).
    """)
    return


@app.cell
def _(pd):
    _all_days = pd.date_range("2024-01-01", "2024-01-14", freq="D")
    _biz_days = pd.bdate_range("2024-01-01", "2024-01-14")
    print(f"Calendar days: {len(_all_days)} | Business days: {len(_biz_days)}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4 · Time zones with `zoneinfo` & DST pitfalls

    Always store timestamps in **UTC** and convert to a store's local time zone only for display
    or local-day grouping. Use `ZoneInfo("America/New_York")` (IANA names), never fixed offsets
    like `UTC-5`, because offsets change for **Daylight Saving Time (DST)**.
    """)
    return


@app.cell
def _(ZoneInfo, datetime, timezone):
    _utc = datetime(2024, 7, 1, 16, 0, tzinfo=timezone.utc)
    for _tz_name in ["America/New_York", "America/Chicago", "America/Los_Angeles"]:
        _local = _utc.astimezone(ZoneInfo(_tz_name))
        print(f"{_tz_name:22s} -> {_local.strftime('%Y-%m-%d %H:%M %Z')}")

    # DST spring-forward pitfall: 2024-03-10 02:30 never existed in New York
    _before = datetime(2024, 3, 10, 6, 30, tzinfo=timezone.utc).astimezone(
        ZoneInfo("America/New_York")
    )
    _after = datetime(2024, 3, 10, 7, 30, tzinfo=timezone.utc).astimezone(
        ZoneInfo("America/New_York")
    )
    print(
        "1 hour in UTC across spring-forward:",
        _before.strftime("%H:%M %Z"),
        "->",
        _after.strftime("%H:%M %Z"),
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5 · Periods, fiscal years & ISO weeks

    Many retailers start their **fiscal year** on February 1 so holiday returns land in the same
    year as holiday sales. pandas supports this with `to_period("Y-JAN")` (year ending in January).
    For weekly reporting, **ISO 8601 weeks** (`YYYY-Www`) always start on Monday.
    """)
    return


@app.cell
def _(pd):
    _sample = pd.Series(pd.to_datetime(["2024-01-15", "2024-02-01", "2024-12-30"]))
    _fy = _sample.dt.to_period("Y-JAN").dt.qyear
    _iso = [f"{d.isocalendar().year}-W{d.isocalendar().week:02d}" for d in _sample.dt.date]
    pd.DataFrame({"date": _sample.dt.date, "fiscal_year_feb": _fy, "iso_week": _iso})
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6 · Computing retail holidays (Black Friday) & customer tenure

    US Thanksgiving is the **4th Thursday of November**; **Black Friday** is the next day.
    Customer **tenure** is simply the difference between a reference date and `signup_date`.
    """)
    return


@app.cell
def _(customers, date, pd, timedelta):
    def _black_friday(year: int) -> date:
        nov1 = date(year, 11, 1)
        days_to_thu = (3 - nov1.weekday()) % 7
        return nov1 + timedelta(days=days_to_thu + 22)

    for _yr in range(2022, 2026):
        print(f"Black Friday {_yr}: {_black_friday(_yr)}")

    _ref = pd.Timestamp("2025-12-31")
    _tenure_days = (_ref - customers["signup_date"]).dt.days
    print(f"Median customer tenure on 2025-12-31: {_tenure_days.median():.0f} days")
    return


@app.cell
def _(mo):
    year_slider = mo.ui.slider(2020, 2030, value=2024, label="Pick a year for Black Friday:")
    year_slider
    return (year_slider,)


@app.cell
def _(date, mo, timedelta, year_slider):
    _nov1 = date(year_slider.value, 11, 1)
    _bf = _nov1 + timedelta(days=(3 - _nov1.weekday()) % 7 + 22)
    mo.md(
        f"In **{year_slider.value}**, Black Friday falls on **{_bf.isoformat()}** "
        f"(ISO week `{_bf.isocalendar().year}-W{_bf.isocalendar().week:02d}`)."
    )
    return


@app.cell
def _(L):
    q = L.quiz(
        "Why should you use `ZoneInfo('America/New_York')` instead of a fixed `UTC-5` offset?",
        [
            "ZoneInfo is faster than timedelta",
            "New York switches between UTC-5 (EST) and UTC-4 (EDT) for Daylight Saving Time",
            "UTC-5 is not valid in Python 3.12",
        ],
        answer="New York switches between UTC-5 (EST) and UTC-4 (EDT) for Daylight Saving Time",
        why="IANA time zones encode historical and future DST rules; fixed offsets get half the year wrong.",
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
                "Using `pytz.timezone(...).localize(...)` in new code",
                "Use standard-library `zoneinfo.ZoneInfo` with `tzinfo=` or `.astimezone()` instead.",
            ),
            (
                "Using `d.year` with `d.isocalendar().week` for ISO week labels",
                "Late December / early January dates can belong to the adjacent ISO year. Always use `d.isocalendar().year`.",
            ),
            (
                "Comparing naive and timezone-aware datetimes",
                "Python raises `TypeError`. Localise naive timestamps to UTC first, then compare.",
            ),
        ]
    )
    return


@app.cell
def _(L):
    L.next_steps("102.02")
    return


if __name__ == "__main__":
    app.run()
