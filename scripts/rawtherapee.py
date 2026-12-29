"""RawTherapee CLI runner shared by the correction mode modules."""

import os
from pathlib import Path
import shutil
import subprocess

INSTALL_DIR = Path.home() / ".local/share/kkn/rawtherapee"
LOCAL_BINARY = INSTALL_DIR / "usr/bin/rawtherapee-cli-kkn"


def find_executable():
    """Return the RawTherapee executable and its working directory."""
    if LOCAL_BINARY.is_file():
        return str(LOCAL_BINARY), INSTALL_DIR
    executable = shutil.which("rawtherapee-cli")
    if executable is None:
        raise RuntimeError("RawTherapee belum tersedia. Jalankan python3 scripts/install.py")
    return executable, None


def is_installed():
    """Return True if a RawTherapee executable is available."""
    try:
        find_executable()
    except RuntimeError:
        return False
    return True


def run_pipeline(source, output, workdir, settings):
    """Write settings to a profile file in workdir and run the RawTherapee CLI on source."""
    executable, cwd = find_executable()
    profile = workdir / "rawtherapee.pp3"
    profile.write_text(settings)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = env.get("OMP_NUM_THREADS", "4")
    if cwd is not None:
        libdir = cwd / "usr/lib/x86_64-linux-gnu"
        env["LD_LIBRARY_PATH"] = str(libdir) + os.pathsep + env.get("LD_LIBRARY_PATH", "")
    command = [executable, "-p", str(profile), "-t", "-b16", "-o", str(output), "-c", str(source)]
    subprocess.run(command, check=True, cwd=cwd, env=env)
    if not output.is_file():
        raise RuntimeError("RawTherapee tidak menghasilkan gambar")
