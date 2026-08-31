# -*- coding: utf-8 -*-
"""
NVDA Add-on Packaging and Release Builder.
Bundles the addon/ directory into a standard .nvda-addon zip archive and computes SHA-256.
"""

import os
import sys
import zipfile
import hashlib
from typing import Tuple, Dict


def parse_manifest(manifest_path: str) -> Dict[str, str]:
    """Parse sectionless NVDA manifest.ini file."""
    manifest = {}
    with open(manifest_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                manifest[k] = v
    return manifest


def build_addon(source_dir: str = "addon", output_dir: str = "dist") -> Tuple[str, str, Dict[str, str]]:
    """Package the add-on folder into a .nvda-addon file."""
    manifest_path = os.path.join(source_dir, "manifest.ini")
    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Missing manifest.ini at {manifest_path}")

    manifest = parse_manifest(manifest_path)
    name = manifest.get("name", "accessible_n8n")
    version = manifest.get("version", "1.0.0")

    os.makedirs(output_dir, exist_ok=True)
    addon_filename = f"{name}-{version}.nvda-addon"
    output_path = os.path.join(output_dir, addon_filename)

    print(f"Building {addon_filename} from {source_dir}...")

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for root, dirs, files in os.walk(source_dir):
            for file in files:
                if file.endswith((".pyc", ".pyo", ".git", ".DS_Store")):
                    continue
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, source_dir)
                zip_file.write(file_path, rel_path)
                print(f"  + Added: {rel_path}")

    # Compute SHA-256
    sha256 = hashlib.sha256()
    with open(output_path, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    checksum = sha256.hexdigest()

    file_size_kb = os.path.getsize(output_path) / 1024.0
    print("\n================ BUILD SUCCESSFUL ================")
    print(f"Package:  {output_path}")
    print(f"Size:     {file_size_kb:.2f} KB")
    print(f"SHA-256:  {checksum}")
    print("===================================================\n")

    return output_path, checksum, manifest


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(base_dir, "addon")
    dist = os.path.join(base_dir, "dist")
    build_addon(src, dist)
