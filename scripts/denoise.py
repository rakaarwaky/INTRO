"""RawTherapee medium luminance and chroma denoising."""

from profiles import DENOISE_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Keitä source -> output rawtherapee-käyttöliittymällä (denoise-profiili)."""
    run_pipeline(source, output, workdir, DENOISE_PROFILE)
