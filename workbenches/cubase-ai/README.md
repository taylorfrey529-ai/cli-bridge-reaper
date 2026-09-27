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

`installed-first-launch-blocked-wine-dcomposition`

Cubase LE/AI/Elements 12.0.70 and Steinberg Generic Lower Latency ASIO Driver 1.0.30 were installed successfully into an isolated Wine 11.17 win64 prefix on 2026-09-27. Seven VST Sound archives are present. Wine prefix initialization and a 64-bit PE smoke test pass.

First launch reaches Cubase's license-check UI, then `graphics2d` terminates with Steinberg error `0x80004001`. The observed boundary matches vanilla Wine 11.17, where `DCompositionCreateDevice`, `DCompositionCreateDevice2`, and `DCompositionCreateDevice3` return `E_NOTIMPL`. No licensing or activation bypass is used.

## Design direction

The inspected Drive authority describes a Cubase workflow based on pre-built `.cpr` templates, external `active.json` state injection, deterministic session duplication, versioned DSP snapshots/rollback, batch-render QA, and cross-DAW comparison.

The workbench inherits safety/continuity patterns from:

- `taylorfrey529-ai/reaper-is-free`
- `taylorfrey529-ai/reaper-golden-master`
- `taylorfrey529-ai/cli-bridge-reaper`

No Steinberg binaries, activation material, or VST Sound payloads belong in Git history.
