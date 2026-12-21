# Mesa for Rock / Stone

Android Mesa graphics-driver build for **Redmi 11 Prime 4G (rock)** and **Xiaomi POCO M5 (stone)**, targeting the MediaTek **MT6789** platform and **Arm Mali-G57 MC2** GPU.

This repository builds Mesa's **Panfrost OpenGL ES** and **PanVK Vulkan** drivers for Android. It maintains the build configuration, device integration inputs, cross-compilation pipeline, validation, and a portable patch-package format. The Mesa source tree is fetched separately from [Anomali1304/mesa-mobile](https://github.com/Anomali1304/mesa-mobile).

> This is a device-targeted driver build and package project. It is not a kernel, firmware, ROM, boot image, recovery image, or ready-to-flash installer.

## Project status

| Area | Current status |
|---|---|
| Mesa source integration | Builds from the selected ref of `Anomali1304/mesa-mobile` |
| Panfrost / OpenGL ES | Included in the Android build |
| PanVK / Vulkan | Included in the Android build |
| ARM64 (`arm64-v8a`) | Built by the pipeline |
| ARM32 (`armeabi-v7a`) | Built by the pipeline |
| POCO M5 (`stone`) | Maintainer reports generated Mesa/PanVK libraries tested |
| Redmi 11 Prime 4G (`rock`) | Runtime validation not yet confirmed |
| Package integrity | SHA-256 and ELF metadata generated for packaged libraries |
| Universal ROM compatibility | Not claimed; depends on the target ROM and vendor stack |

Build success, package validation, and runtime device validation are different stages. A green CI run confirms only the checks actually performed by that workflow.

## Mesa, Panfrost and PanVK versions

The project keeps three identities separate:

- **Mesa source version** comes from the `VERSION` file in the exact Mesa checkout used for compilation.
- **Mesa source revision** is the full Git commit checked out by the workflow. This identifies development snapshots even when the version string remains unchanged.
- **Package version** identifies the generated `mesa-patch.zip`; it does not identify the Mesa source release.

Panfrost and PanVK are Mesa drivers built from the same source checkout. This project therefore records their build identity as the Mesa version plus the exact Mesa commit. It does not invent independent semantic versions for either driver.

