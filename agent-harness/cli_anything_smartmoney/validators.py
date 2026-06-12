# validators.py - Project validation logic
from datetime import datetime, timedelta
from typing import Tuple
import sys

class ProjectValidator:
    """Client-side validation for project creation based on backend rules"""
    
    # Constants matching backend
    MAX_ACTIVE_PROJECTS = 3
    MAX_DEADLINE_MONTHS = 60
    MIN_TARGET_AMOUNT = 0.01
    MAX_PROJECT_NAME_LENGTH = 120
    MAX_DESCRIPTION_LENGTH = 500
    
    @staticmethod
    def validate_create_project(
        name: str,
        target_amount: float,
        deadline_str: str,
        priority: str,
        description: str | None,
        currency: str,
        active_projects: list | None = None,
        user_income: dict | None = None,
    ) -> Tuple[bool, str | None]:
        """
        Validate project creation request. Returns (is_valid, error_message)
        """
        
        # 1. Name validation
        if not name or not name.strip():
            return False, "❌ Project name cannot be empty"
        if len(name) > ProjectValidator.MAX_PROJECT_NAME_LENGTH:
            return False, f"❌ Project name too long (max {ProjectValidator.MAX_PROJECT_NAME_LENGTH} chars)"
        
        # 2. Target amount validation
        if target_amount is None or target_amount <= 0:
            return False, f"❌ Target amount must be > 0 (received: {target_amount})"
        if target_amount < ProjectValidator.MIN_TARGET_AMOUNT:
            return False, f"❌ Target amount must be at least {ProjectValidator.MIN_TARGET_AMOUNT}"
        
        # 3. Description validation
        if description and len(description) > ProjectValidator.MAX_DESCRIPTION_LENGTH:
            return False, f"❌ Description too long (max {ProjectValidator.MAX_DESCRIPTION_LENGTH} chars)"
        
        # 4. Currency validation
        if not currency or not isinstance(currency, str):
            return False, "❌ Currency must be provided and valid"
        if len(currency) > 10:
            return False, "❌ Invalid currency format"
        
        # 5. Deadline validation
        try:
            deadline_date = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return False, "❌ Invalid deadline format. Use YYYY-MM-DD (e.g., 2026-12-31)"
        
        today = datetime.now().date()
        if deadline_date < today:
            return False, f"❌ Deadline must be today or later (today: {today})"
        
        # Calculate months to deadline
        months_diff = (deadline_date.year - today.year) * 12 + (deadline_date.month - today.month)
        if months_diff <= 0:
            months_to_deadline = 1
        else:
            months_to_deadline = months_diff + 1
        
        if months_to_deadline > ProjectValidator.MAX_DEADLINE_MONTHS:
            return False, f"❌ Deadline too far (max {ProjectValidator.MAX_DEADLINE_MONTHS} months from now)"
        
        # 6. Priority validation
        valid_priorities = {"LOW", "MEDIUM", "HIGH"}
        if priority not in valid_priorities:
            return False, f"❌ Invalid priority. Use: {', '.join(valid_priorities)}"
        
        # 7. User income check (if available)
        if user_income:
            if not user_income.get("netIncome") or not user_income.get("usableIncome"):
                return False, (
                    "⚠️  NOTICE: You must set net_income and usable_income before creating a project.\n"
                    "   Try: smartmoney income set --net-income 10000000 --usable-income 5000000"
                )
            if user_income.get("usableIncome", 0) <= 0:
                return False, (
                    "⚠️  NOTICE: usable_income must be > 0 to create projects.\n"
                    "   Try: smartmoney income set --net-income 10000000 --usable-income 5000000"
                )
            if user_income.get("currency") and user_income["currency"] != currency:
                return False, (
                    f"❌ Project currency ('{currency}') must match your user income currency "
                    f"('{user_income['currency']}')"
                )
        
        # 8. Active projects limit
        if active_projects is not None:
            active_count = len([p for p in active_projects if p.get("status") == "ACTIVE"])
            if active_count >= ProjectValidator.MAX_ACTIVE_PROJECTS:
                return False, (
                    f"❌ Max {ProjectValidator.MAX_ACTIVE_PROJECTS} ACTIVE projects allowed.\n"
                    f"   Current: {active_count} active projects\n"
                    f"   Action: Pause or complete an existing project first"
                )
            
            # 9. Priority conflict check
            existing_priorities = {p.get("priority") for p in active_projects if p.get("status") == "ACTIVE"}
            if priority in existing_priorities:
                return False, (
                    f"❌ Priority '{priority}' already used by another ACTIVE project.\n"
                    f"   Active priorities: {', '.join(existing_priorities)}\n"
                    f"   Available: {', '.join(valid_priorities - existing_priorities)}"
                )
        
        # All checks passed
        return True, None
    
    @staticmethod
    def print_validation_error(error_message: str):
        """Print error message in user-friendly format"""
        print(error_message, file=sys.stderr)
    
    @staticmethod
    def suggest_fix(project_data: dict) -> str:
        """Generate helpful suggestion based on validation failure"""
        suggestions = []
        
        if "active projects" in str(project_data).lower():
            suggestions.append("📋 View active projects: smartmoney project list")
            suggestions.append("🔄 Update an existing project: smartmoney project update --id <id> --priority LOW")
            suggestions.append("✅ Complete a project: smartmoney project update --id <id> --status COMPLETED")
        
        if "income" in str(project_data).lower():
            suggestions.append("💰 Set your income: smartmoney income set --net-income <amount> --usable-income <amount>")
            suggestions.append("📊 Check income: smartmoney income show")
        
        if "priority" in str(project_data).lower():
            suggestions.append("📌 View existing priorities: smartmoney project list")
            suggestions.append("🔀 Try different priority: LOW, MEDIUM, or HIGH")
        
        if suggestions:
            return "\n".join(suggestions)
        return ""
