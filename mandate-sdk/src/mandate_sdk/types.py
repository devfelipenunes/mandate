from dataclasses import dataclass
from enum import IntFlag, auto
from typing import Any, List, Optional, Union


class MandatePermission(IntFlag):
    NONE = 0
    READ = 1
    WRITE = 2
    FINANCIAL = 4
    ADMIN = 8

    @classmethod
    def from_strings(cls, permissions: List[str]) -> "MandatePermission":
        result = cls.NONE
        for p in permissions:
            try:
                result |= cls[p.upper()]
            except KeyError:
                continue
        return result


@dataclass(frozen=True)
class TxResult:
    hash: str
    status: str
    result: Optional[Any] = None
    error_result: Optional[Any] = None
    latest_ledger: Optional[int] = None


@dataclass(frozen=True)
class SimulationResult:
    result: Optional[Any]
    raw: Any


@dataclass(frozen=True)
class AgentRegistration:
    agent_public_key: str
    agent_secret: str
    tx: TxResult
