"""Configuration management for TickTick MCP Server.

This module provides functions to retrieve configuration from environment
variables, supporting both .env files and direct environment variable
injection (e.g., in Docker containers).
"""

import os
from pathlib import Path
from typing import Tuple

# Try to load .env file if it exists, but don't require it
try:
    from dotenv import load_dotenv

    # Load from project root (3 levels up from this file)
    project_root = Path(__file__).parent.parent.parent
    env_file = project_root / ".env"
    load_dotenv(env_file)
except ImportError:
    pass


def get_token_cache_path() -> str:
    """Get the path for OAuth token cache.

    Returns the path from TOKEN_CACHE_PATH environment variable if set,
    otherwise returns a default path relative to the project root.

    Returns:
        The absolute path to the token cache file.
    """
    env_path = os.getenv("TOKEN_CACHE_PATH")
    if env_path:
        return env_path

    # Default: .token-oauth in the project root (3 levels up from this file)
    current_dir = Path(__file__).parent.parent.parent
    return str(current_dir / ".token-oauth")


def get_credentials() -> Tuple[str, str]:
    """Get TickTick API credentials from environment variables.

    Returns:
        A tuple of (client_id, client_secret).

    Raises:
        ValueError: If required credentials are not set.
    """
    client_id = os.getenv("TICKTICK_CLIENT_ID")
    client_secret = os.getenv("TICKTICK_CLIENT_SECRET")

    if not client_id or not client_secret:
        raise ValueError(
            "Missing TickTick credentials. "
            "Set TICKTICK_CLIENT_ID and TICKTICK_CLIENT_SECRET environment variables."
        )

    return client_id, client_secret


def get_v2_credentials() -> Tuple[str, str] | None:
    """Get TickTick V2 API credentials from environment variables (AC-001).

    V2 API uses username/password authentication instead of OAuth2.
    These credentials are optional - V2 features will gracefully degrade
    if not configured.

    Returns:
        A tuple of (username, password) if both are set, None otherwise.
    """
    username = os.getenv("TICKTICK_USERNAME")
    password = os.getenv("TICKTICK_PASSWORD")

    if username and password:
        return username, password

    return None


def has_v2_credentials() -> bool:
    """Check if V2 API credentials are configured (AC-003).

    Returns:
        True if both TICKTICK_USERNAME and TICKTICK_PASSWORD are set.
    """
    return get_v2_credentials() is not None
