"""Transaction tools — CRUD + analytics."""

from ..core import mcp, run, api


@mcp.tool()
async def create_transaction(
    amount: float,
    category: str,
    transaction_type: str,
    description: str,
) -> dict:
    """
    Create a new transaction (income or expense).
    transaction_type: INCOME or EXPENSE.
    category: OTHER | CLOTHING | UTILITIES | TRANSPORTATION | FOOD
             | ENTERTAINMENT | HEALTH | SHOPPING | EDUCATION.
    """
    return await run(lambda: api().create_transaction(
        amount=amount, category=category,
        transaction_type=transaction_type, description=description,
    ))


@mcp.tool()
async def list_transactions(
    page: int = 0,
    size: int = 10,
    category: str = None,
    transaction_type: str = None,
) -> dict:
    """
    List transactions with optional filters.
    category: same values as create_transaction.
    transaction_type: INCOME or EXPENSE.
    """
    return await run(lambda: api().list_transactions(
        page=page, size=size, category=category, transaction_type=transaction_type,
    ))


@mcp.tool()
async def get_transaction(transaction_id: str) -> dict:
    """Get details of a specific transaction by ID."""
    return await run(lambda: api().get_transaction(transaction_id))


@mcp.tool()
async def update_transaction(
    transaction_id: str,
    amount: float = None,
    category: str = None,
    transaction_type: str = None,
    description: str = None,
) -> dict:
    """Update an existing transaction. All fields except transaction_id are optional."""
    return await run(lambda: api().update_transaction(
        transaction_id=transaction_id, amount=amount, category=category,
        transaction_type=transaction_type, description=description,
    ))


@mcp.tool()
async def delete_transaction(transaction_id: str) -> dict:
    """Delete a transaction by ID."""
    return await run(lambda: api().delete_transaction(transaction_id))


@mcp.tool()
async def transaction_analytics(year: int, month: int = None) -> dict:
    """
    Get transaction analytics for a year, optionally filtered to one month.
    month: 1-12 (optional). If omitted, returns full-year breakdown.
    """
    return await run(lambda: api().analytics(year=year, month=month))
