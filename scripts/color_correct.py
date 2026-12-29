#!/usr/bin/env python3
"""Develop a Canon RAW or correct a JPEG/PNG and export a JPEG."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


RAW_EXTENSIONS = {".cr2", ".cr3", ".crw"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
RAW_CURVE = "0/0 0.08/0.065 0.22/0.29 0.42/0.56 0.65/0.79 0.85/0.93 1/1"
IMAGE_CURVE = "0/0 0.12/0.075 0.30/0.27 0.52/0.54 0.78/0.82 1/1"


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def correct_image(source, output, raw_decoder, white_balance, crop):
    is_raw = source.suffix.lower() in RAW_EXTENSIONS
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise ValueError("FFmpeg is required. Install ffmpeg and add it to PATH.")
    if is_raw:
        decoder = shutil.which(raw_decoder)
        if decoder is None:
            raise ValueError("LibRaw's dcraw_emu is required. Install libraw-bin or pass --dcraw PATH.")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".color-correct-", dir=output.parent) as directory:
        work = Path(directory)
        image = source
        if is_raw:
            image = work / "decoded.ppm"
            balance_flag = "-a" if white_balance == "auto" else "-w"
            with image.open("wb") as decoded:
                subprocess.run(
                    [decoder, balance_flag, "-H", "2", "-q", "3", "-o", "1",
                     "-g", "2.4", "12.92", "-6", "-Z", "-", str(source)],
                    stdout=decoded, check=True,
                )

        curve = RAW_CURVE if is_raw else IMAGE_CURVE
        filters = ["format=gbrp16le", f"curves=master='{curve}'"]
        if crop:
            width, height = crop
            filters.append(f"crop={width}:{height}")
        corrected = work / "corrected.jpg"
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-i", str(image),
             "-vf", ",".join(filters), "-frames:v", "1", "-q:v", "2", "-pix_fmt", "yuvj444p",
             "-f", "image2", "-update", "1", str(corrected)],
            check=True,
        )
        # Publish only after encoding succeeds and fail if another run created the output.
        os.link(corrected, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="+", help="image paths separated by commas")
    parser.add_argument("-o", "--output", type=Path, help="output JPG path (default: project Edited/<input>_Corrected.jpg)")
    parser.add_argument("--dcraw", default=str(Path.home() / ".local/share/kkn/usr/bin/dcraw_emu") if (Path.home() / ".local/share/kkn/usr/bin/dcraw_emu").is_file() else "dcraw_emu", help="path to LibRaw's dcraw_emu executable")
    parser.add_argument("--white-balance", choices=("camera", "auto"), default="camera",
                        help="white balance mode for RAW input (default: camera)")
    parser.add_argument("--crop", nargs=2, type=positive_int, metavar=("WIDTH", "HEIGHT"),
                        help="center-crop to the given pixel dimensions")
    args = parser.parse_args()

    paths = [part.strip() for part in " ".join(args.image).split(",")]
    if any(not path for path in paths):
        parser.error("provide an image path between commas")
    if args.output and len(paths) > 1:
        parser.error("--output can only be used with one image")

    failed = False
    for path in paths:
        source = Path(path).expanduser().absolute()
        output = args.output or Path(__file__).resolve().parent.parent / "Edited" / f"{source.stem}_Corrected.jpg"
        output = output.expanduser().absolute()
        try:
            if not source.is_file():
                raise ValueError(f"input file does not exist: {source}")
            if source.suffix.lower() not in RAW_EXTENSIONS | IMAGE_EXTENSIONS:
                raise ValueError(f"unsupported input extension: {source.suffix}")
            if output.suffix.lower() not in {".jpg", ".jpeg"}:
                raise ValueError("output must have a .jpg or .jpeg extension")
            if output.exists() or output.is_symlink():
                raise ValueError(f"output already exists: {output}")
            correct_image(source, output, args.dcraw, args.white_balance, args.crop)
            print(output, flush=True)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"{source}: {error}", file=sys.stderr, flush=True)
            failed = True
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
