# REAPER CLI Bridge

A small, dependency-free command bridge for controlling an already-running REAPER instance from a shell or agent. The tested target is REAPER 7.79 on Linux. One deferred ReaScript stays resident inside the intended REAPER process, and repeated CLI calls are accepted only when they keep reporting that same process identity.

## Why a resident bridge

A one-shot `reaper -nonewinst script.lua` call can execute a script without proving it reached the user's visible DAW. In the validated Linux workspace, `-nonewinst` could start a temporary empty REAPER process even while the 12-track production project remained open in another process. That is dangerous because the command *runs* while the wrong project is active.

This bridge therefore certifies identity instead of trusting launch intent. Every JSON response includes:

- a resident `session_id`;
- the actual `reaper_pid` read from `/proc/self/stat` inside REAPER;
- the active project path and track count;
- `bridge_root` and `runtime_root`, proving where the resident is serving requests from.

## Launch design

The real resident script stays at:

`reference/reaper_cli_bridge.lua`

`bin/reaper-cli-bootstrap` installs a tiny generated wrapper into the running REAPER resource `Scripts` directory. That wrapper contains only an absolute `dofile()` back to the repository resident plus a loader error log. Because Lua loads the resident from its original path, the resident resolves `.runtime/` beside this checkout rather than beside the generated wrapper.

Bootstrap deliberately does **not** auto-launch the wrapper with `reaper -nonewinst`. If the bridge is not resident yet, bootstrap prepares the wrapper and reports its exact path. Load and run that wrapper once from the existing REAPER Action List. Subsequent bootstrap calls certify and reuse the live resident session.

## Layout

- `bin/reaper-cli` - machine-friendly JSON client.
- `bin/reaper-cli-bootstrap` - installs the wrapper, then certifies resident identity.
- `reference/reaper_cli_bridge.lua` - persistent REAPER-side command server.
- `reference/reaper_cli_bridge_loader.lua` - documentation template for the generated wrapper.
- `tests/test_protocol.py` - offline protocol checks.
- `tests/integration.py` - live identity and cursor continuity proof.
- `proof/` - generated live certification evidence.

## Requirements

- Linux
- Python 3
- REAPER 7.79 or a compatible REAPER build
- an already-running REAPER process

The bootstrap refuses to spawn a new DAW instance.

## Start the bridge

Prepare or verify:

```bash
export REAPER_BIN=/path/to/REAPER/reaper   # optional when auto-discovery works
bin/reaper-cli-bootstrap
```

If `ok` is `false` and `prepared` is `true`, open the existing REAPER instance and load the reported `loader_script` once:

1. Open **Actions > Show action list** (`?`).
2. Choose **New action... > Load ReaScript...**.
3. Select the reported `cli-bridge-reaper-loader.lua`.
4. Run that action once.
5. Run `bin/reaper-cli-bootstrap` again.

A successful bootstrap returns three repeated ping samples with the same resident session and REAPER PID, plus the repository and runtime roots.

## Commands

```bash
bin/reaper-cli status
bin/reaper-cli ping
bin/reaper-cli transport play
bin/reaper-cli transport pause
bin/reaper-cli transport stop
bin/reaper-cli transport goto-start
bin/reaper-cli cursor get
bin/reaper-cli cursor set 1.234
bin/reaper-cli project save
bin/reaper-cli bridge stop
```

Every command returns JSON. The default timeout is three seconds and can be changed with `--timeout`.

Requests carry a wall-clock expiry. The resident rejects requests whose deadline
has passed (or is missing/invalid), and the client removes unanswered inbox files
on exit. Because the resident clock has whole-second precision, a request may
expire up to one second early; prefer the default three-second timeout.
Timeouts must be positive and finite; cursor positions must be finite.
The client also verifies the response's request ID before accepting it.

A timeout is **not cancellation** of a command already being executed. Its
outcome may be unknown: inspect status before retrying, especially for pause or
save. This is not an exactly-once delivery guarantee. Both processes must share
the same host clock. Wall-clock adjustments can affect expiry.

After updating, stop and reload the resident from REAPER's Action List before
using the updated client. Older queued requests without expiry are rejected by
the updated resident; an older resident does not enforce the new deadline.

## Safety boundary

Version 0.1 exposes only a small allowlist. It does not expose arbitrary action IDs, shell execution, record-arm/record, track deletion, project closing, or other destructive operations. `project save` remains explicit because it changes persistent project state.

Runtime requests and responses live under `.runtime/`, which is ignored by Git.

## Tests

Offline:

```bash
tests/test_protocol.py
python3 tests/test_request_lifecycle.py
```

The lifecycle suite tests the actual Python client and, when Lua 5.4 is installed,
the actual resident script against a mock REAPER API. These checks prove protocol
behavior, not live DAW or audio operation. Set `LUA` to an interpreter path if it
is not on `PATH`.

Live integration against the currently running REAPER:

```bash
tests/integration.py
```

The live test requires repeated commands to retain the same resident session ID and REAPER PID. It preserves the current edit cursor, temporarily sets it to exactly `1.234` seconds, reads it back through a separate request, and restores the original cursor.
