import unittest
from unittest.mock import MagicMock, patch
from mandate_sdk.types import MandatePermission
from mandate_sdk.soroban import SorobanRpcClient
from mandate_sdk.errors import RpcError

class TestMandateLogic(unittest.TestCase):
    def test_permission_parsing(self):
        # Test string to flag conversion
        p = MandatePermission.from_strings(["read", "financial"])
        self.assertEqual(p, MandatePermission.READ | MandatePermission.FINANCIAL)
        self.assertEqual(p.value, 5)

        # Test case insensitivity
        p2 = MandatePermission.from_strings(["WRITE", "admin"])
        self.assertEqual(p2, MandatePermission.WRITE | MandatePermission.ADMIN)
        self.assertEqual(p2.value, 10)

    @patch("mandate_sdk.soroban.SorobanServer")
    @patch("httpx.Client")
    def test_backoff_logic(self, mock_httpx_class, mock_soroban_server_class):
        # Setup mock server instance
        mock_server_instance = MagicMock()
        mock_soroban_server_class.return_value = mock_server_instance
        
        # Setup mock responses for get_transaction
        mock_server_instance.get_transaction.side_effect = [
            MagicMock(status="PENDING"),
            MagicMock(status="PENDING"),
            MagicMock(status="SUCCESS", result="fake_result", latest_ledger=100)
        ]

        client = SorobanRpcClient(
            rpc_url="http://fake",
            rpc_urls=[],
            network_passphrase="fake",
            base_fee=100,
            timeout_seconds=30
        )

        # Ensure we are using the mock server
        self.assertEqual(client.servers[0], mock_server_instance)

        # We need to patch time.sleep to avoid waiting during tests
        with patch("time.sleep", return_value=None):
            result = client._wait_for_tx("fake_hash")
            
        self.assertEqual(result.status, "SUCCESS")
        self.assertEqual(mock_server_instance.get_transaction.call_count, 3)

    def test_permission_contains(self):
        p = MandatePermission.READ | MandatePermission.WRITE
        self.assertTrue(MandatePermission.READ in p)
        self.assertTrue(MandatePermission.WRITE in p)
        self.assertFalse(MandatePermission.FINANCIAL in p)

if __name__ == "__main__":
    unittest.main()
