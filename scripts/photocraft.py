"""PhotoCraft CLI runner."""

import shutil
import subprocess


def find_photocraft():
    """Return the PhotoCraft CLI path."""
    binary = shutil.which("photocraft-cli")
    if not binary:
        raise RuntimeError("photocraft-cli belum tersedia di PATH")
    return binary


def run(image, result, auto_contrast=False):
    """Run photocraft-cli on image and write the result to result.jpg."""
    command = [find_photocraft(), "run", str(image)]
    if auto_contrast:
        command += ["--cmd", "image.autoContrast"]
    command += ["--quality", "95", "--out", str(result)]
    subprocess.run(command, check=True)
