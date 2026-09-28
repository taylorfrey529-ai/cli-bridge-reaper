# Host egress request — Cubase AI Workbench

The guest cannot open host-level networking because it does not have `CAP_NET_ADMIN`.

## Required transport

- DNS: UDP/TCP 53 to the configured resolver.
- HTTPS: outbound TCP 443.
- Policy form: hostname/SNI allowlist, not fixed-IP pinning.

## Required destinations

### Steinberg
- `signin.steinberg.net`
- `account.steinberg.net`
- `www.steinberg.net`
- `o.steinberg.net`
- `download.steinberg.net`
- `*.steinberg.net`

### GitHub / release payloads
- `github.com`
- `api.github.com`
- `raw.githubusercontent.com`
- `release-assets.githubusercontent.com`
- `objects.githubusercontent.com`
- `*.githubusercontent.com`

### Ubuntu
- `archive.ubuntu.com`
- `security.ubuntu.com`
- `*.ubuntu.com`

### Optional Microsoft runtime downloads
- `aka.ms`
- `download.visualstudio.microsoft.com`

## Admission gate

Inside the workspace, Internet access is not considered available until all of these are true:

1. Steinberg/GitHub/Ubuntu hostnames resolve.
2. TCP/443 opens to representative destinations.
3. TLS/HTTP requests succeed from the guest.
4. Steinberg Activation Manager can reach its online sign-in flow.

## Current result — 2026-09-27

- Configured resolver: `168.63.129.16`
- `CAP_NET_ADMIN`: unavailable
- Host proxy: none exposed
- DNS to required endpoints: FAIL
- HTTPS to Steinberg/GitHub/Ubuntu: FAIL

This is a host/container egress boundary, not a Cubase/Wine/Vulkan configuration error.
