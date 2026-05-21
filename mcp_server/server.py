import subprocess
import json
import sys
from mcp.server.fastmcp import FastMCP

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