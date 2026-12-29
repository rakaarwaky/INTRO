#!/usr/bin/env python3
"""Install kkn and a local RawTherapee runtime on Debian or Ubuntu."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from haze_removal import INSTALL_DIR


def install_rawtherapee():
    if shutil.which("rawtherapee-cli") or (INSTALL_DIR / "usr/bin/rawtherapee-cli-kkn").is_file():
        return
    if not shutil.which("apt-get") or not shutil.which("dpkg-deb"):
        raise RuntimeError("Pasang rawtherapee-cli terlebih dahulu")
    if os.uname().machine != "x86_64":
        raise RuntimeError("Instalasi lokal mendukung x86_64. Pasang rawtherapee-cli melalui paket sistem")
    with tempfile.TemporaryDirectory(prefix="kkn-install-") as temp:
        simulation = subprocess.run(
            ["apt-get", "-s", "install", "rawtherapee"],
            check=True, capture_output=True, text=True,
        )
        packages = [line.split()[1] for line in simulation.stdout.splitlines() if line.startswith("Inst ")]
        if "rawtherapee" not in packages:
            raise RuntimeError("Paket RawTherapee tidak ditemukan")
        subprocess.run(["apt-get", "download", *packages], cwd=temp, check=True)
        INSTALL_DIR.mkdir(parents=True, exist_ok=True)
        for package in Path(temp).glob("*.deb"):
            subprocess.run(["dpkg-deb", "-x", str(package), str(INSTALL_DIR)], check=True)

    binary = INSTALL_DIR / "usr/bin/rawtherapee-cli"
    old_path = b"/usr/share/rawtherapee\0"
    new_path = b"/proc/self/cwd/rtdata\0"
    content = binary.read_bytes()
    if old_path not in content or len(new_path) > len(old_path):
        raise RuntimeError("Paket RawTherapee tidak mendukung instalasi lokal")
    runtime = binary.with_name("rawtherapee-cli-kkn")
    runtime.write_bytes(content.replace(old_path, new_path.ljust(len(old_path), b"\0")))
    runtime.chmod(0o755)
    data = INSTALL_DIR / "rtdata"
    if not data.exists():
        data.symlink_to("usr/share/rawtherapee", target_is_directory=True)
    env = os.environ.copy()
    env["LD_LIBRARY_PATH"] = str(INSTALL_DIR / "usr/lib/x86_64-linux-gnu") + os.pathsep + env.get("LD_LIBRARY_PATH", "")
    result = subprocess.run(["ldd", str(runtime)], env=env, capture_output=True, text=True, check=True)
    if "not found" in result.stdout:
        runtime.unlink()
        raise RuntimeError(f"Library RawTherapee belum tersedia:\n{result.stdout}")


def main():
    if not shutil.which("photocraft-cli"):
        raise RuntimeError("Pasang photocraft-cli terlebih dahulu dan pastikan tersedia di PATH")
    script = Path(__file__).resolve().with_name("color_correct.py")
    command = Path.home() / ".local/bin/kkn"
    if command.is_symlink() and command.resolve() != script:
        raise RuntimeError(f"{command} sudah menunjuk ke program lain")
    if command.exists() and not command.is_symlink():
        raise RuntimeError(f"{command} sudah ada")
    install_rawtherapee()
    command.parent.mkdir(parents=True, exist_ok=True)
    script.chmod(script.stat().st_mode | 0o111)
    if not command.is_symlink():
        command.symlink_to(script)
    print(f"Siap: {command}")
    if str(command.parent) not in os.environ.get("PATH", "").split(os.pathsep):
        print(f"Tambahkan {command.parent} ke PATH")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Instalasi gagal: {error}")
