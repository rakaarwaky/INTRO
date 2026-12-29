#!/usr/bin/env python3
"""Install the kkn command and its RAW decoder for the current user."""

from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile


def main():
    script = Path(__file__).resolve().with_name("color_correct.py")
    bin_dir = Path.home() / ".local/bin"
    command = bin_dir / "kkn"
    decoder_dir = Path.home() / ".local/share/kkn"
    decoder = decoder_dir / "usr/bin/dcraw_emu"

    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg is required. Install ffmpeg first.")
    if command.is_symlink() and command.resolve() != script:
        raise RuntimeError(f"{command} already points to another command")
    if command.exists() and not command.is_symlink():
        raise RuntimeError(f"{command} already exists")

    if not shutil.which("dcraw_emu") and not decoder.is_file():
        if not shutil.which("apt-get") or not shutil.which("dpkg-deb"):
            raise RuntimeError("Install LibRaw's dcraw_emu before running this installer.")
        with tempfile.TemporaryDirectory(prefix="kkn-install-") as directory:
            subprocess.run(["apt-get", "download", "libraw-bin"], cwd=directory, check=True)
            packages = list(Path(directory).glob("libraw-bin_*.deb"))
            if len(packages) != 1:
                raise RuntimeError("Could not find the downloaded libraw-bin package")
            decoder_dir.mkdir(parents=True, exist_ok=True)
            subprocess.run(["dpkg-deb", "-x", str(packages[0]), str(decoder_dir)], check=True)
        result = subprocess.run(["ldd", str(decoder)], capture_output=True, text=True, check=True)
        if "not found" in result.stdout:
            raise RuntimeError(f"Missing libraries for dcraw_emu:\n{result.stdout}")

    bin_dir.mkdir(parents=True, exist_ok=True)
    if not command.is_symlink():
        command.symlink_to(script)
    script.chmod(script.stat().st_mode | 0o111)
    print(f"Installed {command} -> {script}")
    if str(bin_dir) not in os.environ.get("PATH", "").split(os.pathsep):
        print(f"Add {bin_dir} to PATH to use kkn from your terminal.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(f"Installation failed: {error}")
