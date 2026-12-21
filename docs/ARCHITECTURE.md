# Architecture

## Build flow

```text
Mesa source + Android headers + shared Rock/Stone vendor inputs
                         |
                         v
                  GitHub Actions
                         |
              +----------+----------+
              |                     |
              v                     v
          ARM64 build           ARM32 build
              |                     |
              +----------+----------+
                         |
                         v
                   mesa-patch.zip
```

The package contains EGL, OpenGL ES, Gallium Panfrost, and PanVK libraries for both Android process ABIs, plus `system.prop`, `mesa-patch.json`, and `library-manifest.json`.

## Package layout

| Path | Contents |
|---|---|
| `lib/egl/`, `lib64/egl/` | EGL, GLES, and Gallium libraries |
| `lib/hw/`, `lib64/hw/` | PanVK Vulkan HAL |
| `system.prop` | Mesa EGL and PanVK graphics properties |
| `mesa-patch.json` | Package identity, target, ABI, and provenance |
| `library-manifest.json` | Per-library SHA-256 and ELF metadata |

EGL/GLES libraries use an origin-relative RUNPATH to locate `libgallium_dri.so` in the same directory.

## Distribution

The exact same `mesa-patch.zip` is uploaded as the `mesa-patch-package` Actions artifact and may be attached to a GitHub Release. The Actions download is an outer ZIP wrapper containing the package ZIP; the patcher unwraps and validates it.

## Project boundaries

This repository builds and packages Mesa for Redmi 11 Prime 4G (`rock`) and POCO M5 (`stone`) using one shared MT6789 target. It does not contain the Mesa source tree, proprietary vendor files, Android system images, kernel sources, firmware, or a device installer. It also does not modify the Android graphics loader or configure a ROM.

Compilation alone does not establish runtime compatibility. The target kernel interface, vendor graphics stack, Android linker namespaces, graphics loaders, and SELinux policy remain part of device integration.
