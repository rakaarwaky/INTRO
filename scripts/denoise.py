"""RawTherapee medium luminance and chroma denoising."""

from profiles import DENOISE_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Run RawTherapee with the denoise profile on source, saving the result to output."""
    run_pipeline(source, output, workdir, DENOISE_PROFILE)
