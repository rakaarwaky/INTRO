#!/usr/bin/env python3
"""Koreksi foto menggunakan PhotoCraft dan RawTherapee."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from haze_removal import develop
from denoise import PROFILE as DENOISE_PROFILE
from chromatic_removal import PROFILE as CHROMATIC_PROFILE

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "Edited"
EXTENSIONS = {".cr2", ".cr3", ".crw", ".jpg", ".jpeg", ".png", ".tif", ".tiff"}


def process(source, output, mode):
    photocraft = shutil.which("photocraft-cli")
    if not photocraft:
        raise RuntimeError("photocraft-cli belum tersedia di PATH")
    with tempfile.TemporaryDirectory(prefix=".kkn-", dir=output.parent) as temp:
        workdir = Path(temp)
        image = source
        if mode in ("haze", "run", "denoise", "chromatic"):
            image = workdir / "developed.tif"
            if mode == "denoise":
                develop(source, image, workdir, DENOISE_PROFILE)
            elif mode == "chromatic":
                develop(source, image, workdir, CHROMATIC_PROFILE)
            else:
                develop(source, image, workdir)

        result = workdir / "result.jpg"
        command = [photocraft, "run", str(image)]
        if mode in ("color", "run"):
            command += ["--cmd", "image.autoContrast"]
        command += ["--quality", "95", "--out", str(result)]
        subprocess.run(command, check=True)
        os.link(result, output)


def main():
    parser = argparse.ArgumentParser(prog="kkn", description="Koreksi foto ke folder Edited")
    parser.add_argument("mode", choices=("color", "haze", "run", "denoise", "chromatic"),
                        help="pilih color, haze, run, denoise, atau chromatic")
    parser.add_argument("images", nargs="+", help="path foto, pisahkan beberapa foto dengan koma")
    args = parser.parse_args()
    paths = [part.strip() for part in " ".join(args.images).split(",")]
    if any(not part for part in paths):
        parser.error("Masukkan path foto di antara koma")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = False
    for name in paths:
        source = Path(name).expanduser().absolute()
        output = OUTPUT_DIR / f"{source.stem}_{args.mode}.jpg"
        try:
            if not source.is_file():
                raise ValueError("file tidak ditemukan")
            if source.suffix.lower() not in EXTENSIONS:
                raise ValueError("format gambar tidak didukung")
            if args.mode == "chromatic" and source.suffix.lower() not in {".cr2", ".cr3", ".crw"}:
                raise ValueError("chromatic memerlukan file RAW Canon Bayer")
            if output.exists() or output.is_symlink():
                raise FileExistsError(f"hasil sudah ada: {output}")
            process(source, output, args.mode)
            print(f"Hasil: {output}", flush=True)
        except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
            print(f"{source}: {error}", file=sys.stderr, flush=True)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
