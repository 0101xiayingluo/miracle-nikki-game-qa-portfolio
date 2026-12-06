import importlib.util
import json
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[1] / "mock_server.py"
SPEC = importlib.util.spec_from_file_location("mock_server", MODULE_PATH)
mock_server = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(mock_server)


class GameServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = mock_server.GameService()
        self.token = self.service.login("qa", "demo")["token"]

    def test_level_settlement_is_idempotent(self):
        first = self.service.settle_level(self.token, "req-1", 10, 20)
        second = self.service.settle_level(self.token, "req-1", 10, 20)
        self.assertFalse(first["duplicate"])
        self.assertTrue(second["duplicate"])
        self.assertEqual(90, self.service.stamina)
        self.assertEqual(1020, self.service.coins)

    def test_reward_is_granted_once_across_different_request_ids(self):
        first = self.service.claim_reward(self.token, "claim-1", "reward-1", "diamond", 5)
        second = self.service.claim_reward(self.token, "claim-2", "reward-1", "diamond", 5)
        self.assertEqual("claimed", first["status"])
        self.assertEqual("already_claimed", second["status"])
        self.assertEqual(5, self.service.inventory["diamond"])

    def test_insufficient_stamina_does_not_mutate_wallet(self):
        with self.assertRaises(mock_server.ApiError):
            self.service.settle_level(self.token, "req-2", 101, 100)
        self.assertEqual(100, self.service.stamina)
        self.assertEqual(1000, self.service.coins)


class HttpContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = mock_server.create_server(port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, method, path, payload=None, token=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method, data=data)
        request.add_header("Content-Type", "application/json")
        if token:
            request.add_header("Authorization", f"Bearer {token}")
        try:
            with urllib.request.urlopen(request, timeout=2) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read().decode("utf-8"))

    def test_health_contract(self):
        status, body = self.request("GET", "/health")
        self.assertEqual(200, status)
        self.assertEqual("ok", body["status"])

    def test_login_and_wallet_contract(self):
        status, login = self.request("POST", "/api/v1/login", {"username": "qa", "password": "demo"})
        self.assertEqual(200, status)
        status, wallet = self.request("GET", "/api/v1/wallet", token=login["token"])
        self.assertEqual(200, status)
        self.assertIn("inventory", wallet)

    def test_unauthorized_wallet_is_rejected(self):
        status, body = self.request("GET", "/api/v1/wallet")
        self.assertEqual(401, status)
        self.assertEqual("UNAUTHORIZED", body["error"]["code"])


if __name__ == "__main__":
    unittest.main()

