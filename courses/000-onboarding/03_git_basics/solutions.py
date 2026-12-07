"""000.03 · Git & GitHub basics — reference solutions."""

from fnmatch import fnmatch


def is_good_commit_message(msg: str) -> bool:
    """Check whether ``msg`` follows basic commit message style rules."""
    lines = msg.splitlines()
    if not lines:
        return False
    summary = lines[0]
    if not summary.strip():
        return False
    if len(summary) > 72:
        return False
    if summary.endswith("."):
        return False
    return not (len(lines) > 1 and lines[1] != "")


def parse_status_porcelain(text: str) -> dict[str, list[str]]:
    """Group file paths by their trimmed status code from ``git status --porcelain``."""
    grouped: dict[str, list[str]] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        code = line[:2].strip()
        path = line[3:]
        grouped.setdefault(code, []).append(path)
    return grouped


def should_ignore(path: str, patterns: list[str]) -> bool:
    """Return True if ``path`` matches any simple .gitignore-style pattern."""
    normalised = path.replace("\\", "/").removeprefix("./").lstrip("/")
    parts = normalised.split("/")
    name = parts[-1]

    for raw in patterns:
        pat = raw.strip()
        if not pat or pat.startswith("#"):
            continue
        if pat.endswith("/"):
            # Directory pattern: matches if that folder appears anywhere in the path.
            folder = pat.rstrip("/")
            if any(part == folder for part in parts[:-1]) or normalised == folder:
                return True
        elif "/" in pat:
            if fnmatch(normalised, pat):
                return True
        else:
            if fnmatch(name, pat) or fnmatch(normalised, pat):
                return True
    return False
