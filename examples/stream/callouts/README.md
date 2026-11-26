# Callouts

Subscribe to live Solana callouts and print their creation time (UTC), source terminal, author handle (or shortened wallet address), token symbol, and thesis. Examples are available in [Rust](rust/) and [Python](python/).

## Run

Register the public IP address of the machine running the example in your Rungst account. Then choose a language and run from the repository root with a token mint address:

### Rust

Install [Rust](https://www.rust-lang.org/tools/install), then run:

```sh
cargo run -p callouts -- 9FVtH4mtQt94ZpYR9xzZL8w65oM3G3AfE6G7ZCM3pump
```

### Python

With Python 3.9 or newer, create a virtual environment and install the dependency:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r ./python/requirements.txt
python ./python/main.py 9FVtH4mtQt94ZpYR9xzZL8w65oM3G3AfE6G7ZCM3pump
```

Paid plans can omit the address to receive all callouts. The Free Trial requires a mint filter. This example address illustrates the format and may have no activity. Press Ctrl+C to stop.

The WebSocket is authorized by your registered IP; it does not require an API key or an environment file. Each open connection consumes credits, even while idle. Both examples reconnect and resubscribe after a disconnect; missed callouts are not replayed. Subscription errors are printed and stop the program so they can be corrected.

See the [Rungst callouts documentation](https://docs.rungst.com/streams/callouts) for message fields and subscription details.

## Environment variables

None. The stream uses registered IP authorization.
