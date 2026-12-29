#!/usr/bin/env python3
"""RawTherapee haze removal with camera white balance."""

import os
from pathlib import Path
import shutil
import subprocess

INSTALL_DIR = Path.home() / ".local/share/kkn/rawtherapee"
PROFILE = """[Version]
Version=352

[Exposure]
Auto=true
HistogramMatching=false

[White Balance]
Enabled=true
Setting=Camera

[Dehaze]
Enabled=true
Strength=50
Depth=25
Saturation=50
"""


def develop(source, output, workdir, settings=PROFILE):
    local_binary = INSTALL_DIR / "usr/bin/rawtherapee-cli-kkn"
    executable = str(local_binary) if local_binary.is_file() else shutil.which("rawtherapee-cli")
    if not executable:
        raise RuntimeError("RawTherapee belum tersedia. Jalankan python3 scripts/install.py")
    profile = workdir / "haze.pp3"
    profile.write_text(settings)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = env.get("OMP_NUM_THREADS", "4")
    cwd = None
    if executable == str(local_binary):
        cwd = INSTALL_DIR
        libdir = INSTALL_DIR / "usr/lib/x86_64-linux-gnu"
        env["LD_LIBRARY_PATH"] = str(libdir) + os.pathsep + env.get("LD_LIBRARY_PATH", "")
    subprocess.run(
        [executable, "-p", str(profile), "-t", "-b16", "-o", str(output), "-c", str(source)],
        check=True, cwd=cwd, env=env,
    )
    if not output.is_file():
        raise RuntimeError("RawTherapee tidak menghasilkan gambar")
