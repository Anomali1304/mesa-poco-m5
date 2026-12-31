# Build

This page documents [`.github/workflows/build.yml`](../.github/workflows/build.yml). GitHub Actions is the reference build environment.

## Inputs

| Input | Current selection |
|---|---|
| Mesa source | `riza220201/mesa-mobile` only |
| Mesa ref | `main` by default; optional branch, tag, or commit from the same repository |
| Shared Rock/Stone vendor tree | `proprietary_vendor_xiaomi_rock`, `lineage-23.2` |
| LineageOS platform headers | `lineage-23.2` |
| VNDK 31 / 34 | Android Git, `master` / `main` |
| Android NDK | `28.2.13676358` by default |
| Android SDK / NDK target | API 36 / API 31 |
| Runner | `ubuntu-24.04` |

The workflow accepts `mesa_ref` and `ndk_version`. `mesa_ref` selects only a ref inside `riza220201/mesa-mobile`; there is no alternate source-repository option. Run logs record the exact Mesa commit. Packaging reads the upstream version from `mesa/VERSION`; the package records both that version and the full commit. Panfrost and PanVK are both built from that same checkout, so their build identities use the same Mesa version/commit rather than fabricated driver-specific versions.

## Pipeline

1. Install host dependencies and Android SDK/NDK.
2. Fetch the selected Mesa revision from `riza220201/mesa-mobile`.
3. Stage shared Rock/Stone vendor libraries and pkg-config metadata.
4. Stage VNDK libraries, C++ headers, and Android graphics headers.
5. Build Mesa host tools.
6. Cross-compile ARM64 and ARM32 targets.
7. Check Mapper 4.0 selection and selected ELF dependencies.
8. Stage the Mesa libraries and normalize EGL/GLES RUNPATH to `$ORIGIN`.
9. Add the approved `system.prop`, read the Mesa source version from `mesa/VERSION`, and generate `mesa-patch.json` with the package version, Mesa version, Mesa commit, and Panfrost/PanVK build identities. Generate `library-manifest.json` from the actual ELF files, then create `mesa-drivers-<Mesa-version>-android-rock-stone.zip`.
10. Upload `mesa-drivers-<Mesa-version>-android-rock-stone.zip` as the `mesa-drivers-package` Actions artifact (90-day retention).
11. Publish the same canonical ZIP as an asset on a versioned GitHub Release (`mesa-driver-vX.Y.Z`).
12. Record the Mesa source commit used by the successful package build in `build-state/mesa-source-commit.txt`.

The Actions artifact is a temporary build download and is wrapped in an outer ZIP when downloaded. The GitHub Release asset is the persistent distribution package intended for Mesa Vendor Patcher's Online Repository. Both contain the same canonical driver ZIP.

## Automatic source tracking

The `Check Mesa Source Updates` workflow checks the upstream Mesa `main` commit every 12 hours. If it differs from `build-state/mesa-source-commit.txt` and no build is already running, it dispatches the normal build workflow. This avoids rebuilding unchanged Mesa source while keeping the published package aligned with upstream changes.

## Build modes

- `MESA_BUILD_MODE=real` (default): requires `AOSP_ROOT` and `DEVICE_SYSROOT`; produces the device-targeted build.
- `MESA_BUILD_MODE=smoke`: uses Android stubs for CI smoke testing. Smoke output is not intended for installation.

## Local invocation

A local build needs the Android NDK, Mesa checkout, Android/LineageOS headers, and a staged shared Rock/Stone sysroot. The workflow is the canonical reference for preparing those inputs.

```sh
MESA_BUILD_MODE=real \
AOSP_ROOT=/path/to/aosp \
DEVICE_SYSROOT=/path/to/device-sysroot \
bash scripts/build-mesa.sh /path/to/android-ndk /path/to/mesa

bash scripts/package-artifact.sh
```

Generated files belong under `out/`; do not commit staged vendor files or build products.
