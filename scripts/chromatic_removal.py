"""RawTherapee lateral chromatic aberration correction for Bayer RAW."""

from profiles import CHROMATIC_PROFILE
from rawtherapee import run_pipeline


def develop(source, output, workdir):
    """Keitä source -> output rawtherapee-käyttöliittymällä (chromatic-profiili)."""
    run_pipeline(source, output, workdir, CHROMATIC_PROFILE)
