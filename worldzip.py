"""Back up stopped Minecraft Java world folders and verify ZIP contents."""

import argparse
import os
import stat
import zipfile
from pathlib import Path


def check(path):
    with zipfile.ZipFile(path) as z:
        names = set()
        roots = set()
        levels = set()
        for entry in z.infolist():
            name = entry.filename
            parts = name.rstrip("/").split("/")
            if (
                not name
                or name.casefold() in names
                or "\\" in name
                or ":" in name
                or any(p in ("", ".", "..") for p in parts)
                or stat.S_ISLNK(entry.external_attr >> 16)
            ):
                raise ValueError(f"Unsafe or duplicate member: {name}")
            names.add(name.casefold())
            roots.add(parts[0])
            if (
                len(parts) == 2
                and parts[1] == "level.dat"
                and entry.file_size
                and not entry.is_dir()
            ):
                levels.add(parts[0])
        if not roots or roots != levels:
            raise ValueError("Each top-level world needs a nonempty level.dat")
        bad = z.testzip()
        if bad:
            raise ValueError(f"CRC mismatch: {bad}")
        return sorted(roots)


def reject_link(path):
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError(f"Linked path: {path}")


def create(output, worlds):
    seen = set()
    for w in worlds:
        reject_link(w)
        if not w.name or w.name.casefold() in seen or not (w / "level.dat").is_file():
            raise ValueError(f"Missing level.dat or duplicate world name: {w}")
        seen.add(w.name.casefold())
        if output.resolve().is_relative_to(w.resolve()):
            raise ValueError("Store the archive outside the world folders")

    def fail(error):
        raise error

    with output.open("xb") as f:
        try:
            with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as z:
                for world in worlds:
                    for root, dirs, files in os.walk(world, onerror=fail):
                        for d in dirs:
                            reject_link(Path(root) / d)
                        for filename in files:
                            path = Path(root) / filename
                            reject_link(path)
                            if not path.is_file():
                                raise ValueError(f"Special file: {path}")
                            if path == world / "session.lock":
                                continue
                            z.write(path, path.relative_to(world.parent))
            f.flush()
            return check(output)
        except BaseException:
            f.close()
            output.unlink(missing_ok=True)
            raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    c = sub.add_parser("create")
    c.add_argument("output", type=Path)
    c.add_argument("worlds", nargs="+", type=Path)
    c.add_argument(
        "--stopped", action="store_true", required=True, help="Confirm server shutdown"
    )
    sub.add_parser("verify").add_argument("output", type=Path)
    a = p.parse_args()
    try:
        roots = create(a.output, a.worlds) if a.action == "create" else check(a.output)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as e:
        p.exit(1, f"Backup error: {e}\n")
    print("Verified:", ", ".join(roots))


if __name__ == "__main__":
    main()
