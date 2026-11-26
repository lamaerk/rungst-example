"""Subscribe to Rungst callouts, optionally filtered by token mint."""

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


def print_callout(callout):
    """Print the fields shown by the Rust example."""
    created_at = callout["createdAt"]
    try:
        time = datetime.fromtimestamp(created_at / 1000, tz=timezone.utc).isoformat()
    except (OverflowError, OSError, ValueError):
        time = str(created_at)
    handle = callout.get("handle")
    trader = callout.get("trader")
    author = ("@" + handle.lstrip("@")) if handle else (
        trader if trader and len(trader) <= 12 else
        trader[:4] + "…" + trader[-4:] if trader else "unknown"
    )
    print(f"{time} | {callout['terminal']} | {author} | "
          f"{callout.get('symbol') or '?'} | {callout['thesis']}", flush=True)


async def subscribe(mint):
    """Connect and consume messages until the connection closes."""
    async with connect(URL) as socket:
        command = {"action": "subscribeCallouts", "chain": "solana"}
        if mint is not None:
            command["mint"] = mint
        await socket.send(json.dumps(command))
        async for message in socket:
            if not isinstance(message, str):
                continue
            value = json.loads(message)
            if not isinstance(value, dict):
                print("Ignoring an invalid callout: expected an object", file=sys.stderr)
                continue
            if value.get("type") == "subscribed":
                print("Subscribed; waiting for callouts…", file=sys.stderr)
            elif value.get("type") == "error":
                raise SubscriptionError(f"Rungst error: {value}")
            elif "type" not in value:
                try:
                    print_callout(value)
                except (KeyError, TypeError, AttributeError) as error:
                    print(f"Ignoring an invalid callout: {error}", file=sys.stderr)


async def main(mint):
    while True:
        try:
            await subscribe(mint)
            print("Disconnected; reconnecting in 5 seconds…", file=sys.stderr)
        except SubscriptionError:
            raise
        except (OSError, WebSocketException, json.JSONDecodeError) as error:
            print(f"Connection ended: {error}", file=sys.stderr)
            print("Reconnecting in 5 seconds…", file=sys.stderr)
        await asyncio.sleep(5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mint", nargs="?", help="optional Solana token mint filter")
    args = parser.parse_args()
    try:
        asyncio.run(main(args.mint))
    except KeyboardInterrupt:
        pass
    except SubscriptionError as error:
        print(error, file=sys.stderr)
        sys.exit(1)
