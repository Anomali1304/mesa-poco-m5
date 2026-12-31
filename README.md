# Mesa for Rock / Stone

Android builds of Mesa **Panfrost** (OpenGL ES) and **PanVK** (Vulkan) for:

- **Redmi 11 Prime 4G** — device codename `rock`
- **Xiaomi POCO M5** — device codename `stone`

Both devices use the **MediaTek MT6789** platform and **Arm Mali-G57 MC2** GPU. This repository contains the device-targeted Android build configuration, integration inputs, cross-compilation workflow, validation scripts, and driver-package generation.

> **This is a driver build and packaging project—not a ROM, kernel, firmware image, recovery image, or ready-to-flash ZIP.** It does not flash or install anything on a device.

## What is built

| Component | Purpose | Output |
|---|---|---|
| Mesa EGL | EGL entry point | `libEGL_mesa.so` |
| Mesa GLES 1.x | OpenGL ES 1.x entry point | `libGLESv1_CM_mesa.so` |
| Mesa GLES 2.x/3.x | OpenGL ES entry point | `libGLESv2_mesa.so` |
| Gallium | Shared Gallium driver implementation | `libgallium_dri.so` |
| PanVK | Vulkan HAL driver module | `vulkan.panvk.so` |

The pipeline builds both **64-bit (`arm64-v8a`)** and **32-bit (`armeabi-v7a`)** libraries from the same Mesa source checkout. Panfrost and PanVK are components of Mesa; they are not assigned separate, unrelated driver versions.

## Target platform

| Item | Target baseline |
|---|---|
| Devices | Redmi 11 Prime 4G (`rock`), Xiaomi POCO M5 (`stone`) |
| SoC | MediaTek MT6789 |
| GPU | Arm Mali-G57 MC2 |
| Kernel GPU interface | Mali KBASE / Job Manager |
| DDK family observed in target baseline | `r32p1` |
| Android integration baseline | Android 16 / API 36 |
| Vendor API level | 31 |
| Graphics mapper | HIDL Mapper 4.0 |
| Build ABIs | `arm64-v8a`, `armeabi-v7a` |

These are the project's current build targets and integration assumptions. Sharing a SoC and GPU does **not** guarantee that every ROM, firmware, kernel, or vendor stack is compatible.

## Mesa source and versioning

