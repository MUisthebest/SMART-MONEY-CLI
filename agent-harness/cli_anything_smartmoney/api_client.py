import requests
import os
import json
import time
from datetime import datetime

BASE_URL = "https://smart-expense-management-system-api-1.onrender.com/api/v1"
TOKEN_FILE = os.path.expanduser("~/.smartmoney_token")


def save_token(token):
    with open(TOKEN_FILE, "w") as f:
        json.dump({"token": token}, f)


def load_token():
    if not os.path.exists(TOKEN_FILE):
        return None
    with open(TOKEN_FILE) as f:
        return json.load(f).get("token")


class SmartMoneyClient:
    def __init__(self):
        self.token = load_token()

    def _require_auth(self):
        if not self.token:
            raise Exception("Not authenticated. Please login first.")

    def _headers(self):
        self._require_auth()
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    def _request_with_retry(self, method, url, **kwargs):
        for i in range(3):
            try:
                return requests.request(method, url, timeout=30, **kwargs)
            except requests.exceptions.Timeout:
                if i < 2:
                    time.sleep(2)
                else:
                    raise Exception("Request timeout")
            except requests.exceptions.ConnectionError:
                raise Exception("Cannot connect to server")

    def login(self, email, password):
        res = self._request_with_retry(
            "POST",
            f"{BASE_URL}/auth/login",
            json={
                "email": email,
                "password": password
            }
        )

        if res.status_code != 200:
            raise Exception(f"Login failed: {res.status_code} {res.text}")

        data = res.json()
        token = data["data"]["accessToken"]

        self.token = token
        save_token(token)

        return {"message": "Login successful"}

    def create_transaction(self, amount, category, type_, description="", date=None):
        if not date:
            date = datetime.now().strftime("%d/%m/%Y %H:%M")

        res = self._request_with_retry(
            "POST",
            f"{BASE_URL}/transactions",
            json={
                "amount": amount,
                "category": category,
                "type": type_,
                "description": description,
                "date": date
            },
            headers=self._headers()
        )

        if res.status_code != 200:
            raise Exception(f"Create failed: {res.status_code} {res.text}")

        return res.json()

    def get_transactions(self):
        res = self._request_with_retry(
            "GET",
            f"{BASE_URL}/transactions",
            headers=self._headers()
        )

        if res.status_code != 200:
            raise Exception(f"Get failed: {res.status_code} {res.text}")

        return res.json()