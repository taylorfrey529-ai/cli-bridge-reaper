# Cubase AI network boundary

Validated 2026-09-27.

## Current host policy

The Cubase workspace has a live Ethernet interface and default route, but the container was provisioned with:

- `NETWORK=caas_packages_only`
- `START_PROXY=false`
- no operator HTTP/SOCKS proxy
- no general DNS resolution
- no outbound TCP/443 even when addressed directly by IP

The local TCP/8080 service is the Jupyter execution API and does not support HTTP CONNECT.

This is a host/container egress boundary, not a Wine, Cubase, Qt, Vulkan, or Steinberg Activation Manager configuration error.

## Prepared integration

Local workspace:

- `/mnt/data/ubuntu-desktop-workspace/bin/check-cubase-internet.sh`
- `/mnt/data/ubuntu-desktop-workspace/bin/set-cubase-proxy.sh`
- `/mnt/data/ubuntu-desktop-workspace/bin/launch-steinberg-activation-manager.sh`
- `/mnt/data/ubuntu-desktop-workspace/config/Cubase-AI/network.env`

The Cubase launcher now reads `network.env` after the verified Vulkan/Wine configuration.

`network.env` is mode 0600 because proxy URLs may contain credentials. No proxy credentials are currently stored.

## Admission gate

General Internet access is admitted only when `check-cubase-internet.sh` reports either:

- direct DNS + TCP/443 PASS, or
- configured proxy HTTPS PASS.

Until the platform exposes an outbound proxy, VPN/TUN, or direct egress, Steinberg online sign-in remains unavailable inside the workspace. The official offline activation request/license-file workflow remains the supported path.
