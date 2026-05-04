from __future__ import annotations

import os
import time
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from mandate_sdk import MandateClient, MandatePermission

load_dotenv()

mcp = FastMCP("mandate")


def _get_client() -> MandateClient:
    return MandateClient.from_env()


def _normalize_auth(auth: Dict[str, Any]) -> Dict[str, Any]:
    normalized: Dict[str, Any] = {}
    for key, value in auth.items():
        if hasattr(value, "address"):
            normalized[key] = getattr(value, "address")
        else:
            normalized[key] = value
    return normalized


@mcp.tool()
def issue_agent(permissions: List[str], duration_seconds: int) -> Dict[str, Any]:
    """Authorize a new agent address and return its keypair plus tx data.
    
    Permissions can be: READ, WRITE, FINANCIAL, ADMIN.
    """
    client = _get_client()
    result = client.issue_agent(permissions=permissions, duration_seconds=duration_seconds)
    return {
        "agent_public_key": result.agent_public_key,
        "agent_secret": result.agent_secret,
        "tx_hash": result.tx.hash,
        "tx_status": str(result.tx.status),
    }


@mcp.tool()
def revoke_agent(agent_address: str) -> Dict[str, Any]:
    """Revoke an existing agent authorization by address."""
    client = _get_client()
    result = client.revoke_agent(agent_address)
    return {
        "tx_hash": result.hash,
        "tx_status": str(result.status),
    }


@mcp.tool()
def get_agent_auth(agent_address: str) -> Dict[str, Any]:
    """Fetch Will auth details for an agent address."""
    client = _get_client()
    auth = client.get_agent_auth(agent_address)
    if isinstance(auth, dict):
        return _normalize_auth(auth)
    return {"auth": auth}


@mcp.tool()
def check_agent_status(agent_address: str) -> Dict[str, Any]:
    """Quick check if an agent mandate is valid and its remaining life."""
    client = _get_client()
    try:
        auth = client.get_agent_auth(agent_address)
    except Exception:
        return {"valid": False, "reason": "Mandate not found or error"}

    if not isinstance(auth, dict):
        return {"valid": False, "reason": "Invalid mandate data"}

    expiry = auth.get("expiry", 0)
    now = int(time.time())
    
    valid = expiry > now
    remaining = max(0, expiry - now)
    
    # Parse permissions into human readable list
    perm_val = auth.get("permissions", 0)
    permissions = []
    for p in MandatePermission:
        if p.value > 0 and (perm_val & p.value) == p.value:
            permissions.append(p.name)

    return {
        "valid": valid,
        "remaining_seconds": remaining,
        "permissions": permissions,
        "human_owner": str(auth.get("human_owner", "Unknown"))
    }


if __name__ == "__main__":
    mcp.run()
