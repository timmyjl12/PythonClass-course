"""102.01 · Cleaning messy data — exercises.

Work in workspace/102.01/exercises.py, then run `uv run course check 102.01`.
"""

import pandas as pd


def parse_money_column(s: pd.Series) -> pd.Series:
    """Convert a Series of mixed numbers and currency strings like ``'$1,234.50'`` to floats.

    Unparseable values become ``NaN``. Preserves the original index.

    >>> parse_money_column(pd.Series(['$1,234.50', '99.5', 'bad'])).tolist()[:2]
    [1234.5, 99.5]
    """
    raise NotImplementedError


def parse_mixed_dates(s: pd.Series) -> pd.Series:
    """Parse a Series containing mixed date formats (ISO, ``MM/DD/YYYY``, ``DD-Mon-YYYY``).

    Returns a ``datetime64[ns]`` Series with unparseable values as ``NaT``.

    >>> parse_mixed_dates(pd.Series(['2024-01-15', '01/15/2024', '15-Jan-2024'])).dt.year.tolist()
    [2024, 2024, 2024]
    """
    raise NotImplementedError


def normalise_emails(s: pd.Series) -> pd.Series:
    """Strip leading/trailing whitespace and casefold email strings.

    Missing values (``NaN`` / ``<NA>``) must stay missing.

    >>> normalise_emails(pd.Series(['  Alice@Example.COM ', None])).iloc[0]
    'alice@example.com'
    """
    raise NotImplementedError


def drop_exact_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicate rows, keeping the first occurrence, with a fresh 0..N-1 index.

    >>> len(drop_exact_duplicates(pd.DataFrame({'a': [1, 1, 2], 'b': ['x', 'x', 'y']})))
    2
    """
    raise NotImplementedError


def find_orphans(items: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Return rows from ``items`` whose ``product_id`` does not appear in ``products['product_id']``.

    >>> items = pd.DataFrame({'product_id': ['P1', 'P999']})
    >>> products = pd.DataFrame({'product_id': ['P1', 'P2']})
    >>> find_orphans(items, products)['product_id'].tolist()
    ['P999']
    """
    raise NotImplementedError


def iqr_outliers(s: pd.Series) -> pd.Series:
    """Return a boolean Series that is ``True`` where ``s`` is outside ``[Q1 - 1.5*IQR, Q3 + 1.5*IQR]``.

    >>> iqr_outliers(pd.Series([10.0, 11.0, 12.0, 11.5, 500.0])).tolist()
    [False, False, False, False, True]
    """
    raise NotImplementedError
