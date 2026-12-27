"""CageMCP Python SDK — zero-dependency native Blood ctypes bridge + HTTP firewall client."""

from .bridge import (
    CageBridge,
    command_is_dangerous,
    has_prompt_injection,
    path_is_jailed,
    path_is_sensitive,
    redact_secrets,
    version_abi,
)
from .client import CageClient

__all__ = [
    "CageBridge",
    "CageClient",
    "command_is_dangerous",
    "has_prompt_injection",
    "path_is_jailed",
    "path_is_sensitive",
    "redact_secrets",
    "version_abi",
]
__version__ = "0.2.0"