The build uses only the upstream [riza220201/mesa-mobile](https://github.com/riza220201/mesa-mobile) repository. The workflow does not offer the personal fork or any alternate source repository as a build option. A manual workflow run may select a branch, tag, or commit through `mesa_ref`, but that ref is always checked out from Riza's repository. The default ref is `main`.

Each package records:
- Mesa version read from the checked-out source tree's `VERSION` file.
- Full Mesa Git commit used for the build.
- Selected Mesa ref and build provenance.
- A separate semantic package version. The workflow starts at `1.0.0` and increments the patch component for subsequent tagged package builds.

The Mesa version and package version identify different things. The exact Mesa version and commit recorded in an individual package are authoritative for that build; do not assume every artifact uses the same Mesa revision. The downloadable archive is named `mesa-drivers-<Mesa-version>-android-rock-stone.zip` and includes both ARM32 and ARM64 driver libraries.

### Complete graphics version information

A package's version information has several distinct meanings; they must not be treated as one interchangeable version number:

| Version field | Meaning | Source of truth |
|---|---|---|
| Mesa version | Exact Mesa release/development version used to compile the drivers | The checked-out Mesa source tree's `VERSION` file |
| Panfrost version | Mesa version of the Panfrost OpenGL driver; Panfrost is built from the same Mesa source revision | `driver_builds.Panfrost.version` in `mesa-patch.json` |
| PanVK version | Mesa version of the PanVK Vulkan driver; PanVK is built from the same Mesa source revision | `driver_builds.PanVK.version` in `mesa-patch.json` |
| Mesa source commit | Exact source snapshot used for both drivers | `driver_builds.*.mesa_commit` and `source.mesa_commit` |
| Package version | Version of the distributable driver package, not the graphics drivers | `version` in `mesa-patch.json` |
| OpenGL ES version | **OpenGL ES 3.2** | Runtime-reported by SurfaceFlinger on the tested POCO M5 environment |
| Vulkan API version | **Vulkan 1.4.368** | Runtime-reported by the device's Vulkan information page |
| Vulkan driver | **PanVK** | Runtime driver identity; the corresponding system property is `ro.hardware.vulkan=panvk` |
| Runtime Mesa build | **Mesa 27.0.0-devel** | Runtime-reported by SurfaceFlinger |
| Runtime Mesa Git ID | **`7b19d79da8`** | Runtime-reported suffix in the GLES version string; abbreviated ID, not the full source commit |
| Vulkan driverVersion field | Not separately captured | Must not be inferred from Vulkan API version or Mesa version |

Panfrost and PanVK are built from the same Mesa source tree, so the tested runtime reports Mesa **27.0.0-devel** for the graphics stack, with Panfrost handling OpenGL ES and PanVK handling Vulkan. The tested device reports OpenGL ES **3.2** and Vulkan API **1.4.368**. The Vulkan API version is not the Vulkan driver's `driverVersion` field; that field has not been separately captured and must not be presented as a known value.

These runtime values describe the tested device configuration, not every build artifact, ROM, or supported device. Build provenance remains package-specific: use the Mesa version and full source commit recorded in each package's `mesa-patch.json`.

## Project status and validation

| Area | Status |
|---|---|
| ARM64 build | Included in the CI build |
| ARM32 build | Included in the CI build |
| Panfrost / OpenGL ES | Included in the Android build |
| PanVK / Vulkan | Included in the Android build |
| Package integrity metadata | SHA-256 hashes, sizes, and ELF metadata are generated |
| POCO M5 (`stone`) | Maintainer reports generated Mesa/PanVK libraries working in the tested environment |
| Redmi 11 Prime 4G (`rock`) | Runtime validation not yet confirmed |
| Universal ROM compatibility | Not claimed |

A successful CI build means the configured build and packaging steps completed. It is not proof of runtime compatibility on every target device or ROM. The POCO M5 runtime report must not be interpreted as a confirmed test result for the Redmi 11 Prime 4G.

## Build workflow

GitHub Actions is the reference build environment. The workflow broadly performs these steps:

1. Checks out this repository's build scripts and configuration.
2. Checks out the selected ref from `riza220201/mesa-mobile` and records its full commit.
3. Stages shared Rock/Stone vendor libraries, Android platform headers, and VNDK inputs.
4. Builds Mesa host tools.
5. Cross-compiles the Android ARM64 and ARM32 targets.
6. Checks selected graphics integration details and ELF dependencies.
7. Stages the resulting driver libraries and the package's `system.prop`.
8. Generates package metadata and a library manifest from the built files.
9. Creates `mesa-drivers-<Mesa-version>-android-rock-stone.zip`, uploads it as a GitHub Actions artifact, and publishes the same package as a GitHub Release asset.

The workflow follows rolling upstream dependencies: latest Riza Mesa `main`, latest available Android NDK stable package, latest default-branch Android/VNDK/vendor inputs, current Ubuntu hosted runner, latest available host packages and Meson, and current supported GitHub Actions major tags. The Android integration target remains platform API 36 / NDK API 31. Resolved commits and tool versions are recorded as build provenance, not pinned. See [Build](docs/BUILD.md) for details.

### Automatic Mesa source tracking

The **Check Mesa Source Updates** workflow checks the upstream `riza220201/mesa-mobile` `main` branch every 12 hours. When it detects a source commit newer than the commit recorded in `build-state/mesa-source-commit.txt`, it dispatches the normal build workflow if another build is not already running. The marker is updated after a package has been successfully created and uploaded.

This mechanism tracks Mesa source updates; it does not install or update drivers on a device.

## Patch package

The canonical build output is **`mesa-drivers-<Mesa-version>-android-rock-stone.zip`**:

```text
mesa-drivers-<Mesa-version>-android-rock-stone.zip
├── mesa-patch.json
├── library-manifest.json
├── system.prop
├── lib/
│   ├── egl/
│   └── hw/
└── lib64/
    ├── egl/
    └── hw/
```

| File or directory | Contents |
|---|---|
| `mesa-patch.json` | Package identity/version, Mesa version/ref/commit, driver build identities, target devices, SoC, GPU, ABIs, and provenance |
| `library-manifest.json` | Library destinations, file sizes, SHA-256 hashes, and ELF metadata |
| `system.prop` | Graphics properties supplied by the package |
| `lib/` | ARM32 driver libraries |
| `lib64/` | ARM64 driver libraries |

**Package ID:** `com.mesa.patcher`

The package manifest and library manifest provide integrity and consistency information. They do not constitute a cryptographic publisher signature or independently prove that a binary is safe or compatible with a particular ROM.

### Downloading the artifact

The workflow publishes the canonical `mesa-drivers-<Mesa-version>-android-rock-stone.zip` in two places:

- As the **`mesa-drivers-package`** GitHub Actions artifact, with a configured retention period of 90 days. Downloading this artifact from Actions produces an outer ZIP wrapper.
- As an asset attached to a versioned GitHub Release (`mesa-driver-vX.Y.Z`). This is the persistent distribution link intended for consumers such as Mesa Vendor Patcher's Online Repository.

The standalone patcher supports importing the Actions artifact ZIP wrapper as well as the canonical release asset. Use the package intended for the patcher; this repository does not provide a flashable installer.

## Local build

A real device-targeted local build requires:
- Android NDK.
- A checkout of the selected Mesa source revision.
- Android and LineageOS platform headers.
- A staged Rock/Stone vendor sysroot and the required VNDK inputs.

Example invocation after preparing those inputs:

```sh
MESA_BUILD_MODE=real \
AOSP_ROOT=/path/to/aosp \
DEVICE_SYSROOT=/path/to/device-sysroot \
bash scripts/build-mesa.sh /path/to/android-ndk /path/to/mesa

bash scripts/package-artifact.sh
```

The build script also supports `MESA_BUILD_MODE=smoke` for CI smoke testing. Smoke-mode output uses Android stubs and is **not intended for installation or device testing**.

See [docs/BUILD.md](docs/BUILD.md) for the full input requirements, build modes, and workflow details. Generated build files belong under `out/`; do not commit staged vendor files or build products.

## Compatibility considerations

Runtime compatibility depends on more than the GPU model or successful compilation. A target ROM must have a compatible:
- Kernel KBASE interface and GPU memory/job-submission behavior.
- Set of vendor and system libraries, symbols, and ABIs.
- EGL and Vulkan loader configuration.
- Mapper/gralloc implementation and buffer metadata behavior.
- Linker namespace visibility.
- SELinux policy, permissions, and library deployment paths.

Replacing a stock graphics stack can prevent the device or graphical environment from starting. Do not deploy these libraries or change graphics properties without a device-specific deployment plan and a tested rollback path.

No universal performance claim, benchmark result, CTS result, or compatibility guarantee is made by this repository. See [docs/DEVICE.md](docs/DEVICE.md) for the current device-validation status and the information required for a reproducible runtime test.

## Repository structure

```text
.github/workflows/   GitHub Actions build and source-tracking workflows
scripts/             Mesa build, manifest generation, and packaging scripts
patch/               Package-supplied configuration
build-state/         Last successfully packaged Mesa source commit
docs/                Build, architecture, and device documentation
```

- [Build documentation](docs/BUILD.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Device support and validation](docs/DEVICE.md)

## Credits and licensing

- [Mesa](https://www.mesa3d.org/) provides the graphics stack and driver framework.
- [riza220201/mesa-mobile](https://github.com/riza220201/mesa-mobile) is credited as an Android-focused technical reference. Its source, patches, tests, and device results belong to that project and are not automatically claims about this repository.
- [riza220201/mesa-mobile](https://github.com/riza220201/mesa-mobile) is the upstream Mesa source used directly by this build pipeline.

The MIT license in this repository applies to its original build scripts and documentation. Mesa and other third-party components retain their respective licenses. Review upstream license and notice files before redistributing binaries.
