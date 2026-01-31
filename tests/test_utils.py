"""Tests for the utils module (AC-004)."""

import pytest
from datetime import datetime


class TestFormatDate:
    """Tests for format_date function."""

    def test_format_date_returns_readable_format(self):
        """format_date converts ISO date to readable format."""
        from ticktick_mcp_py.utils import format_date

        result = format_date("2026-02-13T00:00:00.000+0000")
        assert result == "Fri 13 Feb 26"

    def test_format_date_includes_time_when_requested(self):
        """format_date includes time for non-midnight times."""
        from ticktick_mcp_py.utils import format_date

        result = format_date("2026-02-13T14:30:00.000+0000", include_time=True)
        assert result == "Fri 13 Feb 26 14:30"

    def test_format_date_returns_none_for_none_input(self):
        """format_date returns None for None input."""
        from ticktick_mcp_py.utils import format_date

        result = format_date(None)
        assert result is None

    def test_format_date_returns_none_for_invalid_date(self):
        """format_date returns None for invalid date strings."""
        from ticktick_mcp_py.utils import format_date

        result = format_date("invalid-date")
        assert result is None


class TestFormatDateForApi:
    """Tests for format_date_for_api function."""

    def test_format_date_only_adds_time(self):
        """format_date_for_api adds midnight time to date-only strings."""
        from ticktick_mcp_py.utils import format_date_for_api

        result = format_date_for_api("2026-02-13")
        assert result == "2026-02-13T00:00:00+0000"

    def test_format_datetime_adds_timezone(self):
        """format_date_for_api adds timezone to datetime without one."""
        from ticktick_mcp_py.utils import format_date_for_api

        result = format_date_for_api("2026-02-13T14:30:00")
        assert result == "2026-02-13T14:30:00+0000"

    def test_format_datetime_with_timezone_unchanged(self):
        """format_date_for_api leaves datetime with timezone unchanged."""
        from ticktick_mcp_py.utils import format_date_for_api

        result = format_date_for_api("2026-02-13T14:30:00+0100")
        assert result == "2026-02-13T14:30:00+0100"


class TestFormatApiError:
    """Tests for format_api_error function."""

    def test_connection_error_message(self):
        """format_api_error returns helpful message for ConnectionError."""
        from ticktick_mcp_py.utils import format_api_error
        import requests

        error = requests.exceptions.ConnectionError()
        result = format_api_error(error)
        assert "Connection failed" in result
        assert "network" in result.lower()

    def test_timeout_error_message(self):
        """format_api_error returns helpful message for Timeout."""
        from ticktick_mcp_py.utils import format_api_error
        import requests

        error = requests.exceptions.Timeout()
        result = format_api_error(error)
        assert "timed out" in result.lower()

    def test_http_error_includes_status_code(self):
        """format_api_error includes status code for HTTPError."""
        from ticktick_mcp_py.utils import format_api_error
        import requests
        from unittest.mock import Mock

        response = Mock()
        response.status_code = 401
        error = requests.exceptions.HTTPError()
        error.response = response

        result = format_api_error(error)
        assert "401" in result


class TestLevenshteinDistance:
    """Tests for levenshtein_distance function."""

    def test_identical_strings_have_zero_distance(self):
        """Identical strings have distance 0."""
        from ticktick_mcp_py.utils import levenshtein_distance

        assert levenshtein_distance("hello", "hello") == 0

    def test_single_character_difference(self):
        """Single character difference has distance 1."""
        from ticktick_mcp_py.utils import levenshtein_distance

        assert levenshtein_distance("hello", "hallo") == 1

    def test_empty_string_comparison(self):
        """Empty string vs non-empty has distance of string length."""
        from ticktick_mcp_py.utils import levenshtein_distance

        assert levenshtein_distance("", "hello") == 5
        assert levenshtein_distance("hello", "") == 5

    def test_completely_different_strings(self):
        """Completely different strings have high distance."""
        from ticktick_mcp_py.utils import levenshtein_distance

        assert levenshtein_distance("abc", "xyz") == 3


class TestFindTaskByTitle:
    """Tests for find_task_by_title function."""

    def test_exact_match_finds_task(self):
        """Exact match mode finds exact title."""
        from ticktick_mcp_py.utils import find_task_by_title

        tasks = [
            {"title": "Buy groceries"},
            {"title": "Call mom"},
        ]
        result = find_task_by_title(tasks, "Call mom", "exact")
        assert result is not None
        assert result["title"] == "Call mom"

    def test_exact_match_case_insensitive(self):
        """Exact match is case-insensitive."""
        from ticktick_mcp_py.utils import find_task_by_title

        tasks = [{"title": "Call Mom"}]
        result = find_task_by_title(tasks, "call mom", "exact")
        assert result is not None

    def test_partial_match_finds_containing(self):
        """Partial match finds tasks containing search term."""
        from ticktick_mcp_py.utils import find_task_by_title

        tasks = [{"title": "Buy groceries for dinner"}]
        result = find_task_by_title(tasks, "groceries", "partial")
        assert result is not None

    def test_fuzzy_match_finds_similar(self):
        """Fuzzy match finds similar titles with typos."""
        from ticktick_mcp_py.utils import find_task_by_title

        tasks = [{"title": "Test task"}]
        result = find_task_by_title(tasks, "Tset task", "fuzzy")
        assert result is not None

    def test_returns_none_when_not_found(self):
        """Returns None when no match found."""
        from ticktick_mcp_py.utils import find_task_by_title

        tasks = [{"title": "Something else"}]
        result = find_task_by_title(tasks, "nonexistent", "exact")
        assert result is None
