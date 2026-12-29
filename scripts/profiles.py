"""RawTherapee configuration profiles used by the kkn pipeline."""

HAZE_PROFILE = """[Version]
Version=352

[Exposure]
Auto=true
HistogramMatching=false

[White Balance]
Enabled=true
Setting=Camera

[Dehaze]
Enabled=true
Strength=50
Depth=25
Saturation=50
"""

DENOISE_PROFILE = """[Version]
Version=352

[White Balance]
Enabled=true
Setting=Camera

[Directional Pyramid Denoising]
Enabled=true
Luma=40
Chroma=50
CMethod=MAN
C2Method=MANU
"""

CHROMATIC_PROFILE = """[Version]
Version=352

[White Balance]
Enabled=true
Setting=Camera

[RAW]
CA=true
CAAutoIterations=5
CAAvoidColourshift=true
"""
