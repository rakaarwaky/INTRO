"""RawTherapee base correction (auto exposure)."""

from profiles import COLOR_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Run RawTherapee with the color profile on source, saving the result to output."""
    run_pipeline(source, output, workdir, COLOR_PROFILE)
