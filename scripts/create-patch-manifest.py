#!/usr/bin/env python3
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(sys.argv[1]).resolve()
readelf = os.environ.get("READELF", "readelf")
system_prop = root / "system.prop"
if not system_prop.is_file():
    raise SystemExit("system.prop is missing from the package stage")

files = []
for path in sorted(p for p in root.rglob("*.so") if p.is_file()):
    rel = path.relative_to(root).as_posix()
    header = subprocess.check_output([readelf, "-h", str(path)], text=True)
    dynamic = subprocess.check_output([readelf, "-d", str(path)], text=True)
    elf_class = re.search(r"Class:\s+(ELF\d+)", header)
    machine = re.search(r"Machine:\s+(.+)", header)
    soname = re.search(r"\(SONAME\).*?\[([^]]+)\]", dynamic)
    if not elf_class or not machine or not soname:
        raise SystemExit(f"ELF metadata is incomplete: {rel}")
    needed = re.findall(r"\(NEEDED\).*?\[([^]]+)\]", dynamic)
    runpath_match = re.search(r"\((?:RUNPATH|RPATH)\).*?\[([^]]*)\]", dynamic)
    files.append({
        "source_path": rel,
        "size_bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "destination": rel,
        "elf_class": elf_class.group(1),
        "machine": machine.group(1).strip(),
        "soname": soname.group(1),
        "needed": needed,
        "runpath": runpath_match.group(1) if runpath_match else None
    })

if len(files) != 10:
    raise SystemExit(f"Expected ten Mesa libraries, found {len(files)}")
required = {
    "lib/egl/libEGL_mesa.so", "lib/egl/libGLESv1_CM_mesa.so",
    "lib/egl/libGLESv2_mesa.so", "lib/egl/libgallium_dri.so",
    "lib/hw/vulkan.panvk.so", "lib64/egl/libEGL_mesa.so",
    "lib64/egl/libGLESv1_CM_mesa.so", "lib64/egl/libGLESv2_mesa.so",
    "lib64/egl/libgallium_dri.so", "lib64/hw/vulkan.panvk.so"
}
if {entry["source_path"] for entry in files} != required:
    raise SystemExit("Mesa package has an unexpected library layout")

props = {}
for line in system_prop.read_text().splitlines():
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    if "=" not in line:
        raise SystemExit(f"Invalid system.prop line: {line}")
    key, value = line.split("=", 1)
    props[key.strip()] = value.strip()
if props != {"ro.hardware.egl": "mesa", "ro.hardware.vulkan": "panvk"}:
    raise SystemExit("system.prop must define only the approved Mesa EGL and PanVK properties")

manifest = {"schema_version": 1, "files": files}
(root / "library-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
mesa_version = os.environ.get("MESA_VERSION", "").strip()
if not mesa_version:
    raise SystemExit("MESA_VERSION is required; read it from the Mesa checkout VERSION file")
mesa_commit = os.environ.get("MESA_COMMIT", "unknown")
package = {
    "schema_version": 1,
    "package_id": "com.mesa.patcher.mesa.rock-stone.mt6789",
    "name": "Mesa Panfrost + PanVK for Rock / Stone",
    "version": os.environ.get("PACKAGE_VERSION", "0.1.0-dev"),
    "target": {
        "devices": ["redmi-11-prime-4g", "poco-m5"],
        "soc": "MT6789",
        "gpu": "Mali-G57 MC2"
    },
    "abis": ["armeabi-v7a", "arm64-v8a"],
    "drivers": ["Panfrost", "PanVK"],
    "mesa_version": mesa_version,
    "driver_builds": {
        "Panfrost": {"version": mesa_version, "version_source": "Mesa VERSION", "mesa_commit": mesa_commit},
        "PanVK": {"version": mesa_version, "version_source": "Mesa VERSION", "mesa_commit": mesa_commit}
    },
    "system_prop_sha256": hashlib.sha256(system_prop.read_bytes()).hexdigest(),
    "source": {
        "repository": "Anomali1304/mesa-poco-m5",
        "commit": os.environ.get("GITHUB_SHA", "unknown"),
        "mesa_ref": os.environ.get("MESA_REF", "main"),
        "mesa_commit": os.environ.get("MESA_COMMIT", "unknown"),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID", "unknown"),
        "workflow_run_number": os.environ.get("GITHUB_RUN_NUMBER", "unknown")
    }
}
(root / "mesa-patch.json").write_text(json.dumps(package, indent=2) + "\n")
print(f"Generated package metadata for {len(files)} ELF libraries.")
