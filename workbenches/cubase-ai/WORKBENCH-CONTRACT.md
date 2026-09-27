# Cubase AI Workbench Contract

## Preservation

Installer archives, VST Sound payloads, OS/toolchain bundles, and Drive authority documents are immutable inputs. Scripts may read and hash them but must not overwrite them.

## Licensing boundary

Do not commit proprietary Steinberg binaries, extracted program files, activation material, or VST Sound payloads to GitHub history.

## Runtime isolation

Future Cubase execution must use dedicated application/config/project/runtime roots and must not mutate the admitted REAPER Golden Master or its audio configuration as a side effect.

## Audio validation

The inherited REAPER baseline uses 48 kHz stereo through the Virtual Apollo boundary. Cubase Windows uses ASIO semantics. No Wine/ASIO bridge is considered valid until the intended Cubase process, device identity, sample rate, channel topology, and captured output are independently proven.

## Automation safety

Prefer deterministic project templates, explicit state files, allowlisted commands, stable process identity, request IDs/expiry, and readback after persistent state changes. Timeout is not cancellation.

## DSP state

`active.json` is the intended live parameter handoff. Timeline states are append-only and parent-linked. Rollback is admitted only after the plugin/host confirms the restored state.

## Promotion gate

A checkpoint is promotable only when source hashes pass, product identity is recorded, session bootstrap is reproducible, plugin discovery is proven, audio topology is captured, output is finite/non-silent, state recall survives reopen, and claims are backed by evidence.
