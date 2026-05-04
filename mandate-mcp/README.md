# Mandate MCP

Mandate MCP exposes the Mandate SDK as Model Context Protocol tools.
It uses stdio transport (market standard) and is compatible with Claude Code, Cursor, and Gemini CLI.

## Features

- `issue_agent`: create a new agent keypair and authorize it on Nexus
- `revoke_agent`: revoke an agent authorization
- `get_agent_auth`: read Will auth data

## Requirements

- Python 3.10+
- Mandate SDK installed (local)

## Install (local)

```bash
pip install -e ../mandate-sdk
pip install -e .
```

## Configuration

Copy the example env file:

```bash
cp .env.example .env
```

Environment variables (same as Mandate SDK):

- `MANDATE_RPC_URL`
- `MANDATE_RPC_URLS`
- `MANDATE_NETWORK_PASSPHRASE`
- `MANDATE_NEXUS_CONTRACT_ID`
- `MANDATE_WILL_CONTRACT_ID`
- `MANDATE_SIGNER_SECRET`
- `MANDATE_FEE_PAYER_SECRET` (optional)
- `MANDATE_PAYMASTER_URL` (optional)

## Run (stdio)

```bash
python -m mandate_mcp.server
```

## Example MCP config

```json
{
  "mcpServers": {
    "mandate": {
      "command": "python",
      "args": ["-m", "mandate_mcp.server"],
      "env": {
        "MANDATE_RPC_URL": "https://soroban-testnet.stellar.org",
        "MANDATE_NEXUS_CONTRACT_ID": "CCZNVMESTEQVEFJCKPQM6IM3Q2TQLUTBHQSNWKQQPEZXRBSWIZ5JE5RU",
        "MANDATE_WILL_CONTRACT_ID": "CB2WSMHPQ6SOTNSXGG26S2ND3DWTCNAVT7OFLBAS7HOT54ZVPVCOJELF",
        "MANDATE_SIGNER_SECRET": "S..."
      }
    }
  }
}
```
