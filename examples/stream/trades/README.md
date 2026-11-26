# Trades

Print live trades as `time (UTC) | terminal | @handle | side | token mint | USD amount`. When a handle is unavailable, the trader's shortened wallet address is shown. USD amounts can be unavailable. Examples are available in [Rust](rust/) and [Python](python/).

## Run

Register the running machine's public IP in your Rungst account. From the repository root, choose a language and run with a trader or token mint filter.

### Rust

Install [Rust](https://www.rust-lang.org/tools/install), then run:

```sh
cargo run -p trades -- --trader 11111111111111111111111111111111
cargo run -p trades -- --mint TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA
```

### Python

With Python 3.9 or newer, from the `examples/stream/trades` directory, create a virtual environment and install the dependency:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r ./python/requirements.txt
python ./python/main.py --trader 11111111111111111111111111111111
python ./python/main.py --mint TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA
```

These example addresses illustrate the format and may have no activity. Free Trial subscriptions require a filter; paid plans can omit it. Press Ctrl+C to stop.

The connection uses registered IP authorization, consumes credits even when idle, and resubscribes after disconnects. Missed trades are not replayed. Subscription errors stop the program so they can be corrected. See the [trade stream documentation](https://docs.rungst.com/streams/trades) for details.

## Environment variables

None. The stream uses registered IP authorization.
