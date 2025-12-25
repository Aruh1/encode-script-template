"""
Example encode script for Episode 01.

This script demonstrates a basic encoding pipeline using vsjetpack ecosystem.
Copy this template and modify for your own encodes.
"""

from pathlib import Path

from vodesfunc import DescaleTarget, Waifu2x_Doubler, adaptive_grain, ntype4
from vsdeband import Placebo
from vsdenoise import BM3DCuda, Profile
from vskernels import Bilinear, Hermite
from vsmasktools import KirschTCanny, dre_edgemask
from vsmuxtools import (
    Setup,
    TmdbConfig,
    VideoFile,
    do_audio,
    mux,
    settings_builder_x265,
    src_file,
    x265,
)
from vspreview import is_preview
from vsscale import descale_detail_mask
from vssource import source
from vstools import (
    core,
    depth,
    finalize_clip,
    set_output,
)

# ============================================================================
# Configuration
# ============================================================================

# Set CPU affinity (adjust based on your system)
# core.set_affinity(22, 2 << 13)

# Frame ranges for OP/ED (adjust for your source)
OP = (0, 2157)  # ~90 seconds at 24fps
ED = (30000, 32157)

# ============================================================================
# Source
# ============================================================================

# Replace with your actual source file path
SOURCE_FILE = src_file(
    r"X:\path\to\your\source\Example - 01.mkv",
    idx=source,
)
src = SOURCE_FILE.init_cut()

# ============================================================================
# Filtering
# ============================================================================

# Convert to 32-bit for processing
src_32 = depth(src, 32)

# --- Rescale (optional) ---
# Uncomment if your source is upscaled
# dt = DescaleTarget(
#     height=900,  # Native height (use getnative to find this)
#     kernel=Bilinear,
#     border_handling=1,
#     upscaler=Waifu2x_Doubler(cuda="trt"),
#     line_mask=(KirschTCanny, Bilinear, None, None),
#     downscaler=Hermite(linear=True),
#     credit_mask=False,
# ).generate_clips(src_32)
# dt.credit_mask = descale_detail_mask(src_32, dt.rescale, thr=0.07, inflate=8, xxpand=(12, 17))
# rescaled = dt.get_upscaled(src_32)
# rescaled = depth(rescaled, 16)

# Use source directly (no rescale)
filtered = depth(src_32, 16)

# --- Denoise ---
denoised_32 = depth(filtered, 32)
denoised = BM3DCuda.denoise(denoised_32, sigma=0.8, radius=1, profile=Profile.NORMAL)
denoised = depth(denoised, 16)

# --- Deband ---
debanded = Placebo.deband(denoised, thr=2.0, iterations=16)
debanded = debanded.std.MaskedMerge(denoised, dre_edgemask(denoised, brz=0.04))

# --- Grain ---
grained = adaptive_grain(debanded, [2.0, 0.4], 3.0, temporal_average=50, seed=12345, **ntype4)

# Finalize
final = finalize_clip(grained)

# ============================================================================
# Output / Encoding
# ============================================================================

if is_preview():
    # VSPreview mode - show comparison outputs
    set_output(src, "Source")
    set_output(denoised, "Denoised")
    set_output(debanded, "Debanded")
    set_output(final, "Final")
else:
    # Encoding mode
    setup = Setup("01")

    # --- Video encoding ---
    settings = settings_builder_x265(
        preset="slow",
        crf=15.0,
        bframes=8,
        rd=3,
        rect=False,
        ref=4,
        limit_refs=1,
        merange=48,
    )

    encoded_path = Path(setup.work_dir).joinpath("encoded.265").resolve()
    video = (
        VideoFile(encoded_path)
        if encoded_path.exists()
        else x265(
            settings,
            zones=[(OP[0], OP[1], 1.2), (ED[0], ED[1], 1.2)],
            qp_clip=src,
            resumable=False,
        ).encode(final)
    )

    # --- Audio ---
    audio = do_audio(SOURCE_FILE, track=0)

    # --- Muxing ---
    mux(
        video.to_track("x265 encode", "jpn", default=True, forced=False),
        audio.to_track("AAC 2.0", "jpn", default=True, forced=False),
        tmdb=TmdbConfig(
            12345,  # Your TMDB ID
            write_date=True,
            write_ids=True,
            write_summary=True,
            write_synopsis=True,
            write_title=True,
        ),
    )
