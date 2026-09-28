# Host egress request — Cubase AI Workbench

Validated 2026-09-27.

## Current guest boundary

The workspace has a default route and resolver configured, but the container is provisioned with:

- `NETWORK=caas_packages_only`
- `START_PROXY=false`
- `CUA_DD_MITMPROXY=false`
- empty HTTP/HTTPS proxy variables
- no `CAP_NET_ADMIN`
- no mounted mitmproxy upstream configuration
- no approved browser relay available to the guest

Direct DNS and outbound TCP/443 both fail. This is a host/container policy boundary, not a Cubase, Wine, Vulkan, Qt, or Steinberg Activation Manager defect.

## Required host-side transport

Expose either:

1. direct DNS (UDP/TCP 53) plus outbound TCP 443 for the approved hostname/SNI allowlist, or
2. an approved HTTP(S) CONNECT or SOCKS proxy reachable from the guest.

## Minimum Steinberg allowlist

- `*.steinberg.net`
- specifically `signin.steinberg.net`, `account.steinberg.net`, `www.steinberg.net`, `o.steinberg.net`, `download.steinberg.net`

## Expanded dependency/download allowlist

- `github.com`
- `api.github.com`
- `raw.githubusercontent.com`
- `release-assets.githubusercontent.com`
- `objects.githubusercontent.com`
- `archive.ubuntu.com`
- `security.ubuntu.com`

## Admission gate

After host networking changes, run:

`/mnt/data/ubuntu-desktop-workspace/bin/check-cubase-internet.sh`

Internet access is admitted only after representative Steinberg, GitHub, and Ubuntu HTTPS probes pass from inside the guest.

No guest-side override of disabled platform proxy controls is part of this workbench.
