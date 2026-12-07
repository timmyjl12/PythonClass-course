"""102.15 · Data validation — exercises.

Work in workspace/102.15/exercises.py, then run `uv run course check 102.15`.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any, Literal

import pandas as pd
import pandera.pandas as pa
from pydantic import BaseModel, model_validator

Channel = Literal["store", "web", "mobile_app"]


class OrderIn(BaseModel):
    """Validated inbound Harbor Goods order record (Pydantic v2).

    Fields:
    - ``order_id``: non-empty ``str`` (whitespace stripped)
    - ``channel``: one of ``"store"``, ``"web"``, ``"mobile_app"``
    - ``item_count``: ``int`` strictly greater than 0
    - ``order_total``: ``float`` strictly greater than 0

    >>> o = OrderIn(order_id="O1", channel="web", item_count=2, order_total=49.99)
    >>> o.channel
    'web'
    """

    @model_validator(mode="before")
    @classmethod
    def _stub(cls, data: Any) -> Any:
        raise NotImplementedError


def validate_rows(
    rows: Iterable[dict[str, Any]],
) -> tuple[list[OrderIn], list[dict[str, Any]]]:
    """Validate each dict in ``rows`` with ``OrderIn``.

    Returns ``(valid, errors)`` where:
    - ``valid`` is a list of ``OrderIn`` instances.
    - ``errors`` is a list of dicts ``{"index": i, "error": str(exc)}`` for each failing row.

    >>> valid, errors = validate_rows([{"order_id": "O1", "channel": "web", "item_count": 1, "order_total": 10.0}])
    >>> len(valid), len(errors)
    (1, 0)
    """
    raise NotImplementedError


def orders_schema() -> pa.DataFrameSchema:
    """Return a Pandera ``DataFrameSchema`` for Harbor Goods orders.

    Required columns (with ``coerce=True``):
    - ``order_id``: string, non-nullable
    - ``channel``: string, values in ``["store", "web", "mobile_app"]``
    - ``status``: string, values in ``["completed", "cancelled"]``
    - ``net_sales``: float, ``>= 0``
    - ``order_total``: float, ``>= 0``

    >>> schema = orders_schema()
    >>> isinstance(schema, pa.DataFrameSchema)
    True
    """
    raise NotImplementedError


def failure_cases(df: pd.DataFrame) -> pd.DataFrame:
    """Validate ``df`` lazily against ``orders_schema()`` and return the failure cases DataFrame.

    If ``df`` is completely valid, return an empty DataFrame.

    >>> from pyclass import data
    >>> failure_cases(data.load("orders")).empty
    True
    """
    raise NotImplementedError
