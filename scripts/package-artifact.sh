#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${MESA_VERSION:?MESA_VERSION must be set from the checked-out Mesa VERSION file}"
OUT=${OUT:-"$ROOT/out"}
ART="$OUT/artifacts"
STAGE="$OUT/package-stage"
if [[ "${PACKAGE_ARM64_ONLY:-false}" == true ]]; then
  ZIP="$ART/mesa-drivers-${MESA_VERSION}-android-arm64.zip"
else
  ZIP="$ART/mesa-drivers-${MESA_VERSION}-android-rock-stone.zip"
fi
ARM32="$ART/armv7a-linux-androideabi"
ARM64="$ART/aarch64-linux-android"
FILES=(libEGL_mesa.so libGLESv1_CM_mesa.so libGLESv2_mesa.so libgallium_dri.so)
VULKAN=vulkan.panvk.so

command -v patchelf >/dev/null || { echo "patchelf is required to normalize Android RUNPATH" >&2; exit 2; }
READELF=${READELF:-$(command -v llvm-readelf || command -v readelf || true)}
[[ -n "$READELF" ]] || { echo "llvm-readelf or readelf is required" >&2; exit 2; }

for file in "${FILES[@]}" "$VULKAN"; do
  [[ -s "$ARM64/$file" ]] || { echo "Missing ARM64 output: $ARM64/$file" >&2; exit 2; }
  if [[ "${PACKAGE_ARM64_ONLY:-false}" != true ]]; then
    [[ -s "$ARM32/$file" ]] || { echo "Missing ARM32 output: $ARM32/$file" >&2; exit 2; }
  fi
done

rm -rf "$STAGE"
mkdir -p "$STAGE/lib64/egl" "$STAGE/lib64/hw" "$ART"
if [[ "${PACKAGE_ARM64_ONLY:-false}" != true ]]; then
  mkdir -p "$STAGE/lib/egl" "$STAGE/lib/hw"
fi

for file in "${FILES[@]}"; do
  if [[ "${PACKAGE_ARM64_ONLY:-false}" != true ]]; then
    install -m 0644 "$ARM32/$file" "$STAGE/lib/egl/$file"
  fi
  install -m 0644 "$ARM64/$file" "$STAGE/lib64/egl/$file"
done
if [[ "${PACKAGE_ARM64_ONLY:-false}" != true ]]; then
  install -m 0644 "$ARM32/$VULKAN" "$STAGE/lib/hw/$VULKAN"
fi
install -m 0644 "$ARM64/$VULKAN" "$STAGE/lib64/hw/$VULKAN"

for abi_dir in "$STAGE/lib/egl" "$STAGE/lib64/egl"; do
  [[ -d "$abi_dir" ]] || continue
  for file in libEGL_mesa.so libGLESv1_CM_mesa.so libGLESv2_mesa.so; do
    patchelf --set-rpath '$ORIGIN' "$abi_dir/$file"
    [[ "$(patchelf --print-rpath "$abi_dir/$file")" == '$ORIGIN' ]] || {
      echo "RUNPATH normalization failed: $abi_dir/$file" >&2
      exit 3
    }
  done
done

install -m 0644 "$ROOT/patch/system.prop" "$STAGE/system.prop"
READELF="$READELF" python3 "$ROOT/scripts/create-patch-manifest.py" "$STAGE"
rm -f "$ZIP"
(cd "$STAGE" && zip -X -q -r "$ZIP" mesa-patch.json library-manifest.json system.prop lib lib64)
unzip -t "$ZIP"
unzip -p "$ZIP" mesa-patch.json | python3 -m json.tool >/dev/null
unzip -p "$ZIP" library-manifest.json | python3 -m json.tool >/dev/null
echo "Created portable Mesa driver package: $ZIP"
