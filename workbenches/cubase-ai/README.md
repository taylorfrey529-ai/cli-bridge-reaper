# Cubase AI Workbench

Source-grounded staging surface for Cubase 12 LE/AI/Elements automation, DSP-plugin QA, project-template orchestration, and evidence-backed validation.

## Authority

- Google Drive: private authority for proprietary Cubase media and source documents.
- GitHub: manifests, recovery/automation code, test contracts, and provenance only.
- Local installer/media inputs remain immutable and are referenced by hash.

## Confirmed media

- Steinberg Cubase LE AI Elements 12.0.70
- Steinberg Generic Lower Latency ASIO Driver 64bit 1.0.30
- VST Sound Content Update
- VST Amp Rack Content
- REVerence Content 01

## Current status

`graphics-resolved-license-required`

Cubase LE/AI/Elements 12.0.70 and Steinberg Generic Lower Latency ASIO Driver 1.0.30 are installed in an isolated Wine 11.17 win64 prefix. Seven VST Sound archives are present.

The graphics path is now verified through the license-check boundary:

- Vulkan SDK 1.4.321.1: PASS
- Mesa 25.2.8 llvmpipe: PASS
- X11 Vulkan presentation on `:88`: PASS
- Wine 11.17 DirectComposition `0x80004001` / `graphics2d` startup failure: no longer occurs
- Wine `CloseThreadWaitChainSession` hard-stub crash: neutralized with a single reversible import redirect
- Cubase reaches **Checking Licenses...** without a Wine debugger crash

Cubase then displays **“No valid License found. The program will quit now.”** The supplied installer media contains no Steinberg Activation Manager/Licensing payload. No activation, entitlement, or licensing bypass is used.

Full project-window rendering, plug-in hosting, and audio validation therefore remain gated on a legitimate Cubase license being available to this Wine prefix.

## Design direction

The inspected Drive authority describes a Cubase workflow based on pre-built `.cpr` templates, external `active.json` state injection, deterministic session duplication, versioned DSP snapshots/rollback, batch-render QA, and cross-DAW comparison.

The workbench inherits safety/continuity patterns from:

- `taylorfrey529-ai/reaper-is-free`
- `taylorfrey529-ai/reaper-golden-master`
- `taylorfrey529-ai/cli-bridge-reaper`

No Steinberg binaries, activation material, VST Sound payloads, or patched proprietary executables belong in Git history.
