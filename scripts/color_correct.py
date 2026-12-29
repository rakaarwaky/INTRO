#!/usr/bin/env python3
"""Koreksi foto menggunakan PhotoCraft dan RawTherapee."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from chromatic_removal import develop as develop_chromatic
from denoise import develop as develop_denoise
from full_correction import develop as develop_full
from haze_removal import develop as develop_haze
from photocraft import run as run_photocraft

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "Edited"
EXTENSIONS = {".cr2", ".cr3", ".crw", ".jpg", ".jpeg", ".png", ".tif", ".tiff"}
RAW_EXTENSIONS = {".cr2", ".cr3", ".crw"}
MODES = ("color", "haze", "run", "denoise", "chromatic")

# Mode -> develop() that produces the developed.tif handed to PhotoCraft.
DEVELOPERS = {
    "haze": develop_haze,
    "run": develop_full,
    "denoise": develop_denoise,
    "chromatic": develop_chromatic,
}


def process(source, output, mode):
    with tempfile.TemporaryDirectory(prefix=".kkn-", dir=output.parent) as temp:
        workdir = Path(temp)
        image = source
        developer = DEVELOPERS.get(mode)
        if developer is not None:
            image = workdir / "developed.tif"
            developer(source, image, workdir)
        result = workdir / "result.jpg"
        run_photocraft(image, result, auto_contrast=mode in ("color", "run"))
        os.link(result, output)


def main():
    parser = argparse.ArgumentParser(prog="kkn", description="Koreksi foto ke folder Edited")
    parser.add_argument("mode", choices=MODES,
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
            if args.mode == "chromatic" and source.suffix.lower() not in RAW_EXTENSIONS:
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
