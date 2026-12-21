"""Shared test setup."""

import os
import time

import pytest


@pytest.fixture(autouse=True)
def vienna_local_time():
    """Run every test with Europe/Vienna as the system time zone.

    Date handling converts between UTC (API) and local time, so results
    must not depend on the machine running the tests.
    """
    old = os.environ.get("TZ")
    os.environ["TZ"] = "Europe/Vienna"
    time.tzset()
    yield
    if old is None:
        os.environ.pop("TZ", None)
    else:
        os.environ["TZ"] = old
    time.tzset()
