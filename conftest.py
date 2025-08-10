"""Pytest configuration for test discovery.

This file ensures that the `etl_metrics_api` package is importable when tests
are run from within the `etl_metrics_api/tests` directory.  It prepends
the project root to `sys.path` so that Python can locate the package.
"""

import os
import sys

# Directory of this file (tests folder)
_TESTS_DIR = os.path.dirname(__file__)
# Package directory (etl_metrics_api)
_PACKAGE_DIR = os.path.abspath(os.path.join(_TESTS_DIR, os.pardir))
# Project root directory (parent of etl_metrics_api)
_PROJECT_ROOT = os.path.abspath(os.path.join(_PACKAGE_DIR, os.pardir))

if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)