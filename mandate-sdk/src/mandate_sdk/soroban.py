from typing import Any, List, Optional
import time
import httpx

from stellar_sdk import Keypair, SorobanServer, TransactionBuilder, xdr

try:
    from stellar_sdk import scval
except ImportError:  # pragma: no cover - safety net for older SDKs
    scval = None

from .errors import RpcError
from .types import TxResult, SimulationResult


def scval_address(address: str) -> Any:
    if scval is None:
        raise RpcError("stellar-sdk scval helpers are unavailable")
    return scval.to_address(address)


def scval_uint64(value: int) -> Any:
    if scval is None:
        raise RpcError("stellar-sdk scval helpers are unavailable")
    return scval.to_uint64(value)


def scval_to_native(value: Any) -> Any:
    if value is None:
        return None
    if scval is None:
        return value
    try:
        return scval.to_native(value)
    except AttributeError:
        return value


def scval_from_xdr(xdr_value: str) -> Any:
    if scval is None:
        raise RpcError("stellar-sdk scval helpers are unavailable")
    return xdr.SCVal.from_xdr(xdr_value)


class SorobanRpcClient:
    def __init__(
        self,
        rpc_url: str,
        rpc_urls: List[str],
        network_passphrase: str,
        base_fee: int,
        timeout_seconds: int,
        paymaster_url: Optional[str] = None,
        fee_payer_secret: Optional[str] = None,
    ) -> None:
        urls = rpc_urls or [rpc_url]
        self.servers = [SorobanServer(url) for url in urls]
        self.network_passphrase = network_passphrase
        self.base_fee = base_fee
        self.timeout_seconds = timeout_seconds
        self.paymaster_url = paymaster_url
        self.fee_payer_secret = fee_payer_secret
        self._http_client = httpx.Client(timeout=timeout_seconds)

    def invoke_contract(
        self,
        signer: Keypair,
        contract_id: str,
        function_name: str,
        args: List[Any],
    ) -> TxResult:
        tx = self._build_invoke_tx(signer.public_key, contract_id, function_name, args)
        prepared = self.servers[0].prepare_transaction(tx)
        prepared.sign(signer)

        return self._broadcast(prepared)

    def simulate_contract(
        self,
        source_public_key: str,
        contract_id: str,
        function_name: str,
        args: List[Any],
    ) -> SimulationResult:
        tx = self._build_invoke_tx(source_public_key, contract_id, function_name, args)
        prepared = self.servers[0].prepare_transaction(tx)
        sim = self.servers[0].simulate_transaction(prepared)
        result = self._get_field(sim, "result")
        return SimulationResult(result=result, raw=sim)

    def _build_invoke_tx(
        self,
        source_public_key: str,
        contract_id: str,
        function_name: str,
        args: List[Any],
    ) -> Any:
        account = self.servers[0].load_account(source_public_key)
        tx = (
            TransactionBuilder(
                source_account=account,
                network_passphrase=self.network_passphrase,
                base_fee=self.base_fee,
            )
            .append_invoke_contract_function_op(
                contract_id=contract_id,
                function_name=function_name,
                parameters=args,
            )
            .set_timeout(self.timeout_seconds)
            .build()
        )
        return tx

    def _broadcast(self, tx: Any) -> TxResult:
        tx_hash = self._get_tx_hash(tx)

        if self.paymaster_url:
            return self._broadcast_via_paymaster(tx, tx_hash)

        if self.fee_payer_secret:
            fee_payer = Keypair.from_secret(self.fee_payer_secret)
            tx.sign(fee_payer)

        results = []
        for server in self.servers:
            try:
                results.append(server.send_transaction(tx))
            except Exception as exc:
                results.append(exc)

        accepted = [res for res in results if self._get_status(res) != "ERROR"]
        if not accepted:
            error_msg = f"All servers failed to accept the transaction. Errors: {[str(r) for r in results]}"
            raise RpcError(error_msg)

        actual_hash = self._get_hash(accepted[0]) or tx_hash
        return self._wait_for_tx(actual_hash)

    def _broadcast_via_paymaster(self, tx: Any, fallback_hash: Optional[str]) -> TxResult:
        try:
            response = self._http_client.post(
                self.paymaster_url,
                json={"xdr": tx.to_xdr()},
            )
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as exc:
            raise RpcError(f"Paymaster failed: {exc}") from exc
        except ValueError as exc:
            raise RpcError(f"Paymaster returned invalid JSON: {response.text}") from exc

        actual_hash = data.get("hash") or data.get("txHash") or fallback_hash
        if not actual_hash:
            raise RpcError(f"Paymaster response missing hash: {data}")
        return self._wait_for_tx(actual_hash)

    def _wait_for_tx(self, tx_hash: str) -> TxResult:
        status = "PENDING"
        latest_ledger = None
        error_result = None
        result = None
        start = time.time()
        attempt = 0

        while status in ("PENDING", "NOT_FOUND"):
            if time.time() - start > self.timeout_seconds:
                raise RpcError(f"Timed out waiting for tx {tx_hash} after {attempt} attempts")
            
            # Exponential backoff: 1s, 2s, 4s, up to 10s
            wait_time = min(10, (2 ** attempt))
            time.sleep(wait_time)
            attempt += 1

            try:
                response = self.servers[0].get_transaction(tx_hash)
                status = self._get_status(response)
                latest_ledger = self._get_field(response, "latest_ledger", "latestLedger")
                error_result = self._get_field(response, "error_result", "errorResult")
                result = self._get_field(response, "result")
            except Exception as exc:
                # Log or handle transient RPC errors during wait
                if time.time() - start > self.timeout_seconds:
                    raise RpcError(f"RPC error while waiting for tx {tx_hash}: {exc}") from exc
                continue

        return TxResult(
            hash=tx_hash,
            status=status,
            result=result,
            error_result=error_result,
            latest_ledger=latest_ledger,
        )

    def _get_status(self, response: Any) -> Optional[str]:
        if isinstance(response, Exception):
            return None
        return self._get_field(response, "status")

    def _get_hash(self, response: Any) -> Optional[str]:
        if isinstance(response, Exception):
            return None
        return self._get_field(response, "hash")

    def _get_tx_hash(self, tx: Any) -> Optional[str]:
        try:
            return tx.hash().hex()
        except Exception:
            return None

    def _get_field(self, response: Any, *names: str) -> Any:
        for name in names:
            if hasattr(response, name):
                value = getattr(response, name)
                if value is not None:
                    return value
            if isinstance(response, dict) and name in response:
                return response.get(name)
        return None

    def _get_status(self, response: Any) -> Optional[str]:
        if isinstance(response, Exception):
            return None
        return self._get_field(response, "status")

    def _get_hash(self, response: Any) -> Optional[str]:
        if isinstance(response, Exception):
            return None
        return self._get_field(response, "hash")

    def _get_tx_hash(self, tx: Any) -> Optional[str]:
        try:
            return tx.hash().hex()
        except Exception:
            return None

    def _get_field(self, response: Any, *names: str) -> Any:
        for name in names:
            if hasattr(response, name):
                value = getattr(response, name)
                if value is not None:
                    return value
            if isinstance(response, dict) and name in response:
                return response.get(name)
        return None
