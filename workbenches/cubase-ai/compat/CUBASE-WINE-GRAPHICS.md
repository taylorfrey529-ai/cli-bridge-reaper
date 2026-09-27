# Cubase 12 Wine graphics compatibility

Validated 2026-09-27 on X11 display `:88`.

## Verified graphics stack

- Vulkan SDK 1.4.321.1
- Mesa 25.2.8
- llvmpipe CPU Vulkan ICD
- SPIR-V validation PASS
- X11 `vkcube` presentation PASS

## DirectComposition boundary

Vanilla Wine 11.17 returned `E_NOTIMPL` from the DirectComposition path used by Steinberg `graphics2d.dll`, producing Cubase error `0x80004001`.

The local runtime uses a reversible, app-local x64 `dcomp.dll` compatibility shim. Its SHA-256 is:

`bdb62fa1b2b831ebcb513df45179b9780cea9cdf6e2e6977bb8d644eeb0d1642`

The shim implements the minimum device/target/visual surface needed to move Cubase beyond the prior startup failure. It does not alter licensing.

## Wine WCT boundary

After DirectComposition progressed, Wine exposed a separate fatal hard stub for `ADVAPI32.CloseThreadWaitChainSession`. Cubase imports `OpenThreadWaitChainSession`, `GetThreadWaitChain`, and `CloseThreadWaitChainSession`; Wine's open/get implementations fail nonfatally as unsupported, while the close export raised an unimplemented-function exception.

The local Cubase executable has exactly one import-name redirect:

`CloseThreadWaitChainSession -> CloseEventLog`

The x64 ABI remains one argument; the returned value is ignored because the original API returns `void`. The vendor executable is backed up before modification.

Original executable SHA-256:

`bd127d3515547e6fbc09f3eb9db82f4fbdaf39989d9788384ace51b4af48586b`

Patched executable SHA-256:

`0d27f6aceb50ac7e03c3baf2b4e9576190fc5be272a34f00f60bab99b2cf4ed0`

## Current validation boundary

Cubase reaches **Checking Licenses...**, remains alive without the Wine debugger, and no longer reports the previous graphics-driver error. The next visible boundary is:

**No valid License found. The program will quit now.**

That is treated as a legitimate licensing requirement. No activation or entitlement bypass is part of this workbench.

Full project-window and DAW audio validation remain pending a legitimate license.
