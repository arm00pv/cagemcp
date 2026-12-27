"""Zero-dependency HTTP client for a live `cagemcp serve` Capability Firewall."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Dict, Optional


class CageClient:
    """Thin stdlib-only HTTP/1.1 client for CageMCP (`/v1/check_call`, `/v1/redact`, `/v1/mcp`, `/audit`)."""

    def __init__(self, base_url: str = "http://127.0.0.1:8793", timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _req(self, method: str, path: str, payload: Optional[Dict[str, Any]] = None) -> tuple[int, Dict[str, Any]]:
        url = f"{self.base_url}{path}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Connection": "close"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(body) if body else {"error": str(exc)}
            except json.JSONDecodeError:
                parsed = {"error": body or str(exc)}
            return exc.code, parsed

    def health(self) -> Dict[str, Any]:
        _, data = self._req("GET", "/health")
        return data

    def stats(self) -> Dict[str, Any]:
        _, data = self._req("GET", "/stats")
        return data

    def audit(self) -> Dict[str, Any]:
        _, data = self._req("GET", "/audit")
        return data

    def verify_audit(self) -> Dict[str, Any]:
        _, data = self._req("GET", "/v1/verify_audit")
        return data

    def redact(self, text: str) -> Dict[str, Any]:
        _, data = self._req("POST", "/v1/redact", {"text": text})
        return data

    def check_call(self, tool: str, arguments: Optional[Dict[str, Any]] = None) -> tuple[bool, Dict[str, Any]]:
        status, data = self._req("POST", "/v1/check_call", {"tool": tool, "arguments": arguments or {}})
        return status == 200 and data.get("verdict") == "ALLOW", data

    def mcp_call(self, tool: str, arguments: Optional[Dict[str, Any]] = None, rpc_id: int = 1) -> Dict[str, Any]:
        _, data = self._req(
            "POST",
            "/v1/mcp",
            {
                "jsonrpc": "2.0",
                "id": rpc_id,
                "method": "tools/call",
                "params": {"name": tool, "arguments": arguments or {}},
            },
        )
        return data
