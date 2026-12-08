"""List stderr text and absolute paths that leaked into exported lesson pages (build/site/lessons/app/*.html).

With --fail-on-warnings, exit 1 if any Python warning or build-machine path appears (used in CI). Intentional
teaching output (logging lessons, MLflow notices) is allowed.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

args = [a for a in sys.argv[1:] if not a.startswith("--")]
STRICT = "--fail-on-warnings" in sys.argv
site = Path(args[0] if args else "build/site/lessons/app")
WARNING = re.compile(r"\b\w*Warning\b:|site-packages/")
# Any absolute path to this machine's checkout, home, venv or temp folder (wherever the build runs).
_here = [str(Path.cwd().resolve()).replace("\\", "/"), str(Path.home()).replace("\\", "/")]
BUILD_PATH = re.compile(
    "|".join(
        [r"/home/runner/", r"/opt/venv/", r"/course/\.venv/", r"/tmp/pyclass-", r"/tmp/marimo_"]
        + [re.escape(p) + "/" for p in _here if len(p) > 3]
    )
)
bad = []
STDERR = re.compile(r'"name": "stderr", "text": "((?:[^"\\]|\\.)*)"')
PATHS = re.compile(r"(?:/home/[^/\s\"]+|/course/\.venv|/root/|[A-Z]:\\\\Users\\\\)")
total = Counter()
for page in sorted(site.glob("*.html")):
    html = page.read_text(encoding="utf-8")
    lines = []
    for m in STDERR.finditer(html):
        for line in json.loads('"' + m.group(1) + '"').splitlines():
            line = line.strip()
            if line and not re.fullmatch(r"\[Stage[^\]]*\][\s\d/()>:]*", line) and "\r" not in line:
                lines.append(line[:160])
    paths = len(PATHS.findall(html))
    bad += [f"{page.stem}: {ln}" for ln in lines if WARNING.search(ln)]
    bad += [f"{page.stem}: build path in page" for _ in BUILD_PATH.findall(html)][:1]
    if lines or paths:
        print(f"== {page.stem}: {len(lines)} stderr line(s), {paths} absolute path(s)")
        for line, n in Counter(lines).most_common(4):
            print(f"   {n}x {line}")
        total[page.stem] = len(lines) + paths
print(f"pages with noise: {len(total)}")
if STRICT and bad:
    print("\n".join(["FAIL: warnings or build paths in published pages:", *bad[:20]]))
    sys.exit(1)
