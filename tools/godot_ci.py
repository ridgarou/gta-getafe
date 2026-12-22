"""Install the pinned Standard editor and Windows templates for Linux CI.

Only the five named binaries below are extracted. A restored Actions cache is
checked against the same digests as newly downloaded files before execution.
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

VERSION = "4.7.2-stable"
SOURCE = f"https://github.com/godotengine/godot-builds/releases/download/{VERSION}/"
EDITOR = f"Godot_v{VERSION}_linux.x86_64"
TEMPLATES = f"Godot_v{VERSION}_export_templates.tpz"
SHA256 = {
    EDITOR + ".zip": "cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4",
    TEMPLATES: "f298490b8d44d934be425a5a65a51bf15f422428b229a06a6e11d9ffea248011",
    EDITOR: "8d106cbe6144c2dc7e881d61d2429c1a8a76e6b22ef48bd5e48dcf934953f71e",
    "windows_release_x86_64.exe": "d34d36f3be1a6c49c56525ae86469b92e4f417ddf0b43cf00dd80c385c4b0562",
    "windows_release_x86_64_console.exe": "52bdcae9068e8d23b840e5c63b0c1798ffe2cb66144e5c4bc7af11fb8c8600df",
    "windows_debug_x86_64.exe": "51498b72b3a237f882ebd7d1787f06a4bc1eaf0572daab93837adcfd3cfdc107",
    "windows_debug_x86_64_console.exe": "5514c7645ee897a01f540d3cf22ede5badf92394521a08bfab66a54d7369e6e6",
}


def valid(path: Path) -> bool:
    if not path.is_file() or path.is_symlink():
        return False
    sha = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest() == SHA256[path.name]


def install(root: Path) -> None:
    target = root / "data/godot/export_templates" / VERSION.replace("-", ".")
    target.mkdir(exist_ok=True, parents=True)
    windows = [name for name in SHA256 if name.startswith("windows_")]
    for archive, folder, files in [(EDITOR + ".zip", root, [EDITOR]), (TEMPLATES, target, windows)]:
        if all(valid(folder / name) for name in files):
            print("Verified cached", archive)
            continue
        with tempfile.TemporaryDirectory(dir=root) as work:
            package = Path(work) / archive
            subprocess.run(["curl", "--location", "--fail", "--silent", "--show-error",
                            "--retry", "3", "--max-time", "600", SOURCE + archive,
                            "--output", str(package)], check=True)
            if not valid(package):
                raise ValueError(f"Incorrect SHA-256 for {archive}")
            with zipfile.ZipFile(package) as bundle:
                for name in files:
                    member = name if name == EDITOR else "templates/" + name
                    temp = Path(work) / name
                    with bundle.open(member) as f, temp.open("wb") as out:
                        shutil.copyfileobj(f, out)
                    if not valid(temp):
                        raise ValueError(f"Incorrect SHA-256 for {name}")
                    temp.replace(folder / name)
    (root / EDITOR).chmod(0o755)
    (target / "version.txt").write_text(VERSION.replace("-", ".") + "\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    install(parser.parse_args().folder.resolve())
