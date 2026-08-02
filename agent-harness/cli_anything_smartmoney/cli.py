# cli_anything_smartmoney/cli.py

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from .api_client import SmartMoneyAPI, SmartMoneyAIClient
from .config import BASE_URL, AI_BASE_URL
from .storage.token_storage import save_token, load_token, clear_token
from .validators import (
    ProjectValidator,
    IncomeValidator,
    FinancialProfileValidator,
    BudgetValidator,
    VALID_CATEGORIES,
)

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


def pretty(data):
    sys.stdout.write(json.dumps(data, indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="SmartMoney CLI - Manage finances and projects")
    sub = parser.add_subparsers(dest="command")

    # ========================= AUTH =========================

    sub.add_parser("login",  help="Login to SmartMoney via browser (Device Flow)")
    sub.add_parser("logout", help="Logout from SmartMoney")

    reg_p = sub.add_parser("register", help="Register new account")
    reg_p.add_argument("--fullname", required=True)
    reg_p.add_argument("--email",    required=True)
    reg_p.add_argument("--password", required=True)
    reg_p.add_argument("--avatar")

    vem_p = sub.add_parser("verify-email", help="Verify email with OTP")
    vem_p.add_argument("--email", required=True)
    vem_p.add_argument("--otp",   required=True)

    fog_p = sub.add_parser("forgot", help="Request password reset")
    fog_p.add_argument("--email", required=True)

    vot_p = sub.add_parser("verify-otp", help="Verify OTP for password reset")
    vot_p.add_argument("--email", required=True)
    vot_p.add_argument("--otp",   required=True)

    rst_p = sub.add_parser("reset-password", help="Reset password")
    rst_p.add_argument("--new-password",  required=True)
    rst_p.add_argument("--reset-token",   required=True)

    ggl_p = sub.add_parser("google-login", help="Login with Google")
    ggl_p.add_argument("--id-token", required=True)

    # ========================= PROFILE (auth/me) =========================

    sub.add_parser("profile", help="Get current user profile")

    upd_p = sub.add_parser("update-profile", help="Update profile information")
    upd_p.add_argument("--fullname")
    upd_p.add_argument("--phone")
    upd_p.add_argument("--avatar")

    # ========================= NOTIFICATION =========================

    notif_p = sub.add_parser("notification", help="Manage notification settings")
    notif_sub = notif_p.add_subparsers(dest="notification_command")
    notif_sub.required = True
    notif_sub.add_parser("enable")
    notif_sub.add_parser("disable")
    notif_sub.add_parser("status")

    # ========================= USER INCOME =========================
    # Endpoint: POST/GET/PUT/DELETE /api/v1/user-income/me
    # Fields: netIncome (int >= 0), usableIncome (int >= 0), currency (max 10),
    #         calculationNote (max 255), autoInvestSurplus (bool)

    income_p = sub.add_parser("income", help="Manage user income settings")
    income_sub = income_p.add_subparsers(dest="income_command")
    income_sub.required = True

    income_sub.add_parser("show", help="Show current income settings")

    inc_create_p = income_sub.add_parser("create", help="Create income record (first time setup)")
    inc_create_p.add_argument("--net-income",    required=True, type=int, help="Total net income (e.g. 15000000)")
    inc_create_p.add_argument("--usable-income", required=True, type=int, help="Spendable income (<= net-income)")
    inc_create_p.add_argument("--currency",      default="VND",           help="Currency code (default: VND)")
    inc_create_p.add_argument("--note",          help="Calculation note (max 255 chars)")
    inc_create_p.add_argument("--auto-invest",   action="store_true",     help="Auto-invest surplus income")

    inc_update_p = income_sub.add_parser("update", help="Update existing income record")
    inc_update_p.add_argument("--net-income",    type=int)
    inc_update_p.add_argument("--usable-income", type=int)
    inc_update_p.add_argument("--currency")
    inc_update_p.add_argument("--note")
    inc_update_p.add_argument("--auto-invest",   action="store_true", default=None)

    income_sub.add_parser("delete", help="Delete income record")

    # ========================= USER FINANCIAL PROFILE =========================
    # Endpoint: POST/GET/PUT/DELETE /api/v1/user-financial-profile
    # Used for AI budget recommendation (GenerateBudgetAllocationPlan)

    fp_p = sub.add_parser("financial-profile", help="Manage user financial profile")
    fp_sub = fp_p.add_subparsers(dest="fp_command")
    fp_sub.required = True

    fp_sub.add_parser("show", help="Show current financial profile")
    fp_sub.add_parser("enums", help="Show valid enum values for all fields")
    fp_sub.add_parser("delete", help="Delete financial profile")

    _fp_fields = [
        ("--role",            "BUSINESS_OWNER | FREELANCER | OFFICE_WORKER | STUDENT"),
        ("--living-status",   "DORM | OWN_HOUSE | RENT_ROOM | WITH_FAMILY"),
        ("--income-level",    "HIGH | LOW | MEDIUM"),
        ("--transport-mode",  "BUS | CAR | MOTORBIKE | RIDE_HAILING"),
        ("--spending-style",  "BALANCED | FRUGAL | SPENDER"),
        ("--work-style",      "HYBRID | NONE | ONSITE | PART_TIME | REMOTE"),
        ("--family-status",   "MARRIED | SINGLE"),
        ("--study-intensity", "COURSE_HEAVY | NORMAL"),
        ("--health-need",     "HIGH | LOW | NORMAL"),
    ]

    for _cmd, _required in [("create", True), ("update", True)]:
        _p = fp_sub.add_parser(_cmd, help=f"{'Create' if _cmd == 'create' else 'Update'} financial profile")
        for _flag, _help in _fp_fields:
            _p.add_argument(_flag, required=_required, help=_help)

    # ========================= BUDGETS =========================
    # Endpoint: /api/v1/budgets
    # Budget is per-category per-month. Use 'bulk' to set multiple at once.

    budget_p = sub.add_parser("budget", help="Manage monthly category budgets")
    budget_sub = budget_p.add_subparsers(dest="budget_command")
    budget_sub.required = True

    bgt_list_p = budget_sub.add_parser("list", help="List all budgets for a month")
    bgt_list_p.add_argument("--month", required=True, type=int, help="Month (1-12)")
    bgt_list_p.add_argument("--year",  required=True, type=int, help="Year (e.g. 2026)")

    bgt_get_p = budget_sub.add_parser("get", help="Get detail of one budget by ID")
    bgt_get_p.add_argument("--id", required=True, help="Budget UUID")

    bgt_create_p = budget_sub.add_parser("create", help="Create a single category budget")
    bgt_create_p.add_argument("--category",     required=True, help=f"Category: {', '.join(sorted(VALID_CATEGORIES))}")
    bgt_create_p.add_argument("--amount-limit", required=True, type=float, help="Budget limit amount")
    bgt_create_p.add_argument("--month",        required=True, type=int,   help="Month (1-12)")
    bgt_create_p.add_argument("--year",         required=True, type=int,   help="Year")

    bgt_bulk_p = budget_sub.add_parser("bulk", help="Create budgets for multiple categories at once")
    bgt_bulk_p.add_argument("--month", required=True, type=int, help="Month (1-12)")
    bgt_bulk_p.add_argument("--year",  required=True, type=int, help="Year")
    for _cat in sorted(VALID_CATEGORIES):
        bgt_bulk_p.add_argument(f"--{_cat.lower()}", type=float, help=f"Budget for {_cat}")

    bgt_update_p = budget_sub.add_parser("update", help="Update a budget's amountLimit or spent")
    bgt_update_p.add_argument("--id",           required=True,  help="Budget UUID")
    bgt_update_p.add_argument("--amount-limit", type=float,     help="New amount limit")
    bgt_update_p.add_argument("--spent",        type=float,     help="New spent amount")

    bgt_del_p = budget_sub.add_parser("delete", help="Delete a budget by ID")
    bgt_del_p.add_argument("--id", required=True, help="Budget UUID")

    budget_sub.add_parser("plan", help="Compute a deterministic next-month budget allocation plan (no AI round-trip)")

    # ========================= TRANSACTIONS =========================

    tx_p = sub.add_parser("transaction", help="Manage transactions")
    tx_sub = tx_p.add_subparsers(dest="transaction_command")
    tx_sub.required = True

    tx_add_p = tx_sub.add_parser("add")
    tx_add_p.add_argument("--amount",      required=True, type=float)
    tx_add_p.add_argument("--category",    required=True)
    tx_add_p.add_argument("--type",        required=True, help="INCOME or EXPENSE")
    tx_add_p.add_argument("--description", required=True)

    tx_lst_p = tx_sub.add_parser("list")
    tx_lst_p.add_argument("--page",     type=int, default=0)
    tx_lst_p.add_argument("--size",     type=int, default=10)
    tx_lst_p.add_argument("--category")
    tx_lst_p.add_argument("--type")

    tx_det_p = tx_sub.add_parser("detail")
    tx_det_p.add_argument("--id", required=True)

    tx_upd_p = tx_sub.add_parser("update")
    tx_upd_p.add_argument("--id",          required=True)
    tx_upd_p.add_argument("--amount",      type=float)
    tx_upd_p.add_argument("--category")
    tx_upd_p.add_argument("--type")
    tx_upd_p.add_argument("--description")

    tx_del_p = tx_sub.add_parser("delete")
    tx_del_p.add_argument("--id", required=True)

    tx_an_p = tx_sub.add_parser("analytics")
    tx_an_p.add_argument("--year",  required=True, type=int)
    tx_an_p.add_argument("--month", type=int)

    # ========================= PROJECTS =========================

    proj_p = sub.add_parser("project", help="Manage projects")
    proj_sub = proj_p.add_subparsers(dest="project_command")
    proj_sub.required = True

    pr_cr_p = proj_sub.add_parser("create")
    pr_cr_p.add_argument("--name",          required=True)
    pr_cr_p.add_argument("--target-amount", required=True, type=float)
    pr_cr_p.add_argument("--deadline",      required=True, help="YYYY-MM-DD")
    pr_cr_p.add_argument("--type",          default="PERSONAL")
    pr_cr_p.add_argument("--description")
    pr_cr_p.add_argument("--priority",      default="MEDIUM", help="LOW/MEDIUM/HIGH")
    pr_cr_p.add_argument("--currency",      default="VND")

    proj_sub.add_parser("list")

    pr_dt_p = proj_sub.add_parser("detail")
    pr_dt_p.add_argument("--id", required=True)

    pr_up_p = proj_sub.add_parser("update")
    pr_up_p.add_argument("--id",            required=True)
    pr_up_p.add_argument("--name")
    pr_up_p.add_argument("--description")
    pr_up_p.add_argument("--target-amount", type=float)
    pr_up_p.add_argument("--deadline")
    pr_up_p.add_argument("--priority")

    pr_dl_p = proj_sub.add_parser("delete")
    pr_dl_p.add_argument("--id", required=True)

    contrib_p = proj_sub.add_parser("contribution")
    contrib_sub = contrib_p.add_subparsers(dest="contribution_command")
    contrib_sub.required = True
    co_add_p = contrib_sub.add_parser("add")
    co_add_p.add_argument("--project-id", required=True)
    co_add_p.add_argument("--amount",     required=True, type=float)
    co_add_p.add_argument("--note")
    co_lst_p = contrib_sub.add_parser("list")
    co_lst_p.add_argument("--project-id", required=True)
    co_sum_p = contrib_sub.add_parser("summary")
    co_sum_p.add_argument("--project-id", required=True)

    member_p = proj_sub.add_parser("member")
    member_sub = member_p.add_subparsers(dest="member_command")
    member_sub.required = True
    mem_inv_p = member_sub.add_parser("invite")
    mem_inv_p.add_argument("--project-id", required=True)
    mem_inv_p.add_argument("--email",      required=True)
    mem_acc_p = member_sub.add_parser("accept")
    mem_acc_p.add_argument("--project-id", required=True)
    mem_rem_p = member_sub.add_parser("remove")
    mem_rem_p.add_argument("--project-id", required=True)
    mem_rem_p.add_argument("--user-id",    required=True)

    track_p = proj_sub.add_parser("tracking")
    track_sub = track_p.add_subparsers(dest="tracking_command")
    track_sub.required = True
    tr_cr_p = track_sub.add_parser("create")
    tr_cr_p.add_argument("--project-id",   required=True)
    tr_cr_p.add_argument("--money-saved",  required=True, type=float)
    tr_cr_p.add_argument("--current-month",required=True, type=int)
    tr_gt_p = track_sub.add_parser("get")
    tr_gt_p.add_argument("--project-id", required=True)
    tr_up_p = track_sub.add_parser("update")
    tr_up_p.add_argument("--project-id",    required=True)
    tr_up_p.add_argument("--money-saved",   type=float)
    tr_up_p.add_argument("--current-month", type=int)
    tr_dl_p = track_sub.add_parser("delete")
    tr_dl_p.add_argument("--project-id", required=True)
    tr_hi_p = track_sub.add_parser("history")
    tr_hi_p.add_argument("--project-id", required=True)

    # ========================= AI (OCR / ASR / classification) =========================
    # Talks to the smartMoney_AI microservice (default http://localhost:8000,
    # override with AI_BASE_URL) — separate from the Spring Boot backend, no login needed.

    ai_p = sub.add_parser("ai", help="OCR a receipt, transcribe a voice note, or classify spending text")
    ai_sub = ai_p.add_subparsers(dest="ai_command")
    ai_sub.required = True

    ai_proc_p = ai_sub.add_parser("process", help="OCR an image or transcribe a voice file into raw text")
    ai_proc_p.add_argument("--file", required=True, help="Path to a local image or audio file")
    ai_proc_p.add_argument("--type", required=True, choices=["image", "voice"], help="Input type")

    ai_cls_p = ai_sub.add_parser("classify", help="Classify spending text into a category")
    ai_cls_p.add_argument("--text", required=True, help="Free-form spending description")

    ai_ext_p = ai_sub.add_parser("extract", help="process + classify in one step")
    ai_ext_p.add_argument("--file", required=True, help="Path to a local image or audio file")
    ai_ext_p.add_argument("--type", required=True, choices=["image", "voice"], help="Input type")

    # ========================= AGENT (workflow runner) =========================

    agent_p = sub.add_parser(
        "agent",
        help="Run a user-requested workflow as an agent (logs, brainstorm trail, "
             "result files, live HTTP stream)",
    )
    agent_sub = agent_p.add_subparsers(dest="agent_command")
    agent_sub.required = True

    agent_sub.add_parser("list", help="List built-in playbooks")

    ag_show_p = agent_sub.add_parser(
        "show", help="Print a playbook definition (JSON) — pipe to a file to customize")
    ag_show_p.add_argument("name")

    ag_run_p = agent_sub.add_parser("run", help="Execute a built-in playbook or a JSON file")
    ag_run_p.add_argument("playbook", help="Built-in name (see 'agent list') or path to .json")
    ag_run_p.add_argument("--param", action="append", default=[], metavar="KEY=VALUE",
                          help="Playbook parameter, repeatable (e.g. --param name='Quỹ Tết')")
    ag_run_p.add_argument("--out", default="smartmoney_runs", help="Output root directory")
    ag_run_p.add_argument("--dry-run", action="store_true",
                          help="Resolve steps and write logs without calling the backend")
    ag_run_p.add_argument("--stream-port", type=int, metavar="PORT",
                          help="Host a live SSE stream at http://127.0.0.1:PORT/events")
    ag_run_p.add_argument("--stream-url", metavar="URL",
                          help="POST each run event as NDJSON to this collector URL")

    # ========================= PARSE =========================

    args = parser.parse_args()
    api  = SmartMoneyAPI(BASE_URL)
    saved_token = load_token()
    if saved_token:
        api.set_token(saved_token)

    # ========================= AUTH HANDLERS =========================

    if args.command == "login":
        import importlib.util as _ilu
        _auth_path = Path(__file__).resolve().parent.parent.parent / "mcp_server" / "auth.py"
        _spec = _ilu.spec_from_file_location("auth", _auth_path)
        _auth = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_auth)
        pretty(_auth.login())

    elif args.command == "logout":
        data = api.logout()
        clear_token()
        pretty(data)

    elif args.command == "register":
        pretty(api.register(fullname=args.fullname, email=args.email, password=args.password, avatar_path=args.avatar))

    elif args.command == "verify-email":
        pretty(api.verify_email(args.email, args.otp))

    elif args.command == "forgot":
        pretty(api.forgot_password(args.email))

    elif args.command == "verify-otp":
        pretty(api.verify_otp(args.email, args.otp))

    elif args.command == "reset-password":
        pretty(api.reset_password(new_password=args.new_password, reset_token=args.reset_token))

    elif args.command == "google-login":
        data = api.google_login(args.id_token)
        if data.get("success"):
            save_token(data["data"]["accessToken"])
        pretty(data)

    elif args.command == "profile":
        pretty(api.me())

    elif args.command == "update-profile":
        pretty(api.update_profile(fullname=args.fullname, phone=args.phone, avatar_path=args.avatar))

    elif args.command == "notification":
        if args.notification_command == "enable":
            pretty(api.enable_notification())
        elif args.notification_command == "disable":
            pretty(api.disable_notification())
        elif args.notification_command == "status":
            pretty(api.notification_status())

    # ========================= INCOME HANDLERS =========================

    elif args.command == "income":
        if args.income_command == "show":
            pretty(api.get_user_income())

        elif args.income_command == "create":
            ok, err = IncomeValidator.validate(args.net_income, args.usable_income, args.currency)
            if not ok:
                print(err, file=sys.stderr); sys.exit(1)
            pretty(api.create_user_income(
                net_income=args.net_income,
                usable_income=args.usable_income,
                currency=args.currency,
                calculation_note=args.note,
                auto_invest_surplus=args.auto_invest if args.auto_invest else None,
            ))

        elif args.income_command == "update":
            ok, err = IncomeValidator.validate_update(args.net_income, args.usable_income, args.currency)
            if not ok:
                print(err, file=sys.stderr); sys.exit(1)
            pretty(api.update_user_income(
                net_income=args.net_income,
                usable_income=args.usable_income,
                currency=args.currency,
                calculation_note=args.note,
            ))

        elif args.income_command == "delete":
            pretty(api.delete_user_income())

    # ========================= FINANCIAL PROFILE HANDLERS =========================

    elif args.command == "financial-profile":
        if args.fp_command == "show":
            pretty(api.get_financial_profile())

        elif args.fp_command == "enums":
            print(FinancialProfileValidator.enum_help())

        elif args.fp_command == "delete":
            pretty(api.delete_financial_profile())

        elif args.fp_command in ("create", "update"):
            ok, err = FinancialProfileValidator.validate(
                role=args.role,
                living_status=args.living_status,
                income_level=args.income_level,
                transport_mode=args.transport_mode,
                spending_style=args.spending_style,
                work_style=args.work_style,
                family_status=args.family_status,
                study_intensity=args.study_intensity,
                health_need=args.health_need,
            )
            if not ok:
                print(err, file=sys.stderr); sys.exit(1)

            fn = api.create_financial_profile if args.fp_command == "create" else api.update_financial_profile
            pretty(fn(
                role=args.role,
                living_status=args.living_status,
                income_level=args.income_level,
                transport_mode=args.transport_mode,
                spending_style=args.spending_style,
                work_style=args.work_style,
                family_status=args.family_status,
                study_intensity=args.study_intensity,
                health_need=args.health_need,
            ))

    # ========================= BUDGET HANDLERS =========================

    elif args.command == "budget":
        if args.budget_command == "list":
            pretty(api.list_budgets(month=args.month, year=args.year))

        elif args.budget_command == "get":
            pretty(api.get_budget(args.id))

        elif args.budget_command == "create":
            ok, err = BudgetValidator.validate_single(args.category, args.amount_limit, args.month, args.year)
            if not ok:
                print(err, file=sys.stderr); sys.exit(1)
            pretty(api.create_budget(category=args.category, amount_limit=args.amount_limit, month=args.month, year=args.year))

        elif args.budget_command == "bulk":
            budgets = []
            for cat in sorted(VALID_CATEGORIES):
                val = getattr(args, cat.lower(), None)
                if val is not None:
                    budgets.append({"category": cat, "amountLimit": val})
            if not budgets:
                print(f"❌ Provide at least one category. Flags: {', '.join('--' + c.lower() for c in sorted(VALID_CATEGORIES))}", file=sys.stderr)
                sys.exit(1)
            ok, err = BudgetValidator.validate_bulk(budgets, args.month, args.year)
            if not ok:
                print(err, file=sys.stderr); sys.exit(1)
            # Warn if total exceeds usable income
            income_data = api.get_user_income()
            usable = None
            if income_data.get("success"):
                usable = income_data.get("data", {}).get("usableIncome")
            warning = BudgetValidator.over_allocation_warning(budgets, usable)
            if warning:
                print(warning, file=sys.stderr)
            pretty(api.create_bulk_budgets(budgets=budgets, month=args.month, year=args.year))

        elif args.budget_command == "update":
            ok, err = BudgetValidator.validate_update(args.amount_limit, args.spent)
            if not ok:
                print(err, file=sys.stderr); sys.exit(1)
            pretty(api.update_budget(budget_id=args.id, amount_limit=args.amount_limit, spent=args.spent))

        elif args.budget_command == "delete":
            pretty(api.delete_budget(args.id))

        elif args.budget_command == "plan":
            pretty(api.compute_budget_allocation())

    # ========================= TRANSACTION HANDLERS =========================

    elif args.command == "transaction":
        if args.transaction_command == "add":
            pretty(api.create_transaction(amount=args.amount, category=args.category, transaction_type=args.type, description=args.description))
        elif args.transaction_command == "list":
            pretty(api.list_transactions(page=args.page, size=args.size, category=args.category, transaction_type=args.type))
        elif args.transaction_command == "detail":
            pretty(api.get_transaction(args.id))
        elif args.transaction_command == "update":
            pretty(api.update_transaction(transaction_id=args.id, amount=args.amount, category=args.category, transaction_type=args.type, description=args.description))
        elif args.transaction_command == "delete":
            pretty(api.delete_transaction(args.id))
        elif args.transaction_command == "analytics":
            pretty(api.analytics(year=args.year, month=args.month))

    # ========================= PROJECT HANDLERS =========================

    elif args.command == "project":
        if args.project_command == "create":
            user_me = api.me()
            user_projects = api.list_projects() if user_me.get("success") else None
            user_income = user_me.get("data", {}).get("userIncome") if user_me.get("success") else None
            is_valid, error_msg = ProjectValidator.validate_create_project(
                name=args.name, target_amount=args.target_amount, deadline_str=args.deadline,
                priority=args.priority.upper(), description=args.description, currency=args.currency,
                active_projects=user_projects.get("data", []) if user_projects and user_projects.get("success") else [],
                user_income=user_income,
            )
            if not is_valid:
                ProjectValidator.print_validation_error(error_msg)
                suggestions = ProjectValidator.suggest_fix({"error": error_msg})
                if suggestions:
                    print(f"\n💡 Suggestions:\n{suggestions}", file=sys.stderr)
                sys.exit(1)
            result = api.create_project(name=args.name, target_amount=args.target_amount, deadline=args.deadline, type=args.type, description=args.description, priority=args.priority, currency=args.currency)
            if not result.get("success"):
                error_code = result.get("errorCode", "UNKNOWN")
                error_message = result.get("message", "Unknown error")
                friendly = {
                    "PROJECT_PERMISSION_DENIED": "❌ Permission denied. Invalid actor ID.",
                    "PROJECT_USER_INCOME_REQUIRED": "❌ Income not set. Run: smartmoney income create --net-income <amount> --usable-income <amount>",
                    "PROJECT_MAX_ACTIVE_REACHED": "❌ Maximum 3 active projects reached.",
                    "PROJECT_ACTIVE_PRIORITY_CONFLICT": f"❌ Priority conflict. {error_message}",
                    "PROJECT_INVALID_DEADLINE": f"❌ Invalid deadline. {error_message}",
                }
                print(friendly.get(error_code, f"❌ Error: {error_message}"), file=sys.stderr)
                sys.exit(1)
            pretty(result)

        elif args.project_command == "list":
            pretty(api.list_projects())
        elif args.project_command == "detail":
            pretty(api.get_project_detail(args.id))
        elif args.project_command == "update":
            pretty(api.update_project(project_id=args.id, name=args.name, description=args.description, target_amount=args.target_amount, deadline=args.deadline, priority=args.priority))
        elif args.project_command == "delete":
            pretty(api.delete_project(args.id))

        elif args.project_command == "contribution":
            if args.contribution_command == "add":
                pretty(api.add_project_contribution(project_id=args.project_id, amount=args.amount, note=args.note))
            elif args.contribution_command == "list":
                pretty(api.list_project_contributions(args.project_id))
            elif args.contribution_command == "summary":
                pretty(api.get_project_contribution_summary(args.project_id))

        elif args.project_command == "member":
            if args.member_command == "invite":
                pretty(api.invite_project_member(project_id=args.project_id, email=args.email))
            elif args.member_command == "accept":
                pretty(api.accept_project_invite(args.project_id))
            elif args.member_command == "remove":
                pretty(api.remove_project_member(project_id=args.project_id, user_id=args.user_id))

        elif args.project_command == "tracking":
            if args.tracking_command == "create":
                pretty(api.create_project_tracking(project_id=args.project_id, money_saved=args.money_saved, current_month=args.current_month))
            elif args.tracking_command == "get":
                pretty(api.get_project_tracking(args.project_id))
            elif args.tracking_command == "update":
                pretty(api.update_project_tracking(project_id=args.project_id, money_saved=args.money_saved, current_month=args.current_month))
            elif args.tracking_command == "delete":
                pretty(api.delete_project_tracking(args.project_id))
            elif args.tracking_command == "history":
                pretty(api.get_project_history(args.project_id))

    # ========================= AI HANDLERS =========================

    elif args.command == "ai":
        ai_client = SmartMoneyAIClient(AI_BASE_URL)

        if args.ai_command == "process":
            pretty(ai_client.process_file(args.file, args.type))

        elif args.ai_command == "classify":
            pretty(ai_client.classify_text(args.text))

        elif args.ai_command == "extract":
            extraction = ai_client.process_file(args.file, args.type)
            if not extraction.get("success"):
                pretty(extraction)
            else:
                extraction_data = extraction.get("data") or {}
                if extraction_data.get("error"):
                    pretty({"success": False, "error": extraction_data["error"]})
                else:
                    text = extraction_data.get("text", "")
                    result = {"text": text, "category": None, "confidence": None}
                    if text.strip():
                        classification = ai_client.classify_text(text)
                        if classification.get("success"):
                            class_data = classification.get("data") or {}
                            result["category"] = class_data.get("category")
                            result["confidence"] = class_data.get("confidence")
                        else:
                            result["classification_error"] = classification.get("error")
                    pretty({"success": True, "data": result})


    elif args.command == "agent":
        from .agent import AgentRunner, AgentError, BUILTIN_PLAYBOOKS, load_playbook
        from .agent.stream import SseStreamServer, HttpPostSink, MultiSink

        if args.agent_command == "list":
            pretty([
                {"name": wf["name"], "description": wf.get("description", ""),
                 "params": list((wf.get("params") or {}).keys())}
                for wf in BUILTIN_PLAYBOOKS.values()
            ])

        elif args.agent_command == "show":
            try:
                pretty(load_playbook(args.name))
            except AgentError as exc:
                pretty({"success": False, "error": str(exc)})
                sys.exit(1)

        elif args.agent_command == "run":
            try:
                playbook = load_playbook(args.playbook)
                params = {}
                for kv in args.param:
                    if "=" not in kv:
                        raise AgentError(f"--param must be KEY=VALUE, got '{kv}'")
                    key, value = kv.split("=", 1)
                    params[key.strip()] = value.strip()

                sinks = []
                if args.stream_port:
                    sse = SseStreamServer(port=args.stream_port)
                    sinks.append(sse)
                    sys.stderr.write(json.dumps({"stream_url": sse.url}) + "\n")
                if args.stream_url:
                    sinks.append(HttpPostSink(args.stream_url))
                sink = MultiSink(*sinks) if sinks else None

                result = AgentRunner(api, out_root=args.out, sink=sink).run(
                    playbook, params=params, dry_run=args.dry_run)
                pretty(result)
                if result["status"] != "SUCCESS":
                    sys.exit(1)
            except AgentError as exc:
                pretty({"success": False, "error": str(exc)})
                sys.exit(1)


if __name__ == "__main__":
    main()