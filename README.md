# Mesa for Rock / Stone

Android builds of Mesa **Panfrost** (OpenGL ES) and **PanVK** (Vulkan) for:

- **Redmi 11 Prime 4G** — device codename `rock`
- **Xiaomi POCO M5** — device codename `stone`

Both devices use the **MediaTek MT6789** platform and **Arm Mali-G57 MC2** GPU. This repository contains the device-targeted Android build configuration, integration inputs, cross-compilation workflow, validation scripts, and patch-package generation.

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

The build obtains its Mesa source from [Anomali1304/mesa-mobile](https://github.com/Anomali1304/mesa-mobile). The default workflow selection is the `main` branch, but a manual workflow run can select another branch, tag, or commit through the `mesa_ref` input.

Each package records:
- Mesa version read from the checked-out source tree's `VERSION` file.
- Full Mesa Git commit used for the build.
- Selected Mesa ref and build provenance.
- A separate package version in the form `0.1.<build number>`.

The Mesa version and package version identify different things. The exact Mesa version and commit recorded in an individual package are authoritative for that build; do not assume every artifact uses the same Mesa revision.

### Complete graphics version information

A package's version information has several distinct meanings; they must not be treated as one interchangeable version number:

| Version field | Meaning | Source of truth |
|---|---|---|
| Mesa version | Exact Mesa release/development version used to compile the drivers | The checked-out Mesa source tree's `VERSION` file |
| Panfrost version | Mesa version of the Panfrost OpenGL driver; Panfrost is built from the same Mesa source revision | `driver_builds.Panfrost.version` in `mesa-patch.json` |
| PanVK version | Mesa version of the PanVK Vulkan driver; PanVK is built from the same Mesa source revision | `driver_builds.PanVK.version` in `mesa-patch.json` |
| Mesa source commit | Exact source snapshot used for both drivers | `driver_builds.*.mesa_commit` and `source.mesa_commit` |
| Package version | Version of the distributable patch package, not the graphics drivers | `version` in `mesa-patch.json` |
| OpenGL ES version | OpenGL ES API level actually exposed by the running EGL/GLES driver | Runtime capability query on the target device; it is not inferred from the Mesa version |
| Vulkan API version | Vulkan API level actually exposed by the running PanVK driver (for example, Vulkan 1.x) | Runtime `VkPhysicalDeviceProperties.apiVersion` query on the target device; it is not the PanVK/Mesa version |
| Vulkan driver version | Driver-reported Vulkan driver version | Runtime `VkPhysicalDeviceProperties.driverVersion` query; it is distinct from the Vulkan API version and Mesa version |

Panfrost and PanVK currently share the same Mesa source version and commit because they are built from one Mesa checkout. They do **not** have independent upstream release numbers in this package. The Vulkan API version and Vulkan driver version are separate runtime-reported values; the current package manifest records the PanVK Mesa build version and source commit, but does not claim a Vulkan API or driver version until those values have been queried from the built driver on a target device.

When reporting a build, include the Mesa version, Panfrost version, PanVK version, full Mesa commit, and package version. When reporting runtime graphics support, additionally report the actual OpenGL ES version, Vulkan API version, and Vulkan driver version from the device. Never substitute the Mesa version for any of those runtime API values.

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
2. Checks out the selected Mesa source ref and records its full commit.
3. Stages shared Rock/Stone vendor libraries, Android platform headers, and VNDK inputs.
4. Builds Mesa host tools.
5. Cross-compiles the Android ARM64 and ARM32 targets.
6. Checks selected graphics integration details and ELF dependencies.
7. Stages the resulting driver libraries and the package's `system.prop`.
8. Generates package metadata and a library manifest from the built files.
9. Creates `mesa-patch.zip` and uploads it as a GitHub Actions artifact.

The default workflow uses Android NDK `28.2.13676358`, Android platform API 36, NDK API 31, and an Ubuntu 24.04 runner. The workflow also fetches external Android, VNDK, and vendor inputs; see [Build](docs/BUILD.md) for the configured sources and details.

### Automatic Mesa source tracking

The **Check Mesa Source Updates** workflow checks the Mesa fork's `main` branch every 12 hours. When it detects a source commit newer than the commit recorded in `build-state/mesa-source-commit.txt`, it dispatches the normal build workflow if another build is not already running. The marker is updated after a package has been successfully created and uploaded.

This mechanism tracks Mesa source updates; it does not install or update drivers on a device.

## Patch package

The canonical build output is **`mesa-patch.zip`**:

```text
mesa-patch.zip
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

No GitHub Release is created by this repository. The workflow uploads the canonical `mesa-patch.zip` as the **`mesa-patch-package`** GitHub Actions artifact, with a configured retention period of 90 days.

GitHub downloads an artifact as an outer ZIP archive. The standalone patcher supports importing the Actions artifact ZIP wrapper as well as the canonical `mesa-patch.zip` when it is available separately. Use the package intended for the patcher; this repository does not provide a flashable installer.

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
- [Anomali1304/mesa-mobile](https://github.com/Anomali1304/mesa-mobile) is the Mesa source fork selected by this build pipeline.

The MIT license in this repository applies to its original build scripts and documentation. Mesa and other third-party components retain their respective licenses. Review upstream license and notice files before redistributing binaries.
