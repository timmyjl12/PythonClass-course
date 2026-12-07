"""102.15 · Data validation — reference solutions."""

from collections.abc import Iterable
from typing import Any, Literal

import pandas as pd
import pandera.pandas as pa
from pydantic import BaseModel, Field, ValidationError, field_validator


class OrderIn(BaseModel):
    order_id: str
    channel: Literal["store", "web", "mobile_app"]
    item_count: int = Field(gt=0)
    order_total: float = Field(gt=0)

    @field_validator("order_id")
    @classmethod
    def _non_empty_id(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("order_id must not be blank")
        return cleaned


def validate_rows(
    rows: Iterable[dict[str, Any]],
) -> tuple[list[OrderIn], list[dict[str, Any]]]:
    valid: list[OrderIn] = []
    errors: list[dict[str, Any]] = []
    for idx, row in enumerate(rows):
        try:
            valid.append(OrderIn.model_validate(row))
        except ValidationError as exc:
            errors.append({"index": idx, "error": str(exc)})
    return valid, errors


def orders_schema() -> pa.DataFrameSchema:
    return pa.DataFrameSchema(
        {
            "order_id": pa.Column(str, nullable=False),
            "channel": pa.Column(str, pa.Check.isin(["store", "web", "mobile_app"])),
            "status": pa.Column(str, pa.Check.isin(["completed", "cancelled"])),
            "net_sales": pa.Column(float, pa.Check.ge(0)),
            "order_total": pa.Column(float, pa.Check.ge(0)),
        },
        coerce=True,
    )


def failure_cases(df: pd.DataFrame) -> pd.DataFrame:
    schema = orders_schema()
    try:
        schema.validate(df, lazy=True)
    except pa.errors.SchemaErrors as exc:
        return exc.failure_cases
    return pd.DataFrame()
