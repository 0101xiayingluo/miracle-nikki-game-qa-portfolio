"""Locust workload for the local mock API. It never targets a real game service."""

import uuid

from locust import HttpUser, between, task


class GameQaUser(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(0.2, 1.2)

    def on_start(self):
        response = self.client.post("/api/v1/login", json={"username": "qa-user", "password": "demo"})
        response.raise_for_status()
        self.headers = {"Authorization": f"Bearer {response.json()['token']}"}

    @task(5)
    def query_wallet(self):
        with self.client.get("/api/v1/wallet", headers=self.headers, catch_response=True, name="GET /wallet") as response:
            if response.status_code != 200 or "stamina" not in response.json():
                response.failure("wallet contract mismatch")

    @task(3)
    def settle_level_idempotently(self):
        request_id = str(uuid.uuid4())
        payload = {"requestId": request_id, "staminaCost": 1, "coinReward": 2}
        first = self.client.post("/api/v1/levels/settle", headers=self.headers, json=payload, name="POST /levels/settle")
        if first.status_code == 200:
            with self.client.post("/api/v1/levels/settle", headers=self.headers, json=payload, catch_response=True, name="POST /levels/settle duplicate") as duplicate:
                if duplicate.status_code != 200 or duplicate.json().get("duplicate") is not True:
                    duplicate.failure("duplicate settlement was not idempotent")

    @task(2)
    def claim_reward_idempotently(self):
        reward_id = f"reward-{uuid.uuid4()}"
        payload = {"requestId": str(uuid.uuid4()), "rewardId": reward_id, "itemId": "diamond", "amount": 1}
        first = self.client.post("/api/v1/rewards/claim", headers=self.headers, json=payload, name="POST /rewards/claim")
        if first.status_code == 200:
            payload["requestId"] = str(uuid.uuid4())
            with self.client.post("/api/v1/rewards/claim", headers=self.headers, json=payload, catch_response=True, name="POST /rewards/claim duplicate") as duplicate:
                if duplicate.status_code != 200 or duplicate.json().get("status") != "already_claimed":
                    duplicate.failure("reward was granted more than once")

