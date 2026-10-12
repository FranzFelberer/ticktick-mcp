"""Standalone interactive OAuth re-auth for TickTick MCP Server.

Run this from a real terminal -- never from inside the MCP server itself.
TickTick issues no refresh_token, so a expired cached token can only be
renewed via a fresh browser login + consent. ticktick-py's OAuth2 handles
that by opening a browser and then prompting on stdin for the URL you were
redirected to. That page will show "connection refused" -- that's expected,
nothing needs to be listening there. Copy the full address-bar URL and
paste it back at the prompt.
"""

from ticktick.oauth2 import OAuth2

from ticktick_mcp_py.config import get_credentials, get_token_cache_path


def main() -> None:
    client_id, client_secret = get_credentials()
    token_cache_path = get_token_cache_path()

    print(f"TickTick re-auth -- token cache: {token_cache_path}")
    OAuth2(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri="http://localhost:8080",
        cache_path=token_cache_path,
    )
    print("Token cache refreshed.")


if __name__ == "__main__":
    main()
