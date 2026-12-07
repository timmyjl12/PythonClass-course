"""101.18 · Intro to pandas — exercises.

Work in workspace/101.18/exercises.py (created by `uv run course start 101.18`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 101.18`.
"""

import pandas as pd


def completed_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``orders`` containing only rows where ``status == 'completed'``.

    >>> import pandas as pd
    >>> df = pd.DataFrame({'order_id': ['O1', 'O2'], 'status': ['completed', 'cancelled']})
    >>> completed_orders(df)['order_id'].tolist()
    ['O1']
    """
    raise NotImplementedError


def add_month_column(orders: pd.DataFrame) -> pd.DataFrame:
    """Return a NEW DataFrame with a ``month`` column formatted as ``'YYYY-MM'`` from ``order_date``.

    Do not mutate the input ``orders`` DataFrame.

    >>> import pandas as pd
    >>> df = pd.DataFrame({'order_date': pd.to_datetime(['2024-01-15', '2024-12-03'])})
    >>> add_month_column(df)['month'].tolist()
    ['2024-01', '2024-12']
    """
    raise NotImplementedError


def top_customers(orders: pd.DataFrame, n: int) -> pd.Series:
    """Return the top ``n`` customers by total ``net_sales`` (descending) as a Series.

    Count only completed orders (``status == 'completed'``) and ignore guest orders
    where ``customer_id`` is missing. Index is ``customer_id``, values are summed
    ``net_sales`` rounded to 2 decimal places.

    >>> import pandas as pd
    >>> df = pd.DataFrame({'customer_id': ['C1', 'C2', 'C1', None], 'status': ['completed'] * 4, 'net_sales': [50.0, 80.0, 60.0, 200.0]})
    >>> top_customers(df, 2).to_dict()
    {'C1': 110.0, 'C2': 80.0}
    """
    raise NotImplementedError


def orders_with_region(orders: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    """Left-join ``orders`` with ``stores[['store_id', 'region']]`` on ``store_id``.

    >>> import pandas as pd
    >>> o = pd.DataFrame({'order_id': ['O1'], 'store_id': ['S001']})
    >>> s = pd.DataFrame({'store_id': ['S001'], 'region': ['Northeast'], 'city': ['Boston']})
    >>> orders_with_region(o, s)[['order_id', 'region']].to_dict('records')
    [{'order_id': 'O1', 'region': 'Northeast'}]
    """
    raise NotImplementedError


def channel_share(orders: pd.DataFrame) -> pd.Series:
    """Return each ``channel``'s percentage share of orders, rounded to 1 decimal place.

    Index is the channel name, sorted descending by share.

    >>> import pandas as pd
    >>> df = pd.DataFrame({'channel': ['web', 'web', 'store', 'mobile_app']})
    >>> channel_share(df).to_dict()
    {'web': 50.0, 'store': 25.0, 'mobile_app': 25.0}
    """
    raise NotImplementedError
