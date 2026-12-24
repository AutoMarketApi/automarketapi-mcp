"""Zero-dependency stdio-to-Streamable-HTTP bridge for the AutoMarketAPI MCP Server.

Reads newline-delimited JSON-RPC 2.0 messages from stdin, forwards them over HTTPS
to the hosted AutoMarketAPI Streamable HTTP MCP endpoint, and writes responses
back to stdout for stdio-only MCP clients.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any, TextIO

DEFAULT_ENDPOINT = "https://api.automarketapi.com/mcp"
DEFAULT_TIMEOUT_SECONDS = 30.0
USER_AGENT = "automarketapi-mcp/2.0.0"


def _jsonrpc_error(msg_id: Any, code: int, message: str) -> dict[str, Any]:
    """Build a JSON-RPC 2.0 error payload."""
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": code, "message": message},
    }


def _iter_sse_payloads(raw_body: str) -> list[str]:
    """Extract JSON event payloads from an SSE response body."""
    payloads: list[str] = []
    data_lines: list[str] = []

    for line in raw_body.splitlines():
        if line == "":
            if data_lines:
                payloads.append("\n".join(data_lines))
                data_lines.clear()
        elif line.startswith("data:"):
            data_lines.append(line[5:].lstrip())

    if data_lines:
        payloads.append("\n".join(data_lines))

    return payloads


class MCPStdioBridge:
    """Bridge newline-delimited JSON-RPC 2.0 stdio messages to Streamable HTTP."""

    def __init__(
        self,
        endpoint: str = DEFAULT_ENDPOINT,
        api_key: str = "",
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
        stdin: TextIO | None = None,
        stdout: TextIO | None = None,
        stderr: TextIO | None = None,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key.strip()
        self.timeout = timeout
        self.stdin = stdin if stdin is not None else sys.stdin
        self.stdout = stdout if stdout is not None else sys.stdout
        self.stderr = stderr if stderr is not None else sys.stderr
        self.session_id: str | None = None

    def _emit(self, payload: dict[str, Any] | list[Any]) -> None:
        """Write a single JSON-RPC line to stdout and flush immediately."""
        self.stdout.write(json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n")
        self.stdout.flush()

    def _build_headers(self) -> dict[str, str]:
        """Build HTTP headers for the Streamable HTTP MCP request."""
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": USER_AGENT,
        }
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        return headers

    def forward_message(self, raw_line: str) -> None:
        """Parse one JSON-RPC line, forward it upstream, and write any response."""
        try:
            message = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            self._emit(_jsonrpc_error(None, -32700, f"Parse error: {exc}"))
            return

        msg_id = message.get("id") if isinstance(message, dict) else None
        is_notification = isinstance(message, dict) and "id" not in message

        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(message, ensure_ascii=False).encode("utf-8"),
            headers=self._build_headers(),
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                session_header = resp.headers.get("Mcp-Session-Id")
                if session_header:
                    self.session_id = session_header

                body = resp.read().decode("utf-8", errors="replace").strip()
                if resp.status == 202 or not body or is_notification:
                    return

                content_type = (resp.headers.get("Content-Type") or "").lower()
                if "text/event-stream" in content_type:
                    for event_data in _iter_sse_payloads(body):
                        try:
                            self._emit(json.loads(event_data))
                        except json.JSONDecodeError:
                            continue
                    return

                parsed = json.loads(body)
                self._emit(parsed)

        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace").strip()
            if is_notification:
                return
            try:
                parsed_err = json.loads(err_body)
                if isinstance(parsed_err, dict) and "jsonrpc" in parsed_err:
                    self._emit(parsed_err)
                    return
            except json.JSONDecodeError:
                pass
            detail = err_body or exc.reason
            self._emit(_jsonrpc_error(msg_id, -32000, f"HTTP {exc.code}: {detail}"))

        except urllib.error.URLError as exc:
            if not is_notification:
                self._emit(_jsonrpc_error(msg_id, -32000, f"Network error: {exc.reason}"))

        except Exception as exc:  # pragma: no cover - defensive fallback
            if not is_notification:
                self._emit(_jsonrpc_error(msg_id, -32603, f"Bridge error: {exc}"))

    def run(self) -> int:
        """Read stdin line-by-line until EOF."""
        if not self.api_key:
            self.stderr.write(
                "[automarketapi-mcp] Warning: AUTOMARKET_API_KEY is not set; "
                "authenticated tool calls will return an auth prompt.\n"
            )
            self.stderr.flush()

        while True:
            line = self.stdin.readline()
            if not line:
                break
            stripped = line.strip()
            if not stripped:
                continue
            self.forward_message(stripped)

        return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for the stdio MCP bridge."""
    parser = argparse.ArgumentParser(
        prog="automarketapi-mcp",
        description=(
            "Stdio-to-Streamable-HTTP bridge for the hosted AutoMarketAPI MCP Server "
            "(https://api.automarketapi.com/mcp)."
        ),
    )
    parser.add_argument(
        "--endpoint",
        default=os.environ.get("AUTOMARKET_MCP_URL", DEFAULT_ENDPOINT),
        help=f"Hosted MCP endpoint URL (default: {DEFAULT_ENDPOINT})",
    )
    parser.add_argument(
        "--api-key",
        default=os.environ.get("AUTOMARKET_API_KEY", ""),
        help="AutoMarketAPI key (defaults to AUTOMARKET_API_KEY env var)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help=f"HTTP request timeout in seconds (default: {DEFAULT_TIMEOUT_SECONDS})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for the AutoMarketAPI MCP stdio bridge."""
    args = parse_args(argv)
    bridge = MCPStdioBridge(
        endpoint=args.endpoint,
        api_key=args.api_key,
        timeout=args.timeout,
    )
    try:
        return bridge.run()
    except (KeyboardInterrupt, BrokenPipeError):
        return 0


if __name__ == "__main__":
    sys.exit(main())
