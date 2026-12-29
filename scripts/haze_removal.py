"""RawTherapee haze removal with camera white balance."""

from profiles import HAZE_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Run RawTherapee with the haze profile on source, saving the result to output."""
    run_pipeline(source, output, workdir, HAZE_PROFILE)
