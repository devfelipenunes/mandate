import os
import unittest

from mandate_sdk.config import MandateConfig
from mandate_sdk.constants import (
    DEFAULT_NETWORK_PASSPHRASE,
    DEFAULT_NEXUS_CONTRACT_ID,
    DEFAULT_RPC_URL,
    DEFAULT_RPC_URLS,
    ENV_NETWORK_PASSPHRASE,
    ENV_NEXUS_CONTRACT_ID,
    ENV_RPC_URL,
    ENV_RPC_URLS,
    FALLBACK_NEXUS_ENV,
)


class TestMandateConfig(unittest.TestCase):
    def setUp(self) -> None:
        self._env_backup = os.environ.copy()

    def tearDown(self) -> None:
        os.environ.clear()
        os.environ.update(self._env_backup)

    def test_defaults(self) -> None:
        os.environ.pop(ENV_RPC_URL, None)
        os.environ.pop(ENV_RPC_URLS, None)
        os.environ.pop(ENV_NETWORK_PASSPHRASE, None)
        os.environ.pop(ENV_NEXUS_CONTRACT_ID, None)
        os.environ.pop(FALLBACK_NEXUS_ENV, None)

        config = MandateConfig.from_env()

        self.assertEqual(config.rpc_url, DEFAULT_RPC_URL)
        self.assertEqual(config.rpc_urls, DEFAULT_RPC_URLS)
        self.assertEqual(config.network_passphrase, DEFAULT_NETWORK_PASSPHRASE)
        self.assertEqual(config.nexus_contract_id, DEFAULT_NEXUS_CONTRACT_ID)

    def test_fallback_nexus_env(self) -> None:
        os.environ.pop(ENV_NEXUS_CONTRACT_ID, None)
        os.environ[FALLBACK_NEXUS_ENV] = "CFAKEFALLBACKID"

        config = MandateConfig.from_env()

        self.assertEqual(config.nexus_contract_id, "CFAKEFALLBACKID")

    def test_rpc_urls_override(self) -> None:
        os.environ[ENV_RPC_URLS] = "https://rpc-a, https://rpc-b"

        config = MandateConfig.from_env()

        self.assertEqual(config.rpc_urls, ["https://rpc-a", "https://rpc-b"])
