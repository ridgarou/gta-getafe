"""Verify the ZIP checksum and start its embedded Windows game in isolation."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile


def smoke(source: Path, wine: str = "") -> None:
    entries = (source / "SHA256SUMS.txt").read_text("ascii").splitlines()
    # Only the last manifest entry is current. The download branch retains old ZIPs.
    current = re.fullmatch(r"([a-f0-9]{64})  (GetafeK13-(\d+\.\d+\.\d+)-Windows-x64\.zip)",
                           entries[-1] if entries else "")
    if current is None:
        raise ValueError("Malformed SHA256SUMS.txt")
    expected, name, version = current.groups()
    archive = source / name
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    if checksum != expected:
        raise ValueError("Unexpected archive hash")
    with tempfile.TemporaryDirectory(prefix="Prueba Getafe ") as temp:
        dest = Path(temp)
        exe = dest / "GetafeK13.exe"
        with zipfile.ZipFile(archive) as bundle:
            if bundle.testzip() is not None:
                raise ValueError("CRC error")
            if "GetafeK13/LEEME.txt" not in bundle.namelist():
                raise ValueError("Missing player guide")
            with bundle.open("GetafeK13/GetafeK13.exe") as file, exe.open("wb") as target:
                shutil.copyfileobj(file, target)
        out = dest / "prueba.log"
        cmd = ([wine] if wine else []) + [str(exe), "--headless", "--audio-driver", "Dummy",
                    "--log-file", "prueba.log", "--quit-after", "30", "--", "--verificar"]
        env = os.environ.copy()
        if not wine:
            env["APPDATA"] = env["LOCALAPPDATA"] = str(dest)
        result = subprocess.run(cmd, cwd=dest, capture_output=True, timeout=100, env=env)
        text = out.read_text("utf-8", errors="replace") if out.is_file() else ""
        text += (result.stdout + result.stderr).decode("utf-8", errors="replace")
        print(text[-3600:])
        if (result.returncode or f"K13 {version}" not in text or "K13 ready" not in text
                or "SCRIPT ERROR:" in text or "SHADER ERROR:" in text or "ERROR:" in text):
            raise RuntimeError(f"Windows smoke test failed, status {result.returncode}")
        if "K13 VERIFY OK" not in text:
            raise RuntimeError("The packaged game did not complete its controls and map checks")
        print("Verified Windows build", archive.name, checksum)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--wine", default="")
    args = parser.parse_args()
    smoke(args.folder.resolve(), args.wine)
