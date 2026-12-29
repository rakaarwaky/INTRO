#!/usr/bin/env python3
"""Reduce a bright veil on JPG or PNG photos with a graduated contrast correction."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from color_correct import IMAGE_EXTENSIONS


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "Edited"
CONTRAST_CURVE = "0/0 0.10/0.045 0.25/0.17 0.45/0.40 0.70/0.69 1/1"


def remove_haze(ffmpeg, source, output):
    # Blend more of the corrected image toward the bottom, where the veil is strongest.
    weight = "0.18+0.72*clip((Y/H-0.45)/0.45,0,1)"
    filters = (
        "[0:v]format=gbrp16le,split[original][base];"
        f"[base]curves=master='{CONTRAST_CURVE}'[corrected];"
        f"[original][corrected]blend=all_expr='A+(B-A)*({weight})'"
    )
    with tempfile.TemporaryDirectory(prefix=".haze-removal-", dir=output.parent) as directory:
        result = Path(directory) / "dehazed.jpg"
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-i", str(source),
             "-filter_complex_threads", "1", "-filter_complex", filters, "-frames:v", "1",
             "-q:v", "2", "-pix_fmt", "yuvj444p", "-f", "image2", "-update", "1", str(result)],
            check=True,
        )
        os.link(result, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="+", help="JPG or PNG paths separated by commas")
    args = parser.parse_args()
    paths = [part.strip() for part in " ".join(args.image).split(",")]
    if any(not path for path in paths):
        parser.error("provide an image path between commas")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        parser.error("FFmpeg is required and must be available in PATH")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = False
    for path in paths:
        source = Path(path).expanduser().absolute()
        output = OUTPUT_DIR / f"{source.stem}_Dehazed.jpg"
        try:
            if not source.is_file():
                raise ValueError("input file does not exist")
            if source.suffix.lower() not in IMAGE_EXTENSIONS:
                raise ValueError("expected a JPG or PNG file")
            if output.exists() or output.is_symlink():
                raise FileExistsError(f"output already exists: {output}")
            remove_haze(ffmpeg, source, output)
            print(output, flush=True)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"{source}: {error}", file=sys.stderr, flush=True)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
