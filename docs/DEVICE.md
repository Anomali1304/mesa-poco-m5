# Device support and validation

## Shared Rock / Stone target

| Codename | Device | SoC | GPU |
|---|---|---|---|
| `rock` | Redmi 11 Prime 4G | MediaTek MT6789 | Arm Mali-G57 MC2 |
| `stone` | Xiaomi POCO M5 | MediaTek MT6789 | Arm Mali-G57 MC2 |

Both devices share the MT6789 platform and Mali-G57 MC2 GPU. The build currently stages shared vendor libraries from the Rock vendor tree and targets the common graphics integration baseline.

## Integration baseline

| Item | Current baseline |
|---|---|
| Kernel GPU interface | Mali KBASE / Job Manager |
| Kernel DDK family in target baseline | `r32p1` |
| Android integration | Android 16 / API 36 |
| Vendor API level | 31 |
| Build ABIs | `arm64-v8a`, `armeabi-v7a` |
| Graphics mapper | HIDL Mapper 4.0 |
| Mesa drivers | Panfrost (OpenGL ES), PanVK (Vulkan) |

These are build inputs and target assumptions, not a blanket compatibility guarantee. Firmware identity, kernel configuration, mapper/gralloc implementation, linker namespaces, graphics loader configuration, SELinux policy, and installed library destinations can differ between ROMs.

## Runtime validation status

| Device | Maintainer runtime report | Scope |
|---|---|---|
| POCO M5 (`stone`) | Generated Mesa/PanVK libraries reported working | Maintainer's tested device/software environment; exact ROM/firmware coverage is not generalized |
| Redmi 11 Prime 4G (`rock`) | Not confirmed | No runtime compatibility claim |

The project does not publish benchmark numbers or CTS/pass-rate claims unless the test command, device, software build, driver revision, and result artifact are recorded. Compilation is not a substitute for runtime validation.

## What must be recorded for a device test

A reproducible report should include:

- Device model and codename.
- ROM name, build fingerprint, Android version, and vendor API.
- Kernel release and KBASE/DDK interface details.
- Mesa version, full Mesa commit, package version, and ABI.
- Whether EGL/GLES and Vulkan loaders discover the intended libraries.
- OpenGL ES and Vulkan version strings and relevant extension output.
- Test application or test-suite name, exact command/configuration, and result.
- Relevant logcat, tombstone, kernel log, and GPU fault observations.
- Recovery/rollback procedure and outcome.

Do not infer support for a second device or ROM from a successful test on the first one.

## Runtime compatibility considerations

- **Kernel interface:** Panfrost/PanVK must match the kernel's KBASE job submission and memory-management behavior.
- **Vendor dependencies:** the driver may depend on vendor/system libraries and ABI-compatible symbols.
- **Graphics loader:** EGL and Vulkan loader configuration must select the intended implementation.
- **Mapper and gralloc:** Android buffer allocation and metadata must match the target stack.
- **Linker namespaces:** required shared libraries must be visible to the relevant Android processes.
- **SELinux and permissions:** deployed files and service access must satisfy the target policy.
- **Deployment paths:** library locations and property changes are ROM-specific and must be verified.

## Scope and safety

Only `rock` and `stone` are current targets. The package contains graphics libraries and properties; it is not a kernel, boot image, firmware, or complete installer. Do not replace the stock graphics stack without a device-specific deployment plan and a tested rollback path.
