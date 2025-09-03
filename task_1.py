#!/usr/bin/env python3
"""
Recursively copy files from a source directory into a destination directory,
sorting them into subfolders named by file extension.

Usage:
    python task_1.py /path/to/src
    python task_1.py /path/to/src /path/to/dest

If destination is not provided, it defaults to a folder named "dist"
beside the source directory (i.e., src.parent / "dist").
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Tuple


def parse_args() -> Tuple[Path, Path]:
    parser = argparse.ArgumentParser(
        description="Recursively copy files and sort them into subfolders by file extension."
    )
    parser.add_argument("src", type=Path, help="Path to the source directory")
    parser.add_argument(
        "dest",
        type=Path,
        nargs="?",
        help='Path to destination directory (defaults to "dist" next to source)',
    )
    args = parser.parse_args()

    src = args.src.resolve()
    if not src.exists() or not src.is_dir():
        raise SystemExit(f"Error: source path does not exist or is not a directory: {src}")

    # Default destination = <src.parent>/dist if not provided
    dest = args.dest.resolve() if args.dest else (src.parent / "dist").resolve()

    # Create destination if needed
    dest.mkdir(parents=True, exist_ok=True)
    return src, dest


def extension_folder(file_path: Path) -> str:
    """
    Decide the subfolder name based on file extension.
    - Uses the LAST suffix (e.g., .gz from archive.tar.gz).
      If you prefer full suffix chain ("tar.gz"), use: ''.join(file_path.suffixes).
    - Files without extension go to "no_ext".
    """
    ext = file_path.suffix.lower().lstrip(".")
    return ext if ext else "no_ext"


def unique_target_path(dest_dir: Path, filename: str) -> Path:
    """
    Ensure we don’t overwrite existing files in dest_dir:
    if <name> exists, try <name>_1, <name>_2, ...
    """
    target = dest_dir / filename
    if not target.exists():
        return target

    stem = target.stem
    suffix = target.suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def safe_copy(src_file: Path, dest_root: Path) -> None:
    """
    Copy a single file into a subfolder (by extension) under dest_root.
    Handles collisions by adding numeric suffixes.
    """
    subfolder = extension_folder(src_file)
    out_dir = dest_root / subfolder
    out_dir.mkdir(parents=True, exist_ok=True)

    target_path = unique_target_path(out_dir, src_file.name)
    try:
        shutil.copy2(src_file, target_path)
        print(f"[COPIED] {src_file} -> {target_path}")
    except PermissionError:
        print(f"[WARN] Permission denied: {src_file}")
    except OSError as e:
        print(f"[WARN] Failed to copy {src_file}: {e}")


def walk_and_copy(src: Path, dest_root: Path, stats: dict) -> None:
    """
    Recursively traverse the source directory.
    - If an item is a directory, recurse into it (skipping dest_root if it’s inside src).
    - If an item is a file, copy it via safe_copy().
    """
    try:
        for item in src.iterdir():
            # Skip the destination tree if it is inside the source
            try:
                if dest_root in item.resolve().parents or item.resolve() == dest_root:
                    # Don’t recurse into destination folder when dest ⊂ src
                    continue
            except Exception:
                # In rare cases resolve() can fail due to permissions; ignore and continue
                pass

            if item.is_dir():
                walk_and_copy(item, dest_root, stats)
            elif item.is_file():
                safe_copy(item, dest_root)
                stats["files"] += 1
            else:
                # Symlinks or special files can be skipped
                continue
    except PermissionError:
        print(f"[WARN] Permission denied: {src}")
    except OSError as e:
        print(f"[WARN] Failed to read directory {src}: {e}")


def main() -> None:
    src, dest = parse_args()
    print(f"[INFO] Source:      {src}")
    print(f"[INFO] Destination: {dest}")

    stats = {"files": 0}
    walk_and_copy(src, dest, stats)

    print(f"[DONE] Copied {stats['files']} file(s) into: {dest}")
    print("[DONE] Sorted into subfolders by extension (e.g., jpg, pdf, no_ext).")


if __name__ == "__main__":
    main()
