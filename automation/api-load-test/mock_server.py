#!/usr/bin/env python3
"""A dependency-free mock game API for QA automation and load-test demos."""

from __future__ import annotations

import argparse
import json
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Tuple


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


class GameService:
    """In-memory service with idempotent settlement and reward operations."""

    def __init__(self, initial_stamina: int = 100, initial_coins: int = 1000) -> None:
        self._lock = threading.Lock()
        self.token = "demo-token"
        self.stamina = initial_stamina
        self.coins = initial_coins
        self.inventory: Dict[str, int] = {}
        self.settlement_ledger: Dict[str, Dict[str, Any]] = {}
        self.reward_request_ledger: Dict[str, Dict[str, Any]] = {}
        self.claimed_rewards = set()

    def login(self, username: str, password: str) -> Dict[str, Any]:
        if not username or not password:
            raise ApiError(HTTPStatus.BAD_REQUEST, "INVALID_CREDENTIALS", "username and password are required")
        return {"token": self.token, "userId": "qa-demo-user", "expiresIn": 3600}

    def authorize(self, token: str) -> None:
        if token != self.token:
            raise ApiError(HTTPStatus.UNAUTHORIZED, "UNAUTHORIZED", "invalid bearer token")

    def wallet(self, token: str) -> Dict[str, Any]:
        self.authorize(token)
        with self._lock:
            return {"stamina": self.stamina, "coins": self.coins, "inventory": dict(self.inventory)}

    def settle_level(self, token: str, request_id: str, stamina_cost: int, coin_reward: int) -> Dict[str, Any]:
        self.authorize(token)
        if not request_id:
            raise ApiError(HTTPStatus.BAD_REQUEST, "MISSING_REQUEST_ID", "requestId is required")
        if stamina_cost <= 0 or coin_reward < 0:
            raise ApiError(HTTPStatus.BAD_REQUEST, "INVALID_ARGUMENT", "invalid cost or reward")
        with self._lock:
            if request_id in self.settlement_ledger:
                result = dict(self.settlement_ledger[request_id])
                result["duplicate"] = True
                return result
            if self.stamina < stamina_cost:
                raise ApiError(HTTPStatus.CONFLICT, "INSUFFICIENT_STAMINA", "not enough stamina")
            self.stamina -= stamina_cost
            self.coins += coin_reward
            result = {
                "requestId": request_id,
                "status": "settled",
                "stamina": self.stamina,
                "coins": self.coins,
                "duplicate": False,
            }
            self.settlement_ledger[request_id] = dict(result)
            return result

    def claim_reward(self, token: str, request_id: str, reward_id: str, item_id: str, amount: int) -> Dict[str, Any]:
        self.authorize(token)
        if not all([request_id, reward_id, item_id]) or amount <= 0:
            raise ApiError(HTTPStatus.BAD_REQUEST, "INVALID_ARGUMENT", "requestId, rewardId, itemId and positive amount are required")
        with self._lock:
            if request_id in self.reward_request_ledger:
                result = dict(self.reward_request_ledger[request_id])
                result["duplicate"] = True
                return result
            if reward_id in self.claimed_rewards:
                result = {
                    "requestId": request_id,
                    "rewardId": reward_id,
                    "status": "already_claimed",
                    "itemId": item_id,
                    "amount": self.inventory.get(item_id, 0),
                    "duplicate": True,
                }
                self.reward_request_ledger[request_id] = dict(result)
                return result
            self.claimed_rewards.add(reward_id)
            self.inventory[item_id] = self.inventory.get(item_id, 0) + amount
            result = {
                "requestId": request_id,
                "rewardId": reward_id,
                "status": "claimed",
                "itemId": item_id,
                "amount": self.inventory[item_id],
                "duplicate": False,
            }
            self.reward_request_ledger[request_id] = dict(result)
            return result


class LoadTestHTTPServer(ThreadingHTTPServer):
    """Threaded local server tuned for short concurrent CI smoke runs."""

    request_queue_size = 128
    daemon_threads = True


def _bearer(headers: Any) -> str:
    value = headers.get("Authorization", "")
    return value[7:] if value.startswith("Bearer ") else ""


def make_handler(service: GameService):
    class Handler(BaseHTTPRequestHandler):
        server_version = "GameQaMock/1.0"

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _json_body(self) -> Dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            if length == 0:
                return {}
            try:
                return json.loads(self.rfile.read(length).decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise ApiError(HTTPStatus.BAD_REQUEST, "INVALID_JSON", "request body must be valid JSON") from exc

        def _send(self, status: int, payload: Dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _dispatch(self) -> Tuple[int, Dict[str, Any]]:
            if self.command == "GET" and self.path == "/health":
                return HTTPStatus.OK, {"status": "ok"}
            if self.command == "POST" and self.path == "/api/v1/login":
                body = self._json_body()
                return HTTPStatus.OK, service.login(str(body.get("username", "")), str(body.get("password", "")))
            token = _bearer(self.headers)
            if self.command == "GET" and self.path == "/api/v1/wallet":
                return HTTPStatus.OK, service.wallet(token)
            if self.command == "POST" and self.path == "/api/v1/levels/settle":
                body = self._json_body()
                return HTTPStatus.OK, service.settle_level(token, str(body.get("requestId", "")), int(body.get("staminaCost", 0)), int(body.get("coinReward", 0)))
            if self.command == "POST" and self.path == "/api/v1/rewards/claim":
                body = self._json_body()
                return HTTPStatus.OK, service.claim_reward(token, str(body.get("requestId", "")), str(body.get("rewardId", "")), str(body.get("itemId", "")), int(body.get("amount", 0)))
            raise ApiError(HTTPStatus.NOT_FOUND, "NOT_FOUND", "route not found")

        def do_GET(self) -> None:  # noqa: N802
            try:
                status, payload = self._dispatch()
            except ApiError as exc:
                status, payload = exc.status, {"error": {"code": exc.code, "message": exc.message}}
            self._send(status, payload)

        def do_POST(self) -> None:  # noqa: N802
            self.do_GET()

    return Handler


def create_server(host: str = "127.0.0.1", port: int = 8000, service: GameService | None = None) -> ThreadingHTTPServer:
    # Keep enough synthetic balance for a short local load test while direct
    # unit tests retain the smaller defaults and can exercise insufficient funds.
    service = service or GameService(initial_stamina=1_000_000, initial_coins=1_000_000)
    return LoadTestHTTPServer((host, port), make_handler(service))


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local game QA mock API")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = create_server(args.host, args.port)
    print(f"Mock API listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