The Android-focused upstream reference [riza220201/mesa-mobile](https://github.com/riza220201/mesa-mobile) describes its tree as **Mesa 27.0.0-devel**. That is the reference project's stated base, not a promise that every package built from this repository uses that exact revision: the actual package metadata and build log are authoritative because the workflow checks out a selectable ref of [Anomali1304/mesa-mobile](https://github.com/Anomali1304/mesa-mobile).

Every distributed package should be inspected for:
- Mesa version read from `mesa/VERSION`.
- Full Mesa Git commit and selected ref.
- Panfrost build identity (Mesa version + commit).
- PanVK build identity (Mesa version + commit).
- Package version and build provenance.

## Driver components

| Component | Role | Packaged output |
|---|---|---|
| Mesa EGL | Android EGL entry point | `libEGL_mesa.so` |
| Mesa GLES 1.x | OpenGL ES 1.x entry point | `libGLESv1_CM_mesa.so` |
| Mesa GLES 2.x/3.x | OpenGL ES entry point | `libGLESv2_mesa.so` |
| Gallium | Shared Gallium driver implementation | `libgallium_dri.so` |
| PanVK | Vulkan driver / HAL module | `vulkan.panvk.so` |

The EGL/GLES libraries are staged with `RUNPATH=$ORIGIN` so the adjacent Gallium library can be located. Exact library paths, hashes, sizes, and ELF properties are recorded in `library-manifest.json`.

## Target platform

| Item | Configuration |
|---|---|
| Devices | Redmi 11 Prime 4G (`rock`), Xiaomi POCO M5 (`stone`) |
| SoC | MediaTek MT6789 |
| GPU | Arm Mali-G57 MC2 |
| Kernel GPU interface | Mali KBASE / Job Manager |
| DDK family observed in target baseline | `r32p1` |
| Android integration baseline | Android 16 / API 36 |
| Vendor API level | 31 |
| Build ABIs | `arm64-v8a`, `armeabi-v7a` |
| Graphics mapper integration | HIDL Mapper 4.0 |

These values describe the current build target and integration baseline. They do not by themselves prove compatibility with every firmware, kernel, or ROM using the same SoC/GPU.

## Build pipeline

GitHub Actions is the reference build environment. The workflow:

1. Checks out this repository's build configuration.
2. Checks out the selected ref of `Anomali1304/mesa-mobile` and records its full commit.
3. Stages the shared Rock/Stone vendor libraries and Android/VNDK headers used by the target build.
4. Builds Mesa host tools and cross-compiles ARM64 and ARM32 Android targets.
5. Checks selected graphics integration and ELF dependencies.
6. Stages the driver libraries and approved `system.prop`.
7. Reads the Mesa version from the checked-out source tree and generates package metadata and the library manifest.
8. Creates and uploads `mesa-patch.zip` as the `mesa-patch-package` Actions artifact.

See [Build](docs/BUILD.md), [Architecture](docs/ARCHITECTURE.md), and [Devices](docs/DEVICE.md).

## Patch package

The canonical archive is `mesa-patch.zip`.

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

- `mesa-patch.json`: package ID/version, Mesa version/ref/commit, Panfrost and PanVK build identities, supported devices, SoC, GPU, ABIs, and provenance.
- `library-manifest.json`: installed library paths, sizes, SHA-256 hashes, and ELF metadata.
- `system.prop`: graphics properties supplied with this driver package.
- `lib/` and `lib64/`: 32-bit and 64-bit Android driver libraries.

Package ID: `org.anomali.mesa.rock-stone.mt6789`. Package version follows `0.1.<build number>`; this is independent of Mesa's upstream version.

The same canonical archive may be attached to a GitHub Release or downloaded from Actions. The Actions download is an outer ZIP containing `mesa-patch.zip`; the standalone patcher accepts both forms.

## Build locally

The reference workflow is the source of truth for preparing the Android sysroot and build dependencies. A local build requires the Android NDK, selected Mesa checkout, Android/LineageOS headers, and staged Rock/Stone vendor sysroot.

```sh
MESA_BUILD_MODE=real \
AOSP_ROOT=/path/to/aosp \
DEVICE_SYSROOT=/path/to/device-sysroot \
bash scripts/build-mesa.sh /path/to/android-ndk /path/to/mesa

bash scripts/package-artifact.sh
```

See [docs/BUILD.md](docs/BUILD.md) for inputs, build modes, and pipeline details. Generated files belong under `out/`; do not commit staged vendor files or build products.

## Validation and known boundaries

- The build workflow compiles and packages the configured Android targets.
- Package manifests record hashes and ELF metadata for later verification.
- The maintainer reports successful runtime testing of generated Mesa/PanVK libraries on POCO M5.
- Runtime testing on Redmi 11 Prime 4G has not been confirmed.
- CI does not prove that an arbitrary ROM has compatible linker namespaces, graphics loader configuration, mapper/gralloc behavior, SELinux policy, or kernel KBASE interface.
- No universal performance claim or benchmark result is made here. Performance must be measured on the same device, firmware, workload, and driver settings.
- Replacing a stock graphics stack requires a device-specific deployment plan and a tested rollback path.

## Repository layout

```text
.github/workflows/build.yml   CI build and package workflow
scripts/build-mesa.sh         Mesa configuration and compilation
scripts/package-artifact.sh   Library staging and ZIP packaging
docs/BUILD.md                 Build inputs and pipeline
docs/DEVICE.md                Device baseline and validation
docs/ARCHITECTURE.md          Build flow and package layout
```

## Credits and licensing

- [Mesa](https://www.mesa3d.org/) provides the graphics stack and driver framework.
- [riza220201/mesa-mobile](https://github.com/riza220201/mesa-mobile) is the Android-focused technical reference and upstream project credited for this work. Its README describes its tree as Mesa 27.0.0-devel and documents its own patches, tests, and device results; those results are not claimed by this repository.
- [Anomali1304/mesa-mobile](https://github.com/Anomali1304/mesa-mobile) is the Mesa source fork selected by this build pipeline.
- This repository maintains the Rock/Stone build configuration, Android integration, packaging, and documentation.

The MIT license in this repository applies to its original build scripts and documentation only. Mesa and other third-party components retain their respective licenses. See upstream project notices before redistributing binaries.
