# cli_anything_smartmoney/api_client.py

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import requests
from datetime import datetime
import pytz

tz = pytz.timezone("Asia/Ho_Chi_Minh")
now = datetime.now(tz).strftime("%d/%m/%Y %H:%M")

class SmartMoneyAPI:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.token: str | None = None

    # =========================
    # INTERNAL
    # =========================

    def _headers(self) -> dict[str, str]:
        headers = {}

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        return headers

    def set_token(self, token: str):
        self.token = token

    # =========================
    # AUTH
    # =========================

    def register(
        self,
        fullname: str,
        email: str,
        password: str,
        avatar_path: str | None = None,
    ):
        url = f"{self.base_url}/api/v1/auth/register"

        data = {
            "fullname": fullname,
            "email": email,
            "password": password,
        }

        files = {}

        if avatar_path:
            files["avatar"] = open(avatar_path, "rb")

        response = requests.post(
            url,
            data=data,
            files=files if files else None,
        )

        return response.json()

    def verify_email(self, email: str, otp: str):
        url = f"{self.base_url}/api/v1/auth/verify-email"

        response = requests.post(
            url,
            json={
                "email": email,
                "otp": otp,
            },
        )

        return response.json()

    def login(self, email: str, password: str):
        url = f"{self.base_url}/api/v1/auth/login"

        response = requests.post(
            url,
            json={
                "email": email,
                "password": password,
            },
        )

        data = response.json()

        if data.get("success"):
            token = data["data"]["accessToken"]
            self.token = token

        return data

    def google_login(self, id_token: str):
        url = f"{self.base_url}/api/v1/auth/login/google"

        response = requests.post(
            url,
            json={
                "idToken": id_token,
            },
        )

        data = response.json()

        if data.get("success"):
            self.token = data["data"]["accessToken"]

        return data

    def refresh_token(self, refresh_token: str):
        url = f"{self.base_url}/api/v1/auth/refresh-token"

        response = requests.post(
            url,
            json={
                "refreshToken": refresh_token,
            },
        )

        return response.json()

    def me(self):
        url = f"{self.base_url}/api/v1/auth/me"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()

    def logout(self):
        url = f"{self.base_url}/api/v1/auth/logout"

        response = requests.post(
            url,
            headers=self._headers(),
        )

        return response.json()

    # =========================
    # USER
    # =========================

    def update_profile(
        self,
        fullname: str | None = None,
        phone: str | None = None,
        avatar_path: str | None = None,
    ):
        url = f"{self.base_url}/api/v1/auth/me"

        data = {}

        if fullname:
            data["fullname"] = fullname

        if phone:
            data["phone"] = phone

        files = {}

        if avatar_path:
            files["avatar"] = (
                avatar_path.split("/")[-1],
                open(avatar_path, "rb"),
                "image/jpeg",
            )

        response = requests.put(
            url,
            headers=self._headers(),
            data=data,
            files=files if files else None,
        )

        return response.json()

    # =========================
    # PASSWORD
    # =========================

    def forgot_password(self, email: str):
        url = f"{self.base_url}/api/v1/auth/forgot"

        response = requests.post(
            url,
            json={"email": email},
        )

        return response.json()

    def verify_otp(self, email: str, otp: str):
        url = f"{self.base_url}/api/v1/auth/verify-otp"

        response = requests.post(
            url,
            json={
                "email": email,
                "otp": otp,
            },
        )

        return response.json()

    def reset_password(
        self,
        new_password: str,
        reset_token: str,
    ):
        url = f"{self.base_url}/api/v1/auth/reset-password"

        response = requests.post(
            url,
            headers={
                "X-Reset-Token": reset_token,
            },
            json={
                "newPassword": new_password,
            },
        )

        return response.json()

    # =========================
    # NOTIFICATION
    # =========================

    def enable_notification(self):
        url = f"{self.base_url}/api/v1/auth/notification/enable"

        response = requests.patch(
            url,
            headers=self._headers(),
        )

        return response.json()

    def disable_notification(self):
        url = f"{self.base_url}/api/v1/auth/notification/disable"

        response = requests.patch(
            url,
            headers=self._headers(),
        )

        return response.json()

    def notification_status(self):
        url = f"{self.base_url}/api/v1/auth/notification"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()
    
    # =========================
    # TRANSACTIONS
    # =========================

    def create_transaction(
        self,
        amount: float,
        category: str,
        transaction_type: str,
        description: str,
    ):
        url = f"{self.base_url}/api/v1/transactions"

        now = datetime.now().strftime("%d/%m/%Y %H:%M")

        response = requests.post(
            url,
            headers={
                **self._headers(),
                "Content-Type": "application/json",
            },
            json={
                "amount": amount,
                "category": category.upper(),
                "type": transaction_type,
                "description": description,
                "date": now,   # 🔥 thêm dòng này
            },
        )

        return response.json()

    def list_transactions(
        self,
        page: int = 0,
        size: int = 10,
        category: str | None = None,
        transaction_type: str | None = None,
    ):
        url = f"{self.base_url}/api/v1/transactions"

        params = {
            "page": page,
            "size": size,
        }

        if category:
            params["category"] = category

        if transaction_type:
            params["type"] = transaction_type

        response = requests.get(
            url,
            headers=self._headers(),
            params=params,
        )

        return response.json()


    def get_transaction(self, transaction_id: str):
        url = f"{self.base_url}/api/v1/transactions/{transaction_id}"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()


    def update_transaction(
        self,
        transaction_id: str,
        amount: float | None = None,
        category: str | None = None,
        transaction_type: str | None = None,
        description: str | None = None,
    ):
        url = f"{self.base_url}/api/v1/transactions/{transaction_id}"

        now = datetime.now().strftime("%d/%m/%Y %H:%M")

        payload = {}

        if amount is not None:
            payload["amount"] = amount

        if category:
            payload["category"] = category

        if transaction_type:
            payload["type"] = transaction_type

        if description:
            payload["description"] = description

        payload["date"] = now  # 🔥 thêm dòng này

        response = requests.put(
            url,
            headers={
                **self._headers(),
                "Content-Type": "application/json",
            },
            json=payload,
        )

        return response.json()


    def delete_transaction(self, transaction_id: str):
        url = f"{self.base_url}/api/v1/transactions/{transaction_id}"

        response = requests.delete(
            url,
            headers=self._headers(),
        )

        return response.json()


    def analytics(
        self,
        year: int,
        month: int | None = None,
    ):
        url = f"{self.base_url}/api/v1/transactions/analytics"

        payload = {
            "year": year,
        }

        if month is not None:
            payload["month"] = month

        response = requests.post(
            url,
            headers={
                **self._headers(),
                "Content-Type": "application/json",
            },
            json=payload,
        )

        return response.json()
    
