"""Tests for environment variable configuration (AC-002)."""

import os
from unittest import mock

import pytest


class TestEnvironmentVariableSupport:
    """Test suite for environment variable configuration."""

    def test_token_cache_path_from_env_variable(self):
        """AC-002: Token cache path can be configured via TOKEN_CACHE_PATH env var."""
        from ticktick_mcp_py.config import get_token_cache_path

        with mock.patch.dict(os.environ, {"TOKEN_CACHE_PATH": "/custom/path/.token"}):
            path = get_token_cache_path()
            assert path == "/custom/path/.token"

    def test_token_cache_path_default_when_env_not_set(self):
        """Token cache path falls back to default when env var not set."""
        from ticktick_mcp_py.config import get_token_cache_path

        # Ensure TOKEN_CACHE_PATH is not set
        env = os.environ.copy()
        env.pop("TOKEN_CACHE_PATH", None)

        with mock.patch.dict(os.environ, env, clear=True):
            path = get_token_cache_path()
            assert path.endswith(".token-oauth")

    def test_credentials_from_env_variables(self):
        """AC-002: Credentials can be configured via environment variables."""
        from ticktick_mcp_py.config import get_credentials

        test_env = {
            "TICKTICK_CLIENT_ID": "test_client_id",
            "TICKTICK_CLIENT_SECRET": "test_client_secret",
        }

        with mock.patch.dict(os.environ, test_env, clear=True):
            client_id, client_secret = get_credentials()
            assert client_id == "test_client_id"
            assert client_secret == "test_client_secret"

    def test_credentials_raises_when_missing(self):
        """Raises ValueError when required credentials are missing."""
        from ticktick_mcp_py.config import get_credentials

        with mock.patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Missing TickTick credentials"):
                get_credentials()

    def test_env_file_not_required(self):
        """AC-002: .env file is not required when env vars are provided directly."""
        from ticktick_mcp_py.config import get_credentials

        # Simulate environment without .env file but with direct env vars
        test_env = {
            "TICKTICK_CLIENT_ID": "direct_client_id",
            "TICKTICK_CLIENT_SECRET": "direct_client_secret",
        }

        with mock.patch.dict(os.environ, test_env, clear=True):
            client_id, client_secret = get_credentials()
            assert client_id == "direct_client_id"
            assert client_secret == "direct_client_secret"


class TestV2Credentials:
    """Test suite for V2 API credentials (AC-001, AC-003)."""

    def test_get_v2_credentials_returns_tuple_when_set(self):
        """AC-001: V2 credentials can be configured via environment variables."""
        from ticktick_mcp_py.config import get_v2_credentials

        test_env = {
            "TICKTICK_USERNAME": "test_user@example.com",
            "TICKTICK_PASSWORD": "test_password",
        }

        with mock.patch.dict(os.environ, test_env, clear=True):
            result = get_v2_credentials()
            assert result == ("test_user@example.com", "test_password")

    def test_get_v2_credentials_returns_none_when_missing(self):
        """AC-001: Returns None when V2 credentials are not set."""
        from ticktick_mcp_py.config import get_v2_credentials

        with mock.patch.dict(os.environ, {}, clear=True):
            result = get_v2_credentials()
            assert result is None

    def test_get_v2_credentials_returns_none_when_partial(self):
        """AC-001: Returns None when only username is set."""
        from ticktick_mcp_py.config import get_v2_credentials

        test_env = {"TICKTICK_USERNAME": "test_user@example.com"}

        with mock.patch.dict(os.environ, test_env, clear=True):
            result = get_v2_credentials()
            assert result is None

    def test_get_v2_credentials_returns_none_when_only_password(self):
        """AC-001: Returns None when only password is set."""
        from ticktick_mcp_py.config import get_v2_credentials

        test_env = {"TICKTICK_PASSWORD": "test_password"}

        with mock.patch.dict(os.environ, test_env, clear=True):
            result = get_v2_credentials()
            assert result is None

    def test_has_v2_credentials_true_when_set(self):
        """AC-003: has_v2_credentials returns True when both are set."""
        from ticktick_mcp_py.config import has_v2_credentials

        test_env = {
            "TICKTICK_USERNAME": "test_user@example.com",
            "TICKTICK_PASSWORD": "test_password",
        }

        with mock.patch.dict(os.environ, test_env, clear=True):
            assert has_v2_credentials() is True

    def test_has_v2_credentials_false_when_missing(self):
        """AC-003: has_v2_credentials returns False when not set."""
        from ticktick_mcp_py.config import has_v2_credentials

        with mock.patch.dict(os.environ, {}, clear=True):
            assert has_v2_credentials() is False
