"""PhotoCraft CLI runner."""

import shutil
import subprocess


def find_photocraft():
    """Palauttaa PhotoCraft-komentorivun polku."""
    binary = shutil.which("photocraft-cli")
    if not binary:
        raise RuntimeError("photocraft-cli belum tersedia di PATH")
    return binary


def run(image, result, auto_contrast=False):
    """Aja photocraft-cli:run image -> result.jpg."""
    command = [find_photocraft(), "run", str(image)]
    if auto_contrast:
        command += ["--cmd", "image.autoContrast"]
    command += ["--quality", "95", "--out", str(result)]
    subprocess.run(command, check=True)
