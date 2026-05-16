from mcp.server.fastmcp import FastMCP
from cli_anything_smartmoney.api_client import SmartMoneyClient

mcp = FastMCP("smartmoney")

client = SmartMoneyClient()


# ===== AUTH =====

@mcp.tool()
def login(email: str, password: str):
    """
    Login to SmartMoney.
    """

    return client.login(email, password)


# ===== TRANSACTIONS =====

@mcp.tool()
def add_expense(
    amount: float,
    category: str,
    description: str = ""
):
    """
    Add expense transaction.
    """

    return client.create_transaction(
        amount=amount,
        category=category,
        type_="EXPENSE",
        description=description
    )


@mcp.tool()
def add_income(
    amount: float,
    category: str,
    description: str = ""
):
    """
    Add income transaction.
    """

    return client.create_transaction(
        amount=amount,
        category=category,
        type_="INCOME",
        description=description
    )


@mcp.tool()
def list_transactions():
    """
    Get all transactions.
    """

    return client.get_transactions()


if __name__ == "__main__":
    mcp.run()