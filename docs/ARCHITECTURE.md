# Architecture

## Build and package flow

```text
riza220201/mesa-mobile source checkout
                 +
Android / LineageOS headers and VNDK
                 +
Shared Rock / Stone vendor sysroot
                 |
                 v
       Mesa Android configuration
                 |
          +------+------+
          |             |
          v             v
       ARM64           ARM32
          |             |
          +------+------+
                 |
                 v
       EGL / GLES / Gallium / PanVK
                 |
                 v
          package staging
                 |
        +--------+---------+
        |                  |
        v                  v
 mesa-patch.json    library-manifest.json
        |                  |
        +--------+---------+
                 |
                 v
          mesa-drivers-<Mesa-version>-android-rock-stone.zip
```

The build uses one shared MT6789 target for Redmi 11 Prime 4G (`rock`) and POCO M5 (`stone`). It compiles Mesa's Panfrost OpenGL ES and PanVK Vulkan drivers for ARM64 and ARM32 Android processes.

## Driver outputs

| Library | Purpose |
|---|---|
| `libEGL_mesa.so` | Mesa EGL entry point |
| `libGLESv1_CM_mesa.so` | OpenGL ES 1.x entry point |
| `libGLESv2_mesa.so` | OpenGL ES entry point |
| `libgallium_dri.so` | Gallium driver implementation used by the GLES stack |
| `vulkan.panvk.so` | PanVK Vulkan HAL module |

EGL/GLES libraries are staged with `RUNPATH=$ORIGIN` to locate adjacent Gallium components. The manifest records the final packaged paths and ELF metadata.

## Package layout

| Path | Purpose |
|---|---|
| `mesa-patch.json` | Package identity, package version, Mesa version/ref/commit, Panfrost/PanVK build identities, target and provenance |
| `library-manifest.json` | Library paths, sizes, SHA-256 hashes, and ELF metadata |
| `system.prop` | Graphics properties supplied by the package |
| `lib/` | ARM32 EGL/GLES/Gallium/Vulkan libraries |
| `lib64/` | ARM64 EGL/GLES/Gallium/Vulkan libraries |

Package version and Mesa version are independent. Mesa version is read from the checked-out source `VERSION` file; the full commit is recorded to identify the precise source tree. Panfrost and PanVK use the same Mesa source revision and are not assigned fabricated independent semantic versions.

## Source and build provenance

The workflow defaults to the latest `main` commit of `riza220201/mesa-mobile` and resolves the latest available revisions of the Android platform headers, VNDK snapshots, and shared Rock/Stone vendor inputs. The latest stable Android NDK, current Ubuntu runner packages, Meson, and supported GitHub Actions major tags are selected at workflow runtime. Resolved commit IDs and tool versions are recorded as provenance, not pinned. The exact revisions used by a package must be read from its `mesa-patch.json` and the associated Actions log.

The Android-focused reference [riza220201/mesa-mobile](https://github.com/riza220201/mesa-mobile) describes its own tree as Mesa 27.0.0-devel. This is upstream reference context, not a hardcoded version for every build produced here.

## Distribution

The canonical output is `mesa-drivers-<Mesa-version>-android-rock-stone.zip`. The workflow uploads it as the `mesa-drivers-package` Actions artifact (90-day retention) and publishes the same ZIP as an asset on a versioned GitHub Release (`mesa-driver-vX.Y.Z`). The Actions download is an outer ZIP wrapper containing the canonical package; the standalone patcher can import either form.

## Project boundaries

This repository owns the Rock/Stone build configuration, Android cross-compilation pipeline, package metadata, and package creation. It does not vendor the complete Mesa source tree, proprietary vendor binaries, Android system images, kernel sources, firmware, or a device installer.

Compilation and package integrity checks do not establish runtime compatibility. The kernel KBASE interface, vendor dependencies, graphics loaders, mapper/gralloc, linker namespaces, SELinux policy, and device firmware remain part of integration.
