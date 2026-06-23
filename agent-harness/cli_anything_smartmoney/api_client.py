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

    def register(self, fullname: str, email: str, password: str, avatar_path: str | None = None):
        url = f"{self.base_url}/api/v1/auth/register"
        data = {"fullname": fullname, "email": email, "password": password}
        files = {}
        if avatar_path:
            files["avatar"] = open(avatar_path, "rb")
        response = requests.post(url, data=data, files=files if files else None)
        return response.json()

    def verify_email(self, email: str, otp: str):
        url = f"{self.base_url}/api/v1/auth/verify-email"
        response = requests.post(url, json={"email": email, "otp": otp})
        return response.json()

    def login(self, email: str, password: str):
        url = f"{self.base_url}/api/v1/auth/login"
        response = requests.post(url, json={"email": email, "password": password})
        data = response.json()
        if data.get("success"):
            self.token = data["data"]["accessToken"]
        return data

    def google_login(self, id_token: str):
        url = f"{self.base_url}/api/v1/auth/login/google"
        response = requests.post(url, json={"idToken": id_token})
        data = response.json()
        if data.get("success"):
            self.token = data["data"]["accessToken"]
        return data

    def refresh_token(self, refresh_token: str):
        url = f"{self.base_url}/api/v1/auth/refresh-token"
        response = requests.post(url, json={"refreshToken": refresh_token})
        return response.json()

    def me(self):
        url = f"{self.base_url}/api/v1/auth/me"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def logout(self):
        url = f"{self.base_url}/api/v1/auth/logout"
        response = requests.post(url, headers=self._headers())
        return response.json()

    # =========================
    # USER PROFILE (auth)
    # =========================

    def update_profile(self, fullname: str | None = None, phone: str | None = None, avatar_path: str | None = None):
        url = f"{self.base_url}/api/v1/auth/me"
        data = {}
        if fullname:
            data["fullname"] = fullname
        if phone:
            data["phone"] = phone
        files = {}
        if avatar_path:
            files["avatar"] = (avatar_path.split("/")[-1], open(avatar_path, "rb"), "image/jpeg")
        response = requests.put(url, headers=self._headers(), data=data, files=files if files else None)
        return response.json()

    # =========================
    # PASSWORD
    # =========================

    def forgot_password(self, email: str):
        url = f"{self.base_url}/api/v1/auth/forgot"
        response = requests.post(url, json={"email": email})
        return response.json()

    def verify_otp(self, email: str, otp: str):
        url = f"{self.base_url}/api/v1/auth/verify-otp"
        response = requests.post(url, json={"email": email, "otp": otp})
        return response.json()

    def reset_password(self, new_password: str, reset_token: str):
        url = f"{self.base_url}/api/v1/auth/reset-password"
        response = requests.post(url, headers={"X-Reset-Token": reset_token}, json={"newPassword": new_password})
        return response.json()

    # =========================
    # NOTIFICATION
    # =========================

    def enable_notification(self):
        url = f"{self.base_url}/api/v1/auth/notification/enable"
        response = requests.patch(url, headers=self._headers())
        return response.json()

    def disable_notification(self):
        url = f"{self.base_url}/api/v1/auth/notification/disable"
        response = requests.patch(url, headers=self._headers())
        return response.json()

    def notification_status(self):
        url = f"{self.base_url}/api/v1/auth/notification"
        response = requests.get(url, headers=self._headers())
        return response.json()

    # =========================
    # USER INCOME
    # Endpoint: /api/v1/user-income/me
    # Fields: netIncome (int), usableIncome (int), currency (str, max 10),
    #         calculationNote (str, max 255), autoInvestSurplus (bool)
    # =========================

    def create_user_income(
        self,
        net_income: int,
        usable_income: int,
        currency: str = "VND",
        calculation_note: str | None = None,
        auto_invest_surplus: bool | None = None,
    ):
        """POST /api/v1/user-income/me — create income record (first time)."""
        url = f"{self.base_url}/api/v1/user-income/me"
        payload = {"netIncome": net_income, "usableIncome": usable_income, "currency": currency}
        if calculation_note:
            payload["calculationNote"] = calculation_note
        if auto_invest_surplus is not None:
            payload["autoInvestSurplus"] = auto_invest_surplus
        response = requests.post(url, headers={**self._headers(), "Content-Type": "application/json"}, json=payload)
        return response.json()

    def get_user_income(self):
        """GET /api/v1/user-income/me — fetch current income settings."""
        url = f"{self.base_url}/api/v1/user-income/me"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def update_user_income(
        self,
        net_income: int | None = None,
        usable_income: int | None = None,
        currency: str | None = None,
        calculation_note: str | None = None,
        auto_invest_surplus: bool | None = None,
    ):
        """PUT /api/v1/user-income/me — update existing income record."""
        url = f"{self.base_url}/api/v1/user-income/me"
        payload = {}
        if net_income is not None:
            payload["netIncome"] = net_income
        if usable_income is not None:
            payload["usableIncome"] = usable_income
        if currency:
            payload["currency"] = currency
        if calculation_note:
            payload["calculationNote"] = calculation_note
        if auto_invest_surplus is not None:
            payload["autoInvestSurplus"] = auto_invest_surplus
        response = requests.put(url, headers={**self._headers(), "Content-Type": "application/json"}, json=payload)
        return response.json()

    def delete_user_income(self):
        """DELETE /api/v1/user-income/me."""
        url = f"{self.base_url}/api/v1/user-income/me"
        response = requests.delete(url, headers=self._headers())
        return response.json()

    # =========================
    # USER FINANCIAL PROFILE
    # Endpoint: /api/v1/user-financial-profile
    # Enums:
    #   role: BUSINESS_OWNER, FREELANCER, OFFICE_WORKER, STUDENT
    #   living_status: DORM, OWN_HOUSE, RENT_ROOM, WITH_FAMILY
    #   income_level: HIGH, LOW, MEDIUM
    #   transport_mode: BUS, CAR, MOTORBIKE, RIDE_HAILING
    #   spending_style: BALANCED, FRUGAL, SPENDER
    #   work_style: HYBRID, NONE, ONSITE, PART_TIME, REMOTE
    #   family_status: MARRIED, SINGLE
    #   study_intensity: COURSE_HEAVY, NORMAL
    #   health_need: HIGH, LOW, NORMAL
    # =========================

    def create_financial_profile(
        self,
        role: str,
        living_status: str,
        income_level: str,
        transport_mode: str,
        spending_style: str,
        work_style: str,
        family_status: str,
        study_intensity: str,
        health_need: str,
    ):
        """POST /api/v1/user-financial-profile — create financial profile (first time)."""
        url = f"{self.base_url}/api/v1/user-financial-profile"
        payload = {
            "role": role.upper(),
            "living_status": living_status.upper(),
            "income_level": income_level.upper(),
            "transport_mode": transport_mode.upper(),
            "spending_style": spending_style.upper(),
            "work_style": work_style.upper(),
            "family_status": family_status.upper(),
            "study_intensity": study_intensity.upper(),
            "health_need": health_need.upper(),
        }
        response = requests.post(url, headers={**self._headers(), "Content-Type": "application/json"}, json=payload)
        return response.json()

    def get_financial_profile(self):
        """GET /api/v1/user-financial-profile — fetch current financial profile."""
        url = f"{self.base_url}/api/v1/user-financial-profile"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def update_financial_profile(
        self,
        role: str,
        living_status: str,
        income_level: str,
        transport_mode: str,
        spending_style: str,
        work_style: str,
        family_status: str,
        study_intensity: str,
        health_need: str,
    ):
        """PUT /api/v1/user-financial-profile — update financial profile (all fields required)."""
        url = f"{self.base_url}/api/v1/user-financial-profile"
        payload = {
            "role": role.upper(),
            "living_status": living_status.upper(),
            "income_level": income_level.upper(),
            "transport_mode": transport_mode.upper(),
            "spending_style": spending_style.upper(),
            "work_style": work_style.upper(),
            "family_status": family_status.upper(),
            "study_intensity": study_intensity.upper(),
            "health_need": health_need.upper(),
        }
        response = requests.put(url, headers={**self._headers(), "Content-Type": "application/json"}, json=payload)
        return response.json()

    def delete_financial_profile(self):
        """DELETE /api/v1/user-financial-profile."""
        url = f"{self.base_url}/api/v1/user-financial-profile"
        response = requests.delete(url, headers=self._headers())
        return response.json()

    # =========================
    # BUDGETS
    # Endpoint: /api/v1/budgets
    # Budget is per-category per-month (not a single allocation blob).
    # Fields: category (enum), amountLimit (BigDecimal), month (1-12), year (int)
    # =========================

    def create_budget(self, category: str, amount_limit: float, month: int, year: int):
        """POST /api/v1/budgets — create a single category budget."""
        url = f"{self.base_url}/api/v1/budgets"
        response = requests.post(
            url,
            headers={**self._headers(), "Content-Type": "application/json"},
            json={"category": category.upper(), "amountLimit": amount_limit, "month": month, "year": year},
        )
        return response.json()

    def create_bulk_budgets(self, budgets: list[dict], month: int, year: int):
        """
        POST /api/v1/budgets/bulk — create budgets for multiple categories at once.
        budgets: list of {"category": "FOOD", "amountLimit": 2000000}
        """
        url = f"{self.base_url}/api/v1/budgets/bulk"
        items = [{"category": b["category"].upper(), "amountLimit": b["amountLimit"]} for b in budgets]
        response = requests.post(
            url,
            headers={**self._headers(), "Content-Type": "application/json"},
            json={"budgets": items, "month": month, "year": year},
        )
        return response.json()

    def list_budgets(self, month: int, year: int):
        """GET /api/v1/budgets?month=&year= — list all budgets for a month."""
        url = f"{self.base_url}/api/v1/budgets"
        response = requests.get(url, headers=self._headers(), params={"month": month, "year": year})
        return response.json()

    def get_budget(self, budget_id: str):
        """GET /api/v1/budgets/{id} — get detail of one budget."""
        url = f"{self.base_url}/api/v1/budgets/{budget_id}"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def update_budget(self, budget_id: str, amount_limit: float | None = None, spent: float | None = None):
        """PUT /api/v1/budgets/{id} — update amountLimit or spent of a budget."""
        url = f"{self.base_url}/api/v1/budgets/{budget_id}"
        payload = {}
        if amount_limit is not None:
            payload["amountLimit"] = amount_limit
        if spent is not None:
            payload["spent"] = spent
        response = requests.put(url, headers={**self._headers(), "Content-Type": "application/json"}, json=payload)
        return response.json()

    def delete_budget(self, budget_id: str):
        """DELETE /api/v1/budgets/{id}."""
        url = f"{self.base_url}/api/v1/budgets/{budget_id}"
        response = requests.delete(url, headers=self._headers())
        return response.json()

    # =========================
    # TRANSACTIONS
    # =========================

    def create_transaction(self, amount: float, category: str, transaction_type: str, description: str):
        url = f"{self.base_url}/api/v1/transactions"
        now = datetime.now().strftime("%d/%m/%Y %H:%M")
        response = requests.post(
            url,
            headers={**self._headers(), "Content-Type": "application/json"},
            json={"amount": amount, "category": category.upper(), "type": transaction_type, "description": description, "date": now},
        )
        return response.json()

    def list_transactions(self, page: int = 0, size: int = 10, category: str | None = None, transaction_type: str | None = None):
        url = f"{self.base_url}/api/v1/transactions"
        params = {"page": page, "size": size}
        if category:
            params["category"] = category
        if transaction_type:
            params["type"] = transaction_type
        response = requests.get(url, headers=self._headers(), params=params)
        return response.json()

    def get_transaction(self, transaction_id: str):
        url = f"{self.base_url}/api/v1/transactions/{transaction_id}"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def update_transaction(self, transaction_id: str, amount: float | None = None, category: str | None = None, transaction_type: str | None = None, description: str | None = None):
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
        payload["date"] = now
        response = requests.put(url, headers={**self._headers(), "Content-Type": "application/json"}, json=payload)
        return response.json()

    def delete_transaction(self, transaction_id: str):
        url = f"{self.base_url}/api/v1/transactions/{transaction_id}"
        response = requests.delete(url, headers=self._headers())
        return response.json()

    def analytics(self, year: int, month: int | None = None):
        url = f"{self.base_url}/api/v1/transactions/analytics"
        payload = {"year": year}
        if month is not None:
            payload["month"] = month
        response = requests.post(url, headers={**self._headers(), "Content-Type": "application/json"}, json=payload)
        return response.json()

    # =========================
    # PROJECT
    # =========================

    def create_project(self, name: str, target_amount: float, deadline: str, type: str = "PERSONAL", description: str | None = None, priority: str = "MEDIUM", currency: str = "VND"):
        url = f"{self.base_url}/api/v1/projects"
        response = requests.post(url, headers=self._headers(), json={"name": name, "description": description, "targetAmount": target_amount, "currency": currency, "deadline": deadline, "type": type, "priority": priority})
        return response.json()

    def list_projects(self):
        url = f"{self.base_url}/api/v1/projects"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def get_project_detail(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def update_project(self, project_id: str, name: str | None = None, description: str | None = None, target_amount: float | None = None, deadline: str | None = None, priority: str | None = None):
        url = f"{self.base_url}/api/v1/projects/{project_id}"
        payload = {}
        if name: payload["name"] = name
        if description: payload["description"] = description
        if target_amount: payload["targetAmount"] = target_amount
        if deadline: payload["deadline"] = deadline
        if priority: payload["priority"] = priority
        response = requests.put(url, headers=self._headers(), json=payload)
        return response.json()

    def delete_project(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}"
        response = requests.delete(url, headers=self._headers())
        return response.json()

    # =========================
    # PROJECT MEMBERS
    # =========================

    def invite_project_member(self, project_id: str, email: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/members/invite"
        response = requests.post(url, headers=self._headers(), json={"email": email})
        return response.json()

    def accept_project_invite(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/members/accept"
        response = requests.post(url, headers=self._headers())
        return response.json()

    def remove_project_member(self, project_id: str, user_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/members/{user_id}"
        response = requests.delete(url, headers=self._headers())
        return response.json()

    # =========================
    # PROJECT CONTRIBUTION
    # =========================

    def add_project_contribution(self, project_id: str, amount: float, note: str | None = None):
        url = f"{self.base_url}/api/v1/projects/{project_id}/contributions"
        response = requests.post(url, headers=self._headers(), json={"amount": amount, "note": note})
        return response.json()

    def list_project_contributions(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/contributions"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def get_project_contribution_summary(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/contributions/summary"
        response = requests.get(url, headers=self._headers())
        return response.json()

    # =========================
    # PROJECT TRACKING
    # =========================

    def create_project_tracking(self, project_id: str, money_saved: float, current_month: int):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"
        response = requests.post(url, headers=self._headers(), json={"moneySaved": money_saved, "currentMonth": current_month})
        return response.json()

    def get_project_tracking(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"
        response = requests.get(url, headers=self._headers())
        return response.json()

    def update_project_tracking(self, project_id: str, money_saved: float | None = None, current_month: int | None = None):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"
        payload = {}
        if money_saved is not None: payload["moneySaved"] = money_saved
        if current_month is not None: payload["currentMonth"] = current_month
        response = requests.put(url, headers=self._headers(), json=payload)
        return response.json()

    def delete_project_tracking(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/tracking"
        response = requests.delete(url, headers=self._headers())
        return response.json()

    def get_project_history(self, project_id: str):
        url = f"{self.base_url}/api/v1/projects/{project_id}/history"
        response = requests.get(url, headers=self._headers())
        return response.json()