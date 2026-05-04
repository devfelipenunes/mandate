from typing import List, Optional, Union

from stellar_sdk import Keypair

from .config import MandateConfig
from .constants import ENV_SIGNER_SECRET
from .errors import ConfigError
from .soroban import (
    SorobanRpcClient,
    scval_address,
    scval_uint64,
    scval_to_native,
    scval_from_xdr,
)
from .types import AgentRegistration, MandatePermission, TxResult


class MandateClient:
    def __init__(self, config: MandateConfig, signer: Keypair) -> None:
        self.config = config
        self.signer = signer
        self.rpc = SorobanRpcClient(
            rpc_url=config.rpc_url,
            rpc_urls=config.rpc_urls,
            network_passphrase=config.network_passphrase,
            base_fee=config.base_fee,
            timeout_seconds=config.timeout_seconds,
            paymaster_url=config.paymaster_url,
            fee_payer_secret=config.fee_payer_secret,
        )

    @classmethod
    def from_secret(cls, secret: str, config: Optional[MandateConfig] = None) -> "MandateClient":
        if not secret:
            raise ConfigError("Signer secret is required")
        cfg = config or MandateConfig.from_env()
        signer = Keypair.from_secret(secret)
        return cls(cfg, signer)

    @classmethod
    def from_env(cls) -> "MandateClient":
        config = MandateConfig.from_env()
        secret = __import__("os").getenv(ENV_SIGNER_SECRET)
        if not secret:
            raise ConfigError(f"Missing {ENV_SIGNER_SECRET}")
        return cls.from_secret(secret, config)

    @staticmethod
    def generate_agent_keypair() -> Keypair:
        return Keypair.random()

    def issue_agent(self, permissions: Union[int, MandatePermission, List[str]], duration_seconds: int) -> AgentRegistration:
        agent_keypair = self.generate_agent_keypair()
        tx = self.authorize_agent(agent_keypair.public_key, permissions, duration_seconds)
        return AgentRegistration(
            agent_public_key=agent_keypair.public_key,
            agent_secret=agent_keypair.secret,
            tx=tx,
        )

    def authorize_agent(self, agent_address: str, permissions: Union[int, MandatePermission, List[str]], duration_seconds: int) -> TxResult:
        perm_val = 0
        if isinstance(permissions, list):
            perm_val = MandatePermission.from_strings(permissions).value
        elif isinstance(permissions, MandatePermission):
            perm_val = permissions.value
        else:
            perm_val = int(permissions)

        args = [
            scval_address(self.signer.public_key),
            scval_address(agent_address),
            scval_uint64(perm_val),
            scval_uint64(duration_seconds),
        ]
        return self.rpc.invoke_contract(
            signer=self.signer,
            contract_id=self.config.nexus_contract_id,
            function_name="authorize_will",
            args=args,
        )

    def revoke_agent(self, agent_address: str) -> TxResult:
        args = [
            scval_address(self.signer.public_key),
            scval_address(agent_address),
        ]
        return self.rpc.invoke_contract(
            signer=self.signer,
            contract_id=self.config.nexus_contract_id,
            function_name="revoke_will",
            args=args,
        )

    def get_agent_auth(self, agent_address: str) -> object:
        if not self.config.will_contract_id:
            raise ConfigError("MANDATE_WILL_CONTRACT_ID is required for get_agent_auth")
        sim = self.rpc.simulate_contract(
            source_public_key=self.signer.public_key,
            contract_id=self.config.will_contract_id,
            function_name="get_auth",
            args=[scval_address(agent_address)],
        )
        result = sim.result
        if result is None and hasattr(sim.raw, "results") and sim.raw.results:
            xdr_value = sim.raw.results[0].xdr
            result = scval_from_xdr(xdr_value)
        return scval_to_native(result)
