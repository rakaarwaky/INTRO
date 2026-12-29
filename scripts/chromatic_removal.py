"""RawTherapee lateral chromatic aberration correction for Bayer RAW."""

from profiles import CHROMATIC_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Run RawTherapee with the chromatic profile on source, saving the result to output."""
    run_pipeline(source, output, workdir, CHROMATIC_PROFILE)
