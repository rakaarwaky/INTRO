"""RawTherapee haze removal with camera white balance."""

from profiles import HAZE_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Keitä source -> output rawtherapee-käyttöliittymällä (haze-profiili)."""
    run_pipeline(source, output, workdir, HAZE_PROFILE)
