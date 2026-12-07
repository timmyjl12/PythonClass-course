"""000.03 · Git & GitHub basics — exercises.

Work in workspace/000.03/exercises.py (created by `uv run course start 000.03`).
Replace each `raise NotImplementedError` with your code, then run `uv run course check 000.03`.
"""


def is_good_commit_message(msg: str) -> bool:
    """Return True if ``msg`` follows good commit-message rules.

    Rules:
    - Non-empty first line (the summary), stripped of leading/trailing whitespace on the whole message.
    - Summary is at most 72 characters long.
    - Summary does NOT end with a period (``'.'``).
    - If there are more lines after the summary, the second line MUST be blank.

    >>> is_good_commit_message("Add shipping fee helper")
    True
    >>> is_good_commit_message("Add shipping fee helper.")
    False
    >>> is_good_commit_message("Add helper\n\nExplains why we need it.")
    True
    >>> is_good_commit_message("Add helper\nMissing blank line")
    False
    """
    raise NotImplementedError


def parse_status_porcelain(text: str) -> dict[str, list[str]]:
    """Parse ``git status --porcelain`` output into ``{status_code: [paths]}``.

    Each non-empty line has a 2-character status code, a single space, then the path:
    for example ``' M lesson.py'`` or ``'?? notes.txt'``.
    Strip surrounding spaces from the status code (so ``' M'`` becomes ``'M'``),
    and keep paths in the order they appear.

    >>> parse_status_porcelain(" M app.py\n?? notes.txt\n M utils.py\n")
    {'M': ['app.py', 'utils.py'], '??': ['notes.txt']}
    >>> parse_status_porcelain("")
    {}
    """
    raise NotImplementedError


def should_ignore(path: str, patterns: list[str]) -> bool:
    """Return True if ``path`` matches any ``.gitignore``-style pattern in ``patterns``.

    Use forward slashes in ``path`` (e.g. ``'build/site/index.html'``).
    Ignore blank patterns and comment lines starting with ``'#'``.
    Support:
    - Directory patterns ending with ``'/'`` (e.g. ``'build/'`` matches ``'build/a.txt'``
      or ``'sub/build/a.txt'``).
    - Wildcard patterns via ``fnmatch.fnmatch`` matched against either the full path
      or the filename alone (e.g. ``'*.pyc'`` matches ``'src/app.pyc'``).

    >>> should_ignore("src/app.pyc", ["*.pyc", "build/"])
    True
    >>> should_ignore("build/site/index.html", ["*.pyc", "build/"])
    True
    >>> should_ignore("src/app.py", ["*.pyc", "build/"])
    False
    """
    raise NotImplementedError
