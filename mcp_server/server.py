import subprocess
import json
import sys
from mcp.server.fastmcp import FastMCP

# Import validators for constraint checking
sys.path.insert(0, r"C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI\agent-harness")
from cli_anything_smartmoney.validators import ProjectValidator

mcp = FastMCP("smartmoney")


def run_cli(args: list):
    result = subprocess.run(
        [sys.executable, "-m", "cli_anything_smartmoney.cli"] + args,
        capture_output=True,
        text=True,
        cwd=r"C:\Users\ASUS\Documents\GitHub\SMART-MONEY-CLI"
    )

    try:
        return json.loads(result.stdout)
    except Exception:
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode
        }


@mcp.tool()
def check_project_constraints(
    name: str,
    target_amount: float,
    deadline: str,
    priority: str = "MEDIUM",
    currency: str = "VND",
    description: str = None
):
    """
    Check if project parameters meet backend constraints BEFORE submission.
    Returns validation status and helpful error messages for agent decision-making.
    """
    # Get current user state for accurate validation
    user_data = run_cli(["profile"])
    projects_data = run_cli(["project", "list"])
    
    active_projects = []
    user_income = None
    
    if user_data.get("success"):
        user_income = user_data.get("data", {}).get("userIncome")
    
    if projects_data.get("success"):
        active_projects = projects_data.get("data", [])
    
    # Validate
    is_valid, error_message = ProjectValidator.validate_create_project(
        name=name,
        target_amount=target_amount,
        deadline_str=deadline,
        priority=priority.upper(),
        description=description,
        currency=currency,
        active_projects=active_projects,
        user_income=user_income,
    )
    
    return {
        "valid": is_valid,
        "error": error_message,
        "constraints": {
            "max_active_projects": ProjectValidator.MAX_ACTIVE_PROJECTS,
            "max_deadline_months": ProjectValidator.MAX_DEADLINE_MONTHS,
            "max_project_name_length": ProjectValidator.MAX_PROJECT_NAME_LENGTH,
            "max_description_length": ProjectValidator.MAX_DESCRIPTION_LENGTH,
            "current_active_projects": len([p for p in active_projects if p.get("status") == "ACTIVE"]),
        }
    }


@mcp.tool()
def create_transaction(
    amount: float,
    category: str,
    transaction_type: str,
    description: str
):
    return run_cli([
        "transaction", "add",
        "--amount", str(amount),
        "--category", category,
        "--type", transaction_type,
        "--description", description
    ])


@mcp.tool()
def list_transactions():
    return run_cli(["transaction", "list"])


if __name__ == "__main__":
    mcp.run(transport="stdio")