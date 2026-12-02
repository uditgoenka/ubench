# Fast path: one hot function in Rust

Optional. For work where speed is a requirement and a strict check exists: scoring loops, evaluators, parsers, numeric kernels that run millions of times.

**Ask the user every time**, before any Rust is written. One yes covers one function. Say what you measured, what you would port, the build step it adds and how to switch it off. No measured hot spot, no offer.

## What can be ported

Only a pure function: top level, same output for the same input, plain data in and out. No I/O, no clock, no random, no shared state. Everything else stays where it is.

## The loop

1. **Profile** with the user's real run command. Skip any function under 2% of the run. Port the top one only.
2. **Record** up to 500 real calls from that run: inputs and outputs. Use made-up values of the same shape when the data is private. Every fifth call is held out: the port is never tuned on it.
3. **Port** with the same meaning, not the same text. Watch text length (code points or UTF-16 units), integer width and overflow, float order, rounding, sort stability, map order and every error case. Keep the names. `cargo check`.
4. **Replay** on a release build: all recorded calls, the held out ones, and edge cases (NaN, both infinities, -0.0, empty input, non-ASCII text, inputs larger than any recorded). Every output must match exactly. A mismatch is a bug in the port: never edit the recordings.
5. **Enable** only when every call matches and the port is not slower per call. The crossing cost can eat the gain on small inputs. Bench the whole app, with an A/A run (old against old) first to learn the noise. A gain inside the noise is no gain.
6. **Tell the user**: the end-to-end gain, the per-call gain, the build step added, and how to switch it off (an environment switch that runs the original). The original stays in the repo as the reference.

## Wiring

Python: PyO3. Node: napi-rs. Anything else: one C entry point. Run Cargo the way the repo already does.

## Under the score keeper

The replay is the check: `--check "REPLAY" --score "mismatches: (\d+)" --ran "calls: (\d+)" --lock RECORDINGS --holdout "HELD_OUT_REPLAY"`. `climb.py holdout NAME` must pass before `PROVEN`. Speed is a second climb with `--direction max --runs 5`.
