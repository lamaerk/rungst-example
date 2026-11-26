"""Subscribe to Rungst trades, optionally filtered by mint or trader."""

import argparse
import asyncio
from datetime import datetime, timezone
import json
import sys

from websockets.asyncio.client import connect
from websockets.exceptions import WebSocketException

URL = "wss://api.rungst.com/v1/"


class SubscriptionError(Exception):
    """A subscription error that requires user action."""


def print_trade(trade):
    """Print the fields shown by the Rust example."""
    block_time = trade["blockTime"]
    try:
        time = datetime.fromtimestamp(block_time, tz=timezone.utc).isoformat()
    except (OverflowError, OSError, ValueError):
        time = str(block_time)
    handle = trade.get("handle")
    trader = trade["trader"]
    author = ("@" + handle.lstrip("@")) if handle else (
        trader if len(trader) <= 12 else trader[:4] + "…" + trader[-4:]
    )
    side = trade["side"]
    mint = trade["tokenOut" if side == "buy" else "tokenIn"]["mint"]
    usd = trade.get("amountUsd")
    amount = f"${usd:.2f}" if usd is not None else "USD unavailable"
    print(f"{time} | {trade['terminal']} | {author} | {side} | {mint} | {amount}",
          flush=True)


async def subscribe(filter_kind, address):
    """Connect and consume messages until the connection closes."""
    async with connect(URL) as socket:
        command = {"action": "subscribe", "chain": "solana"}
        if filter_kind is not None:
            command[filter_kind] = address
        await socket.send(json.dumps(command))
        async for message in socket:
            if not isinstance(message, str):
                continue
            value = json.loads(message)
            if not isinstance(value, dict):
                print("Ignoring an invalid trade: expected an object", file=sys.stderr)
                continue
            if value.get("type") == "subscribed":
                print("Subscribed; waiting for trades…", file=sys.stderr)
            elif value.get("type") == "error":
                raise SubscriptionError(f"Rungst error: {value}")
            elif "type" not in value:
                try:
                    print_trade(value)
                except (KeyError, TypeError, AttributeError, ValueError) as error:
                    print(f"Ignoring an invalid trade: {error}", file=sys.stderr)


async def main(filter_kind, address):
    while True:
        try:
            await subscribe(filter_kind, address)
            print("Disconnected; reconnecting in 5 seconds…", file=sys.stderr)
        except SubscriptionError:
            raise
        except (OSError, WebSocketException, json.JSONDecodeError) as error:
            print(f"Connection ended: {error}", file=sys.stderr)
            print("Reconnecting in 5 seconds…", file=sys.stderr)
        await asyncio.sleep(5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    filters = parser.add_mutually_exclusive_group()
    filters.add_argument("--mint", help="Solana token mint filter")
    filters.add_argument("--trader", help="Solana trader address filter")
    args = parser.parse_args()
    filter_kind = "mint" if args.mint is not None else "trader" if args.trader is not None else None
    address = args.mint if filter_kind == "mint" else args.trader
    try:
        asyncio.run(main(filter_kind, address))
    except KeyboardInterrupt:
        pass
    except SubscriptionError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
