import click
from cli_anything_smartmoney.api_client import SmartMoneyClient

client = SmartMoneyClient()

@click.group()
def cli():
    """CLI Anything - Smart Money"""
    pass

# ===== AUTH =====
@cli.command()
@click.option("--email", required=True)
@click.option("--password", required=True)
def login(email, password):
    try:
        res = client.login(email, password)
        click.echo(res["message"])
    except Exception as e:
        click.echo(f"Login failed: {str(e)}")

# ===== TRANSACTION =====
@cli.group()
def transaction():
    """Manage transactions"""
    pass

@transaction.command("add")
@click.option("--amount", required=True, type=float)
@click.option("--category", required=True)
@click.option("--type", required=True)
@click.option("--description", default="")
@click.option("--date", default=None)
def add_transaction(amount, category, type, description, date):
    res = client.create_transaction(amount, category, type, description, date)
    click.echo(res)

@transaction.command("list")
def list_transactions():
    res = client.get_transactions()
    click.echo(res)

if __name__ == "__main__":
    cli()