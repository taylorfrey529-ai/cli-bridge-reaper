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

`staged-not-installed`

This branch does not claim Cubase has been installed or validated under Wine/Linux. Narrative source claims are treated as design intent until re-exercised in the current workbench.

## Design direction

The inspected Drive authority describes a Cubase workflow based on pre-built `.cpr` templates, external `active.json` state injection, deterministic session duplication, versioned DSP snapshots/rollback, batch-render QA, and cross-DAW comparison.

The workbench inherits safety/continuity patterns from:

- `taylorfrey529-ai/reaper-is-free`
- `taylorfrey529-ai/reaper-golden-master`
- `taylorfrey529-ai/cli-bridge-reaper`

No Steinberg binaries, activation material, or VST Sound payloads belong in Git history.
