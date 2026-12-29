"""RawTherapee configuration profiles used by the kkn pipeline."""

_VERSION = "[Version]\nVersion=352\n"
_WHITE_BALANCE = "[White Balance]\nEnabled=true\nSetting=Camera\n"
_EXPOSURE = "[Exposure]\nAuto=true\nHistogramMatching=false\n"
_DEHAZE = "[Dehaze]\nEnabled=true\nStrength=50\nDepth=25\nSaturation=50\n"
_DENOISE = (
    "[Directional Pyramid Denoising]\n"
    "Enabled=true\nLuma=40\nChroma=50\nCMethod=MAN\nC2Method=MANU\n"
)
_CHROMATIC = "[RAW]\nCA=true\nCAAutoIterations=5\nCAAvoidColourshift=true\n"


def _profile(*sections):
    return "\n".join(sections)


HAZE_PROFILE = _profile(_VERSION, _EXPOSURE, _WHITE_BALANCE, _DEHAZE)
DENOISE_PROFILE = _profile(_VERSION, _WHITE_BALANCE, _DENOISE)
CHROMATIC_PROFILE = _profile(_VERSION, _WHITE_BALANCE, _CHROMATIC)
FULL_PROFILE = _profile(_VERSION, _EXPOSURE, _WHITE_BALANCE, _CHROMATIC, _DENOISE, _DEHAZE)
COLOR_PROFILE = _profile(_VERSION, _EXPOSURE, _WHITE_BALANCE)