# =========================
# PROJECT
# =========================

    def create_project(
        self,
        name: str,
        target_amount: float,
        deadline: str,
        type: str = "PERSONAL",
        description: str | None = None,
        priority: str = "MEDIUM",
        currency: str = "VND",
    ):
        url = f"{self.base_url}/api/v1/projects"

        response = requests.post(
            url,
            headers=self._headers(),
            json={
                "name": name,
                "description": description,
                "targetAmount": target_amount,
                "currency": currency,
                "deadline": deadline,
                "type": type,
                "priority": priority,
            },
        )

        return response.json()

    def list_projects(self):
        url = f"{self.base_url}/api/v1/projects"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()

    def get_project_detail(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()

    def update_project(
        self,
        project_id: str,
        name: str | None = None,
        description: str | None = None,
        target_amount: float | None = None,
        deadline: str | None = None,
        priority: str | None = None,
    ):
        url = f"{self.base_url}/api/v1/projects/{project_id}"

        payload = {}

        if name:
            payload["name"] = name

        if description:
            payload["description"] = description

        if target_amount:
            payload["targetAmount"] = target_amount

        if deadline:
            payload["deadline"] = deadline

        if priority:
            payload["priority"] = priority

        response = requests.put(
            url,
            headers=self._headers(),
            json=payload,
        )

        return response.json()

    def delete_project(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}"

        response = requests.delete(
            url,
            headers=self._headers(),
        )

        return response.json()

    # =========================
    # PROJECT MEMBERS
    # =========================

    def invite_project_member(
        self,
        project_id: str,
        email: str,
    ):
        url = f"{self.base_url}/api/v1/projects/{project_id}/members/invite"

        response = requests.post(
            url,
            headers=self._headers(),
            json={
                "email": email,
            },
        )

        return response.json()

    def accept_project_invite(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/members/accept"

        response = requests.post(
            url,
            headers=self._headers(),
        )

        return response.json()

    def remove_project_member(
        self,
        project_id: str,
        user_id: str,
    ):
        url = f"{self.base_url}/api/v1/projects/{project_id}/members/{user_id}"

        response = requests.delete(
            url,
            headers=self._headers(),
        )

        return response.json()

    # =========================
    # PROJECT CONTRIBUTION
    # =========================

    def add_project_contribution(
        self,
        project_id: str,
        amount: float,
        note: str | None = None,
    ):
        url = f"{self.base_url}/api/v1/projects/{project_id}/contributions"

        response = requests.post(
            url,
            headers=self._headers(),
            json={
                "amount": amount,
                "note": note,
            },
        )

        return response.json()

    def list_project_contributions(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/contributions"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()

    def get_project_contribution_summary(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/contributions/summary"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()

    # =========================
    # PROJECT TRACKING
    # =========================

    def create_project_tracking(
        self,
        project_id: str,
        money_saved: float,
        current_month: int,
    ):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"

        response = requests.post(
            url,
            headers=self._headers(),
            json={
                "moneySaved": money_saved,
                "currentMonth": current_month,
            },
        )

        return response.json()

    def get_project_tracking(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()

    def update_project_tracking(
        self,
        project_id: str,
        money_saved: float | None = None,
        current_month: int | None = None,
    ):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"

        payload = {}

        if money_saved is not None:
            payload["moneySaved"] = money_saved

        if current_month is not None:
            payload["currentMonth"] = current_month

        response = requests.put(
            url,
            headers=self._headers(),
            json=payload,
        )

        return response.json()

    def delete_project_tracking(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"

        response = requests.delete(
            url,
            headers=self._headers(),
        )

        return response.json()

    def get_project_history(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/history"

        response = requests.get(
            url,
            headers=self._headers(),
        )

        return response.json()