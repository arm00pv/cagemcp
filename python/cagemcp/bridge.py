"""Zero-dependency ctypes bridge to native Blood `cagemcp.dll` / `libcagemcp.so` / `libcagemcp.dylib`."""

from __future__ import annotations

import ctypes
import os
import platform
from pathlib import Path
from typing import Optional


def _default_lib_candidates() -> list[Path]:
    sysname = platform.system().lower()
    if sysname == "windows":
        names = ["cagemcp.dll"]
    elif sysname == "darwin":
        names = ["libcagemcp.dylib", "cagemcp.dylib"]
    else:
        names = ["libcagemcp.so", "cagemcp.so"]

    here = Path(__file__).resolve()
    roots = [
        here.parents[2] / "dist",
        Path.cwd() / "dist",
    ]
    if sysname == "windows":
        local_app = os.environ.get("LOCALAPPDATA", "")
        if local_app:
            roots.append(Path(local_app) / "Programs" / "ZapD" / "bin")
            roots.append(Path(local_app) / "Programs" / "CageMCP" / "bin")

    env_override = os.environ.get("CAGEMCP_LIB_PATH")
    cands: list[Path] = []
    if env_override:
        cands.append(Path(env_override))
    for r in roots:
        for n in names:
            cands.append(r / n)
    return cands


class CageBridge:
    """In-process native Blood CageMCP FFI bridge (zero external dependencies)."""

    def __init__(self, lib_path: Optional[str | Path] = None) -> None:
        if lib_path is not None:
            resolved = Path(lib_path)
        else:
            resolved = next((p for p in _default_lib_candidates() if p.exists()), None)
            if resolved is None:
                raise FileNotFoundError(
                    "Could not locate cagemcp shared library. Build with "
                    "`blood build cagemcp --emit cdylib -o dist/cagemcp.dll` or set CAGEMCP_LIB_PATH."
                )
        self.lib_path = resolved
        self._lib = ctypes.CDLL(str(resolved))

        self._lib.cagemcp_version_abi.argtypes = []
        self._lib.cagemcp_version_abi.restype = ctypes.c_uint32

        self._lib.cagemcp_redact_secrets.argtypes = [
            ctypes.c_char_p,
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.c_size_t,
        ]
        self._lib.cagemcp_redact_secrets.restype = ctypes.c_uint64

        self._lib.cagemcp_path_is_jailed.argtypes = [
            ctypes.c_char_p,
            ctypes.c_size_t,
            ctypes.c_char_p,
            ctypes.c_size_t,
        ]
        self._lib.cagemcp_path_is_jailed.restype = ctypes.c_uint32

        self._lib.cagemcp_path_is_sensitive.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
        self._lib.cagemcp_path_is_sensitive.restype = ctypes.c_uint32

        self._lib.cagemcp_has_prompt_injection.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
        self._lib.cagemcp_has_prompt_injection.restype = ctypes.c_uint32

        self._lib.cagemcp_command_is_dangerous.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
        self._lib.cagemcp_command_is_dangerous.restype = ctypes.c_uint32

    def version_abi(self) -> int:
        return int(self._lib.cagemcp_version_abi())

    def redact_secrets(self, text: str) -> str:
        raw = text.encode("utf-8")
        cap = max(len(raw) * 2 + 256, 512)
        out_buf = ctypes.create_string_buffer(cap)
        n = int(self._lib.cagemcp_redact_secrets(raw, len(raw), ctypes.addressof(out_buf), cap))
        return out_buf.raw[:n].decode("utf-8", errors="replace")

    def path_is_jailed(self, root: str, candidate: str) -> bool:
        rb = root.encode("utf-8")
        cb = candidate.encode("utf-8")
        return int(self._lib.cagemcp_path_is_jailed(rb, len(rb), cb, len(cb))) == 1

    def path_is_sensitive(self, path: str) -> bool:
        pb = path.encode("utf-8")
        return int(self._lib.cagemcp_path_is_sensitive(pb, len(pb))) == 1

    def has_prompt_injection(self, text: str) -> bool:
        tb = text.encode("utf-8")
        return int(self._lib.cagemcp_has_prompt_injection(tb, len(tb))) == 1

    def command_is_dangerous(self, cmd: str) -> bool:
        cb = cmd.encode("utf-8")
        return int(self._lib.cagemcp_command_is_dangerous(cb, len(cb))) == 1


_DEFAULT_BRIDGE: Optional[CageBridge] = None


def _bridge() -> CageBridge:
    global _DEFAULT_BRIDGE
    if _DEFAULT_BRIDGE is None:
        _DEFAULT_BRIDGE = CageBridge()
    return _DEFAULT_BRIDGE


def version_abi() -> int:
    return _bridge().version_abi()


def redact_secrets(text: str) -> str:
    return _bridge().redact_secrets(text)


def path_is_jailed(root: str, candidate: str) -> bool:
    return _bridge().path_is_jailed(root, candidate)


def path_is_sensitive(path: str) -> bool:
    return _bridge().path_is_sensitive(path)


def has_prompt_injection(text: str) -> bool:
    return _bridge().has_prompt_injection(text)


def command_is_dangerous(cmd: str) -> bool:
    return _bridge().command_is_dangerous(cmd)
