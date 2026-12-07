# Changelog

All notable changes to the course.

## [2.0.0] - 2026-12 - The guided course

This is a complete rebuild of the earlier notebook-based course.

### Added
- **`course` runner** (`uv run course`): next lesson, start, check, hint, progress, reset, doctor, plus a menu.
- **Graded exercises** for every lesson except the reading-only ones: starter file, automatic checks, hints that unlock one at a time, and reference solutions.
- **Harbor Goods Co. dataset**: one fictional retail company with 10 linked tables. It comes in four sizes (tiny to 4 million orders) and has clean and deliberately messy variants. It is generated, reproducible and documented.
- **Lessons as marimo notebooks**: reactive, plain `.py` files. They can be opened in Jupyter and are published as web pages.
- **Course website** generated from the lessons (`uv run course build site`).
- **New tracks and topics**:
  - **000 Onboarding**: course tour, tools, git, reading errors.
  - **101**: modules, type hints, testing, debugging, regex, standard library.
  - **102**: data cleaning, Excel automation, DuckDB, Polars, HTTP APIs, logging, command-line tools, data validation, interactive apps, Power BI.
  - **103**: performance, medallion pipeline, jobs and bundles, Unity Catalog, capstone.
  - **104 Production & AI** (new): packaging, code quality, advanced testing, CI, FastAPI, Docker, LLM APIs, retrieval, agents, MLflow, capstone.
- **Continuous checks** (GitHub Actions on Windows and Linux): every lesson runs, every solution passes, every starter file fails, the data is reproducible, and the site has no broken links.
- **`course docker`**: run any lesson in a ready-made Linux container with Java and Spark.

### Changed
- Setup is one command (`uv sync`) from a lock file. It replaces the unpinned `requirements.txt`, which is now generated for pip users.
- Dates use the standard library `zoneinfo` instead of `pendulum` and `pytz`. Charts use plotly express instead of `cufflinks`.
- Forecasting uses statsmodels and scikit-learn. Prophet was dropped because it needs a C++ toolchain on Windows.

### Removed
- Hand-maintained tables of contents. Navigation now comes from the course catalog.
- Notebook checkpoints, backup copies and empty placeholder files.

---
## Earlier versions

Versions before 2.0.0 (2017–2025) were a set of standalone notebooks. They are not part of this release.
