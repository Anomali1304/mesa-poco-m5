# Build

This page documents [`.github/workflows/build.yml`](../.github/workflows/build.yml). GitHub Actions is the reference build environment.

## Inputs

| Input | Selection |
|---|---|
| Mesa source | `riza220201/mesa-mobile` only; `main` by default |
| Shared Rock/Stone vendor tree | Latest default-branch commit |
| LineageOS platform headers | Latest default-branch commits |
| VNDK 31 / 34 | Latest default-branch commits within the matching VNDK snapshots |
| Android NDK | Latest stable package available from the Android SDK package index |
| Host packages and Meson | Latest versions available from the Ubuntu runner and Python package index |
| LLVM/SPIR-V Translator | Latest release matching the installed LLVM major.minor series; built from source when the Ubuntu package is behind |
| GitHub Actions | Latest major-version action tags |
| Runner | `ubuntu-latest` |

## Rolling-upstream dependency policy

The build intentionally follows current upstream dependencies rather than freezing them to historical commits. Mesa always defaults to the latest `main` commit from Riza's repository. The shared vendor tree, VNDK snapshots, LineageOS headers, Android NDK, host packages, Meson, GitHub Actions, and hosted Ubuntu runner are also resolved to their latest available upstream versions when a workflow runs.

The workflow records resolved Git commit IDs, the selected NDK version, and the LLVM/SPIR-V Translator release and source commit in the build logs for traceability. These IDs are provenance records, not pins. The Android integration target remains platform API 36 / NDK API 31; using a newer NDK toolchain does not silently raise the target API level.

Because upstream dependencies move independently, a newer revision may introduce source or ABI incompatibilities. The build and packaging checks must pass before a new package is published. A failed update must not advance the last-successfully-packaged Mesa source marker.

The workflow always builds the latest Riza `main`; there is no manual ref override. Packaging reads the Mesa version from `mesa/VERSION`; the package records both that version and the full source commit. Panfrost and PanVK are built from that same checkout.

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
