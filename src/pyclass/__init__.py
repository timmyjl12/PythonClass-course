"""pyclass — runner, grader, catalog and dataset for the guided Python course."""

import logging as _logging
import os as _os
import warnings as _warnings

__version__ = "2.0.0"

# Known, harmless third-party notices. Without these filters they appear in lesson output and on the published
# site (with build-machine paths). Learners cannot act on them, so they only distract.
_QUIET = (
    # pyspark 4.x has not yet certified pandas 3; the features the course uses work.
    (r"PySpark does not yet fully support pandas", FutureWarning),
    # Starlette suggests the new `httpx2` package for TestClient; plain httpx works and is what lessons teach.
    (r"Using `httpx` with `starlette\.testclient` is deprecated", Warning),
)
for _message, _category in _QUIET:
    _warnings.filterwarnings("ignore", message=_message, category=_category)

# MLflow logs an "agent hint" and a pip-version notice at import/log time; neither applies to learners.
_os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
_logging.getLogger("mlflow.utils.environment").setLevel(_logging.ERROR)
