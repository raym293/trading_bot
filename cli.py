from __future__ import annotations

import os

import typer
from dotenv import load_dotenv

from bot.logging_config import configure_logging


app = typer.Typer(help="Binance Futures testnet trading bot.")


@app.callback()
def main() -> None:
    """Binance Futures testnet trading bot."""


@app.command("place-order")
def place_order_command(
    symbol: str = typer.Option(..., "--symbol"),
    side: str = typer.Option(..., "--side"),
    order_type: str = typer.Option(..., "--type"),
    quantity: str = typer.Option(..., "--quantity"),
    price: str | None = typer.Option(None, "--price"),
    verbosity: int = typer.Option(1, "--verbosity", min=0, max=2),
) -> None:
    configure_logging(verbosity)

    from bot import validators
    from bot.client import APIError, BinanceFuturesClient
    from bot.orders import place_order as submit_order

    load_dotenv()

    try:
        validators.validate_order_input(symbol, side, order_type, quantity, price)
        client = BinanceFuturesClient(
            api_key=os.getenv("BINANCE_API_KEY", ""),
            api_secret=os.getenv("BINANCE_API_SECRET", ""),
        )
        response = submit_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
    except (ValueError, APIError) as exc:
        typer.echo(f"Order failed: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(f"Order placed successfully: orderId={response['orderId']}")


if __name__ == "__main__":
    app()
