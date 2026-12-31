# Build

This page documents [`.github/workflows/build.yml`](../.github/workflows/build.yml). GitHub Actions is the reference build environment.

## Inputs

| Input | Current selection |
|---|---|
| Mesa source | `riza220201/mesa-mobile` only |
| Mesa ref | `main` by default; optional branch, tag, or commit from the same repository |
| Shared Rock/Stone vendor tree | `proprietary_vendor_xiaomi_rock` at `23f4da1af8e19261b14eda662e790684862df990` |
| LineageOS platform headers | Fixed commits listed below |
| VNDK 31 / 34 | Fixed Android Git commits listed below |
| Android NDK | `28.2.13676358` by default |
| Android SDK / NDK target | API 36 / API 31 |
| Runner | `ubuntu-24.04` |

## Pinned build inputs

The build workflow pins third-party Actions and all Android/vendor source snapshots to immutable commit IDs. The Mesa source remains the deliberate exception: `mesa_ref` is user-selectable within the Riza repository, and the resolved full Mesa commit is recorded in the package provenance.

| Dependency | Pinned commit |
|---|---|
| `actions/checkout` v4 | `11d5960a326750d5838078e36cf38b85af677262` |
| `android-actions/setup-android` v3 | `9fc6c4e9069bf8d3d10b2204b1fb8f6ef7065407` |
| `actions/upload-artifact` v4 | `ea165f8d65b6e75b540449e92b4886f43607fa02` |
| `softprops/action-gh-release` v2 | `3bb12739c298aeb8a4eeaf626c5b8d85266b0e65` |
| Rock/Stone vendor tree | `23f4da1af8e19261b14eda662e790684862df990` |
| VNDK 31 | `1a059a5a203352d3e0c2fd3ccff5719cc37fc340` |
| VNDK 34 | `c8a125b446f5bb1e6a1ef0816f429f95508d74db` |
| LineageOS system/core | `eb2de7321317226bbc1951382b3171fa59bb4d1d` |
| LineageOS hardware/libhardware | `0c3e9e0fe76d30d32282c7e8fcdbddc393dc297b` |
| LineageOS hardware/interfaces | `82c9b52a80f1a7bd9cd6797d52d586334bfa6a0d` |
| LineageOS frameworks/native | `ac70bee677d41be737bfffb380a2a5b6e290324f` |

These pins stabilize source and Action revisions. The Ubuntu runner image, apt repository package revisions, and Android SDK package metadata are still maintained by their upstream providers; this workflow is not yet a fully hermetic bit-for-bit build.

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
