# Mandate SDK (Python)

Mandate SDK is the Python client for issuing and managing agent mandates on Stellar (Soroban).
It targets testnet by default and focuses on the Will authorization flow used to register agent addresses.

## Features

- Issue mandates (authorize agent addresses) on the Nexus (Registry)
- Revoke mandates by agent address
- Optional read access to Will contract auth data
- Testnet-first defaults with configurable RPC and contract IDs

## Requirements

- Python 3.10+
- Soroban RPC access (default: Stellar testnet)

## Install (local)

```bash
pip install -e .
```

## Configuration

Copy the example env file and fill values as needed:

```bash
cp .env.example .env
```

Environment variables:

- `MANDATE_RPC_URL` (default: testnet RPC)
- `MANDATE_RPC_URLS` (comma-separated RPC pool, optional)
- `MANDATE_NETWORK_PASSPHRASE` (default: testnet passphrase)
- `MANDATE_NEXUS_CONTRACT_ID` (defaults to a known testnet ID)
- `MANDATE_WILL_CONTRACT_ID` (optional, for read calls)
- `MANDATE_SIGNER_SECRET` (required for write operations)
- `MANDATE_FEE_PAYER_SECRET` (optional, for local fee sponsorship)
- `MANDATE_PAYMASTER_URL` (optional, for paymaster broadcast)

## Quick Start

```python
from mandate_sdk import MandateClient, MandatePermissions

client = MandateClient.from_env()

result = client.issue_agent(
    permissions=MandatePermissions.READ | MandatePermissions.WRITE,
    duration_seconds=3600,
)

print("Agent public key:", result.agent_public_key)
print("Agent secret key:", result.agent_secret)
print("Tx status:", result.tx.status)
```

## Revoke an Agent

```python
from mandate_sdk import MandateClient

client = MandateClient.from_env()
client.revoke_agent("GA...AGENT_ADDRESS")
```

## Notes

- This SDK assumes the Nexus contract exposes `authorize_will` and `revoke_will`.
- Use the contracts repo scripts to deploy and capture contract IDs if needed.

## Tests

```bash
python -m unittest discover -s tests
```
