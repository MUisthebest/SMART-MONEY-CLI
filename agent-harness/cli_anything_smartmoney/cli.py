# cli_anything_smartmoney/cli.py

import argparse
import json
import sys
from pathlib import Path

from .api_client import SmartMoneyAPI
from .config import BASE_URL
from .storage.token_storage import (
    save_token,
    load_token,
    clear_token,
)
from .validators import ProjectValidator

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

def pretty(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))
    sys.stdout.write(json.dumps(data, indent = 2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="SmartMoney CLI - Manage finances and projects")

    sub = parser.add_subparsers(dest="command")

    # ========================= AUTH =========================
    
    # login — Device Flow (no credentials passed via CLI)
    sub.add_parser("login", help="Login to SmartMoney via browser (Device Flow)")

    # logout
    sub.add_parser("logout", help="Logout from SmartMoney")

    # register
    reg_parser = sub.add_parser("register", help="Register new account")
    reg_parser.add_argument("--fullname", required=True, help="Full name")
    reg_parser.add_argument("--email", required=True, help="Email address")
    reg_parser.add_argument("--password", required=True, help="Password")
    reg_parser.add_argument("--avatar", help="Avatar image path")

    # verify-email
    verify_parser = sub.add_parser("verify-email", help="Verify email with OTP")
    verify_parser.add_argument("--email", required=True, help="Email address")
    verify_parser.add_argument("--otp", required=True, help="OTP code")

    # forgot-password
    forgot_parser = sub.add_parser("forgot", help="Request password reset")
    forgot_parser.add_argument("--email", required=True, help="Email address")

    # verify-otp
    verify_otp_parser = sub.add_parser("verify-otp", help="Verify OTP for password reset")
    verify_otp_parser.add_argument("--email", required=True, help="Email address")
    verify_otp_parser.add_argument("--otp", required=True, help="OTP code")

    # reset-password
    reset_parser = sub.add_parser("reset-password", help="Reset password")
    reset_parser.add_argument("--new-password", required=True, help="New password")
    reset_parser.add_argument("--reset-token", required=True, help="Reset token from email")

    # google-login
    google_parser = sub.add_parser("google-login", help="Login with Google")
    google_parser.add_argument("--id-token", required=True, help="Google ID token")

    # ========================= PROFILE =========================
    
    # profile / me
    sub.add_parser("profile", help="Get current profile information")

    # update-profile
    update_profile_parser = sub.add_parser("update-profile", help="Update profile information")
    update_profile_parser.add_argument("--fullname", help="Full name")
    update_profile_parser.add_argument("--phone", help="Phone number")
    update_profile_parser.add_argument("--avatar", help="Avatar image path")

    # ========================= NOTIFICATION =========================
    
    # notification
    notification_parser = sub.add_parser("notification", help="Manage notification settings")
    notification_sub = notification_parser.add_subparsers(dest="notification_command")
    notification_sub.required = True
    notification_sub.add_parser("enable", help="Enable notifications")
    notification_sub.add_parser("disable", help="Disable notifications")
    notification_sub.add_parser("status", help="Check notification status")

    # ========================= TRANSACTIONS =========================
    
    # transaction
    transaction_parser = sub.add_parser("transaction", help="Manage transactions")
    transaction_sub = transaction_parser.add_subparsers(dest="transaction_command")
    transaction_sub.required = True

    # add
    add_parser = transaction_sub.add_parser("add", help="Add new transaction")
    add_parser.add_argument("--amount", required=True, type=float, help="Amount")
    add_parser.add_argument("--category", required=True, help="Category")
    add_parser.add_argument("--type", required=True, help="Type (INCOME/EXPENSE)")
    add_parser.add_argument("--description", required=True, help="Description")

    # list
    list_parser = transaction_sub.add_parser("list", help="List transactions")
    list_parser.add_argument("--page", type=int, default=0, help="Page number")
    list_parser.add_argument("--size", type=int, default=10, help="Page size")
    list_parser.add_argument("--category", help="Filter by category")
    list_parser.add_argument("--type", help="Filter by type")

    # detail
    detail_parser = transaction_sub.add_parser("detail", help="Get transaction details")
    detail_parser.add_argument("--id", required=True, help="Transaction ID")

    # update
    update_parser = transaction_sub.add_parser("update", help="Update transaction")
    update_parser.add_argument("--id", required=True, help="Transaction ID")
    update_parser.add_argument("--amount", type=float, help="Amount")
    update_parser.add_argument("--category", help="Category")
    update_parser.add_argument("--type", help="Type")
    update_parser.add_argument("--description", help="Description")

    # delete
    delete_parser = transaction_sub.add_parser("delete", help="Delete transaction")
    delete_parser.add_argument("--id", required=True, help="Transaction ID")

    # analytics
    analytics_parser = transaction_sub.add_parser("analytics", help="Get transaction analytics")
    analytics_parser.add_argument("--year", required=True, type=int, help="Year")
    analytics_parser.add_argument("--month", type=int, help="Month (optional)")

    # ========================= PROJECTS =========================
    
    # project
    project_parser = sub.add_parser("project", help="Manage projects")
    project_sub = project_parser.add_subparsers(dest="project_command")
    project_sub.required = True

    # project create
    create_proj_parser = project_sub.add_parser("create", help="Create new project")
    create_proj_parser.add_argument("--name", required=True, help="Project name")
    create_proj_parser.add_argument("--target-amount", required=True, type=float, help="Target amount")
    create_proj_parser.add_argument("--deadline", required=True, help="Deadline (YYYY-MM-DD)")
    create_proj_parser.add_argument("--type", default="PERSONAL", help="Project type")
    create_proj_parser.add_argument("--description", help="Project description")
    create_proj_parser.add_argument("--priority", default="MEDIUM", help="Priority (LOW/MEDIUM/HIGH)")
    create_proj_parser.add_argument("--currency", default="VND", help="Currency code")

    # project list
    project_sub.add_parser("list", help="List all projects")

    # project detail
    detail_proj_parser = project_sub.add_parser("detail", help="Get project details")
    detail_proj_parser.add_argument("--id", required=True, help="Project ID")

    # project update
    update_proj_parser = project_sub.add_parser("update", help="Update project")
    update_proj_parser.add_argument("--id", required=True, help="Project ID")
    update_proj_parser.add_argument("--name", help="Project name")
    update_proj_parser.add_argument("--description", help="Project description")
    update_proj_parser.add_argument("--target-amount", type=float, help="Target amount")
    update_proj_parser.add_argument("--deadline", help="Deadline (YYYY-MM-DD)")
    update_proj_parser.add_argument("--priority", help="Priority (LOW/MEDIUM/HIGH)")

    # project delete
    delete_proj_parser = project_sub.add_parser("delete", help="Delete project")
    delete_proj_parser.add_argument("--id", required=True, help="Project ID")

    # project contribution
    contrib_parser = project_sub.add_parser("contribution", help="Manage project contributions")
    contrib_sub = contrib_parser.add_subparsers(dest="contribution_command")
    contrib_sub.required = True

    # contribution add
    add_contrib_parser = contrib_sub.add_parser("add", help="Add contribution")
    add_contrib_parser.add_argument("--project-id", required=True, help="Project ID")
    add_contrib_parser.add_argument("--amount", required=True, type=float, help="Contribution amount")
    add_contrib_parser.add_argument("--note", help="Contribution note")

    # contribution list
    list_contrib_parser = contrib_sub.add_parser("list", help="List contributions")
    list_contrib_parser.add_argument("--project-id", required=True, help="Project ID")

    # contribution summary
    summary_contrib_parser = contrib_sub.add_parser("summary", help="Get contribution summary")
    summary_contrib_parser.add_argument("--project-id", required=True, help="Project ID")

    # project member
    member_parser = project_sub.add_parser("member", help="Manage project members")
    member_sub = member_parser.add_subparsers(dest="member_command")
    member_sub.required = True

    # member invite
    invite_parser = member_sub.add_parser("invite", help="Invite project member")
    invite_parser.add_argument("--project-id", required=True, help="Project ID")
    invite_parser.add_argument("--email", required=True, help="Email to invite")

    # member accept
    accept_parser = member_sub.add_parser("accept", help="Accept project invite")
    accept_parser.add_argument("--project-id", required=True, help="Project ID")

    # member remove
    remove_parser = member_sub.add_parser("remove", help="Remove project member")
    remove_parser.add_argument("--project-id", required=True, help="Project ID")
    remove_parser.add_argument("--user-id", required=True, help="User ID to remove")

    # project tracking
    tracking_parser = project_sub.add_parser("tracking", help="Manage project tracking")
    tracking_sub = tracking_parser.add_subparsers(dest="tracking_command")
    tracking_sub.required = True

    # tracking create
    create_track_parser = tracking_sub.add_parser("create", help="Create tracking record")
    create_track_parser.add_argument("--project-id", required=True, help="Project ID")
    create_track_parser.add_argument("--money-saved", required=True, type=float, help="Money saved")
    create_track_parser.add_argument("--current-month", required=True, type=int, help="Current month")

    # tracking get
    get_track_parser = tracking_sub.add_parser("get", help="Get tracking record")
    get_track_parser.add_argument("--project-id", required=True, help="Project ID")

    # tracking update
    update_track_parser = tracking_sub.add_parser("update", help="Update tracking record")
    update_track_parser.add_argument("--project-id", required=True, help="Project ID")
    update_track_parser.add_argument("--money-saved", type=float, help="Money saved")
    update_track_parser.add_argument("--current-month", type=int, help="Current month")

    # tracking delete
    delete_track_parser = tracking_sub.add_parser("delete", help="Delete tracking record")
    delete_track_parser.add_argument("--project-id", required=True, help="Project ID")

    # tracking history
    history_parser = tracking_sub.add_parser("history", help="Get project history")
    history_parser.add_argument("--project-id", required=True, help="Project ID")

    args = parser.parse_args()

    api = SmartMoneyAPI(BASE_URL)

    saved_token = load_token()

    if saved_token:
        api.set_token(saved_token)

    if args.command == "login":
        import importlib.util as _ilu
        _auth_path = Path(__file__).resolve().parent.parent.parent / "mcp_server" / "auth.py"
        _spec = _ilu.spec_from_file_location("auth", _auth_path)
        _auth = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_auth)
        success = _auth.login()
        pretty({"success": success, "message": "Logged in." if success else "Login failed."})

    elif args.command == "logout":
        data = api.logout()

        clear_token()

        pretty(data)

    elif args.command == "register":
        pretty(
            api.register(
                fullname=args.fullname,
                email=args.email,
                password=args.password,
                avatar_path=args.avatar,
            )
        )

    elif args.command == "verify-email":
        pretty(api.verify_email(args.email, args.otp))

    elif args.command == "forgot":
        pretty(api.forgot_password(args.email))

    elif args.command == "verify-otp":
        pretty(api.verify_otp(args.email, args.otp))

    elif args.command == "reset-password":
        pretty(
            api.reset_password(
                new_password=args.new_password,
                reset_token=args.reset_token,
            )
        )

    elif args.command == "google-login":
        data = api.google_login(args.id_token)

        if data.get("success"):
            token = data["data"]["accessToken"]
            save_token(token)

        pretty(data)

    elif args.command == "profile":
        pretty(api.me())

    elif args.command == "update-profile":
        pretty(
            api.update_profile(
                fullname=args.fullname,
                phone=args.phone,
                avatar_path=args.avatar,
            )
        )

    elif args.command == "notification":
        if args.notification_command == "enable":
            pretty(api.enable_notification())
        elif args.notification_command == "disable":
            pretty(api.disable_notification())
        elif args.notification_command == "status":
            pretty(api.notification_status())

    elif args.command == "transaction":

        if args.transaction_command == "add":
            pretty(
                api.create_transaction(
                    amount=args.amount,
                    category=args.category,
                    transaction_type=args.type,
                    description=args.description,
                )
            )

        elif args.transaction_command == "list":
            pretty(
                api.list_transactions(
                    page=args.page,
                    size=args.size,
                    category=args.category,
                    transaction_type=args.type,
                )
            )

        elif args.transaction_command == "detail":
            pretty(api.get_transaction(args.id))

        elif args.transaction_command == "update":
            pretty(
                api.update_transaction(
                    transaction_id=args.id,
                    amount=args.amount,
                    category=args.category,
                    transaction_type=args.type,
                    description=args.description,
                )
            )

        elif args.transaction_command == "delete":
            pretty(
                api.delete_transaction(args.id)
            )

        elif args.transaction_command == "analytics":
            pretty(
                api.analytics(
                    year=args.year,
                    month=args.month,
                )
            )

    elif args.command == "project":

        if args.project_command == "create":
            # Get user data for validation
            user_me = api.me()
            user_projects = api.list_projects() if user_me.get("success") else None
            user_income = user_me.get("data", {}).get("userIncome") if user_me.get("success") else None
            
            # Validate input
            is_valid, error_msg = ProjectValidator.validate_create_project(
                name=args.name,
                target_amount=args.target_amount,
                deadline_str=args.deadline,
                priority=args.priority.upper(),
                description=args.description,
                currency=args.currency,
                active_projects=user_projects.get("data", []) if user_projects and user_projects.get("success") else [],
                user_income=user_income,
            )
            
            if not is_valid:
                ProjectValidator.print_validation_error(error_msg)
                suggestions = ProjectValidator.suggest_fix({"error": error_msg})
                if suggestions:
                    print(f"\n💡 Suggestions:\n{suggestions}", file=sys.stderr)
                sys.exit(1)
            
            # All validations passed, call API
            result = api.create_project(
                name=args.name,
                target_amount=args.target_amount,
                deadline=args.deadline,
                type=args.type,
                description=args.description,
                priority=args.priority,
                currency=args.currency,
            )
            
            # Parse backend errors if any
            if not result.get("success"):
                error_code = result.get("errorCode", "UNKNOWN")
                error_message = result.get("message", "Unknown error")
                
                # Map backend error codes to helpful messages
                error_explanations = {
                    "PROJECT_PERMISSION_DENIED": "❌ Permission denied. Invalid actor ID.",
                    "PROJECT_USER_INCOME_REQUIRED": "❌ Income not set. Run: smartmoney income set --net-income <amount> --usable-income <amount>",
                    "PROJECT_MAX_ACTIVE_REACHED": "❌ Maximum 3 active projects reached. Complete or pause one first.",
                    "PROJECT_ACTIVE_PRIORITY_CONFLICT": f"❌ Priority conflict. {error_message}",
                    "PROJECT_INVALID_DEADLINE": f"❌ Invalid deadline. {error_message}",
                }
                
                print(error_explanations.get(error_code, f"❌ Error: {error_message}"), file=sys.stderr)
                sys.exit(1)
            
            pretty(result)

        elif args.project_command == "list":
            pretty(api.list_projects())

        elif args.project_command == "detail":
            pretty(api.get_project_detail(args.id))

        elif args.project_command == "update":
            pretty(
                api.update_project(
                    project_id=args.id,
                    name=args.name,
                    description=args.description,
                    target_amount=args.target_amount,
                    deadline=args.deadline,
                    priority=args.priority,
                )
            )

        elif args.project_command == "delete":
            pretty(api.delete_project(args.id))

        elif args.project_command == "contribution":

            if args.contribution_command == "add":
                pretty(
                    api.add_project_contribution(
                        project_id=args.project_id,
                        amount=args.amount,
                        note=args.note,
                    )
                )

            elif args.contribution_command == "list":
                pretty(api.list_project_contributions(args.project_id))

            elif args.contribution_command == "summary":
                pretty(api.get_project_contribution_summary(args.project_id))

        elif args.project_command == "member":

            if args.member_command == "invite":
                pretty(
                    api.invite_project_member(
                        project_id=args.project_id,
                        email=args.email,
                    )
                )

            elif args.member_command == "accept":
                pretty(api.accept_project_invite(args.project_id))

            elif args.member_command == "remove":
                pretty(
                    api.remove_project_member(
                        project_id=args.project_id,
                        user_id=args.user_id,
                    )
                )

        elif args.project_command == "tracking":

            if args.tracking_command == "create":
                pretty(
                    api.create_project_tracking(
                        project_id=args.project_id,
                        money_saved=args.money_saved,
                        current_month=args.current_month,
                    )
                )

            elif args.tracking_command == "get":
                pretty(api.get_project_tracking(args.project_id))

            elif args.tracking_command == "update":
                pretty(
                    api.update_project_tracking(
                        project_id=args.project_id,
                        money_saved=args.money_saved,
                        current_month=args.current_month,
                    )
                )

            elif args.tracking_command == "delete":
                pretty(api.delete_project_tracking(args.project_id))

            elif args.tracking_command == "history":
                pretty(api.get_project_history(args.project_id))


if __name__ == "__main__":
    main()
