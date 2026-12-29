"""Full correction pipeline: chromatic aberration, denoising, and haze removal."""

from profiles import FULL_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Run RawTherapee with the full profile on source, saving the result to output."""
    run_pipeline(source, output, workdir, FULL_PROFILE)
