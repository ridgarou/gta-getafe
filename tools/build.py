"""Import, test and package a self-contained Windows x64 build with Godot 4.7.2."""
from __future__ import annotations

import argparse
import hashlib
import mmap
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import zipfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "windows"
EXE = OUT / "GetafeK13.exe"
VERSION = re.search(r'config/version="([\d.]+)"', (ROOT / 'project.godot').read_text('utf-8'))[1]
ARCHIVE = f"GetafeK13-{VERSION}-Windows-x64.zip"
TESTS = ["world_check", "cerro", "guide", "streets", "navigation", "panorama", "driver", "motion", "crossings", "gameplay", "save"]
LICENSES = [ROOT / "docs" / "licencias" / f"Godot-{name}.txt" for name in ("LICENSE", "COPYRIGHT")]
LICENSES += [ROOT / "docs" / "licencias" / name for name in ("ODbL-1.0.txt", "FUENTES.txt")]
LICENSES += [ROOT / "assets" / "fonts" / f"{family}-OFL.txt" for family in ("Barlow", "Outfit")]


def command(*args: str, log: str, success: str = "") -> None:
    print("+", *args, flush=True)
    result = subprocess.run(args, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace",
                            timeout=480 if log in ("export", "import") else 210)
    text = result.stdout + result.stderr
    (ROOT / "build" / (log + ".log")).write_text(text, encoding="utf-8")
    # Godot may return success for a script parse error at startup.
    if result.returncode or "SCRIPT ERROR:" in text or "SHADER ERROR:" in text or success not in text:
        print(text[-4500:])
        raise SystemExit(f"Godot failed. See build/{log}.log")
    if success:
        print(text.strip().splitlines()[-1], flush=True)


def check_windows(path: Path) -> None:
    # Validate a GUI executable for the AMD64 machine type and embedded PCK.
    with path.open("rb") as f:
        if f.read(2) != b"MZ":
            raise ValueError(f"{path} lacks the DOS header")
        f.seek(60)
        offset = struct.unpack("<I", f.read(4))[0]
        f.seek(offset)
        if f.read(6) != b"PE\0\0\x64\x86":
            raise ValueError("Expected Windows AMD64 PE")
        f.seek(offset + 24 + 68)
        if f.read(2) != b"\x02\x00":
            raise ValueError("Console builds are not supported")
        f.seek(-128, os.SEEK_END)
        if b"GDPC" not in f.read():
            raise ValueError("Missing embedded Godot PCK trailer")
        # These maps are opened with FileAccess, not ResourceLoader. The
        # exported game must contain the original streams unchanged.
        with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as payload:
            for image in [ROOT / "world" / "detail.json", ROOT / "world" / "zoom.k13", *sorted((ROOT / "assets" / "materials").glob("*.jpg")), ROOT / "assets" / "postales.jpg", ROOT / "world" / "aerial0.webp", ROOT / "world" / "aerial1.webp", ROOT / "world" / "aerial_centre.webp"]:
                if payload.find(image.read_bytes()) < 0:
                    raise ValueError(f"Missing resource from embedded data: {image.name}")


def checksum(filename: Path) -> str:
    h = hashlib.sha256()
    with filename.open("rb") as f:
        for chunk in iter(lambda: f.read(2 ** 20), b""):
            h.update(chunk)
    return h.hexdigest()


def package(dest: Path) -> None:
    check_windows(EXE)
    dest.mkdir(parents=True, exist_ok=True)
    tmp = dest / (ARCHIVE + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as z:
        z.write(EXE, "GetafeK13/GetafeK13.exe")
        manual = (ROOT / "docs" / "LEEME.txt").read_text("utf-8").replace("\n", "\r\n")
        z.writestr("GetafeK13/LEEME.txt", manual.encode("utf-8-sig"))
        for path in LICENSES:
            z.write(path, "GetafeK13/Licencias/" + path.name)
    with zipfile.ZipFile(tmp) as z:
        bad_file = z.testzip()
        if bad_file or len(z.infolist()) != len(LICENSES) + 2:
            raise ValueError(f"Bad ZIP structure or CRC in {bad_file}")
        if hashlib.sha256(z.read("GetafeK13/GetafeK13.exe")).hexdigest() != checksum(EXE):
            raise ValueError("The archived game differs from the original build")
    result = tmp.replace(dest / ARCHIVE)
    digest = checksum(result)
    (dest / "SHA256SUMS.txt").write_text(f"{digest}  {result.name}\n", encoding="ascii", newline="\n")
    print(f"{result} · {result.stat().st_size/2**20:.1f} MiB\nSHA256 {digest}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT", "godot"), help="Path to Godot 4.7.2 Standard")
    parser.add_argument("--out", type=Path, default=ROOT / "dist", help="Where to put the ZIP")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--test-only", action="store_true", help="Import and run the test suites only")
    mode.add_argument("--package-only", action="store_true", help="Package an existing build/windows/GetafeK13.exe")
    args = parser.parse_args()
    if not args.package_only:
        exe = shutil.which(args.godot)
        if not exe:
            raise SystemExit(f"Godot not found: {args.godot}")
        version = subprocess.check_output([exe, "--version"], text=True).strip()
        if not version.startswith("4.7.2.stable"):
            raise SystemExit(f"Use Godot 4.7.2.stable with its export templates. Found {version}.")
        OUT.mkdir(exist_ok=True, parents=True)
        (OUT.parent / ".gdignore").touch()
        command(exe, "--headless", "--import", log="import")
        for test in TESTS:
            command(exe, "--headless", "--script", f"res://tests/{test}.gd", log=test, success="0 failures")
        if args.test_only:
            return
        # A failed export must never silently package a previous version.
        with tempfile.TemporaryDirectory(dir=OUT) as work:
            fresh = Path(work) / EXE.name
            command(exe, "--headless", "--export-release", "Windows Desktop", str(fresh), log="export")
            check_windows(fresh)
            fresh.replace(EXE)
    package(args.out.resolve())


if __name__ == "__main__":
    main()
