"""102.18 · Capstone: end-to-end retail analysis — reference solutions."""

from pathlib import Path

import numpy as np
import pandas as pd


def load_and_clean(orders_raw: pd.DataFrame) -> pd.DataFrame:
    df = orders_raw.drop_duplicates()  # exact double-loaded rows
    df = df.drop_duplicates(subset="order_id", keep="first").copy()  # same order, different text
    df["order_date"] = pd.to_datetime(df["order_date"], format="mixed")
    # '$1,234.50' -> 1234.50
    df["order_total"] = (
        df["order_total"].astype(str).str.replace(r"[$,\s]", "", regex=True).astype(float)
    )
    df["net_sales"] = pd.to_numeric(df["net_sales"])
    return df[df["status"] == "completed"].reset_index(drop=True)


def actual_vs_target(
    orders: pd.DataFrame,
    stores: pd.DataFrame,
    targets: pd.DataFrame,
) -> pd.DataFrame:
    joined = orders.merge(stores[["store_id", "region"]], on="store_id", how="left")
    joined["month"] = joined["order_date"].dt.to_period("M").dt.to_timestamp()
    actual = joined.groupby(["month", "region"], as_index=False)["net_sales"].sum()
    actual = actual.rename(columns={"net_sales": "actual"})

    tgt = targets[["month", "region", "target_net_sales"]].rename(
        columns={"target_net_sales": "target"}
    )
    tgt["month"] = pd.to_datetime(tgt["month"])
    out = tgt.merge(actual, on=["month", "region"], how="left")  # keep every target row
    out["actual"] = out["actual"].fillna(0.0).round(2)
    out["target"] = out["target"].astype(float)
    out["variance"] = (out["actual"] - out["target"]).round(2)
    with np.errstate(divide="ignore", invalid="ignore"):
        pct = np.where(out["target"] != 0, out["actual"] / out["target"] * 100, np.nan)
    out["attainment_pct"] = np.round(pct, 1)
    cols = ["month", "region", "actual", "target", "variance", "attainment_pct"]
    return out[cols].sort_values(["month", "region"]).reset_index(drop=True)


def region_gap(
    avt: pd.DataFrame,
    region: str,
    start: str,
    end: str,
) -> dict[str, float | int | str]:
    mask = (
        (avt["region"] == region)
        & (avt["month"] >= pd.Timestamp(start))
        & (avt["month"] <= pd.Timestamp(end))
    )
    sub = avt.loc[mask]
    actual = round(float(sub["actual"].sum()), 2)
    target = round(float(sub["target"].sum()), 2)
    return {
        "region": region,
        "actual": actual,
        "target": target,
        "variance": round(actual - target, 2),
        "attainment_pct": round(actual / target * 100, 1) if target else 0.0,
        "months": len(sub),
    }


def quarter_forecast(monthly_sales: pd.Series, periods: int = 3) -> pd.Series:
    n = len(monthly_sales)
    t = np.arange(n)
    slope, intercept = np.polyfit(t, monthly_sales.to_numpy(dtype=float), 1)
    future_t = np.arange(n, n + periods)
    values = np.clip(intercept + slope * future_t, 0.0, None).round(2)
    last = monthly_sales.index.max()
    idx = pd.date_range(last + pd.offsets.MonthBegin(1), periods=periods, freq="MS")
    return pd.Series(values, index=idx, name="forecast")


def write_findings(
    summary: dict[str, float | int | str],
    forecast: pd.Series,
    path: Path,
) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Findings: {summary['region']}",
        "",
        "## Actual vs target",
        "",
        f"- Actual net sales: ${summary['actual']:,.2f}",
        f"- Target net sales: ${summary['target']:,.2f}",
        f"- Variance: ${summary['variance']:,.2f}",
        f"- Attainment: {summary['attainment_pct']:.1f}%",
        "",
        "## Forecast",
        "",
        *[f"- {d:%Y-%m}: ${v:,.2f}" for d, v in forecast.items()],
        "",
    ]
    out.write_text("\n".join(lines), encoding="utf-8")
    return out
