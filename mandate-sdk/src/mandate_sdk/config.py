from dataclasses import dataclass
from typing import List, Optional
import os

from .constants import (
    DEFAULT_RPC_URL,
    DEFAULT_RPC_URLS,
    DEFAULT_NETWORK_PASSPHRASE,
    DEFAULT_NEXUS_CONTRACT_ID,
    ENV_RPC_URL,
    ENV_RPC_URLS,
    ENV_NETWORK_PASSPHRASE,
    ENV_NEXUS_CONTRACT_ID,
    ENV_WILL_CONTRACT_ID,
    ENV_FEE_PAYER_SECRET,
    ENV_PAYMASTER_URL,
    ENV_BASE_FEE,
    ENV_TIMEOUT_SECONDS,
    FALLBACK_NEXUS_ENV,
)


@dataclass(frozen=True)
class MandateConfig:
    rpc_url: str
    rpc_urls: List[str]
    network_passphrase: str
    nexus_contract_id: str
    will_contract_id: Optional[str] = None
    paymaster_url: Optional[str] = None
    fee_payer_secret: Optional[str] = None
    base_fee: int = 100000
    timeout_seconds: int = 30

    @classmethod
    def from_env(cls) -> "MandateConfig":
        rpc_url = os.getenv(ENV_RPC_URL, DEFAULT_RPC_URL)
        rpc_urls_raw = os.getenv(ENV_RPC_URLS)
        if rpc_urls_raw:
            rpc_urls = [value.strip() for value in rpc_urls_raw.split(",") if value.strip()]
        else:
            rpc_urls = list(DEFAULT_RPC_URLS)
        network_passphrase = os.getenv(ENV_NETWORK_PASSPHRASE, DEFAULT_NETWORK_PASSPHRASE)
        nexus_contract_id = (
            os.getenv(ENV_NEXUS_CONTRACT_ID)
            or os.getenv(FALLBACK_NEXUS_ENV)
            or DEFAULT_NEXUS_CONTRACT_ID
        )
        will_contract_id = os.getenv(ENV_WILL_CONTRACT_ID) or None
        paymaster_url = os.getenv(ENV_PAYMASTER_URL) or None
        fee_payer_secret = os.getenv(ENV_FEE_PAYER_SECRET) or None
        base_fee = int(os.getenv(ENV_BASE_FEE, "100000"))
        timeout_seconds = int(os.getenv(ENV_TIMEOUT_SECONDS, "30"))
        return cls(
            rpc_url=rpc_url,
            rpc_urls=rpc_urls or [rpc_url],
            network_passphrase=network_passphrase,
            nexus_contract_id=nexus_contract_id,
            will_contract_id=will_contract_id,
            paymaster_url=paymaster_url,
            fee_payer_secret=fee_payer_secret,
            base_fee=base_fee,
            timeout_seconds=timeout_seconds,
        )
