import os
import unittest

from mandate_sdk.client import MandateClient
from mandate_sdk.constants import ENV_SIGNER_SECRET
from mandate_sdk.errors import ConfigError


class TestMandateClient(unittest.TestCase):
    def setUp(self) -> None:
        self._env_backup = os.environ.copy()

    def tearDown(self) -> None:
        os.environ.clear()
        os.environ.update(self._env_backup)

    def test_from_env_requires_secret(self) -> None:
        os.environ.pop(ENV_SIGNER_SECRET, None)
        with self.assertRaises(ConfigError):
            MandateClient.from_env()

    def test_generate_agent_keypair(self) -> None:
        keypair = MandateClient.generate_agent_keypair()
        self.assertTrue(keypair.public_key.startswith("G"))
        self.assertTrue(keypair.secret.startswith("S"))
