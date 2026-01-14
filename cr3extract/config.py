"""Configuration constants for cr3extract."""

# ExifTool tags to try for preview extraction, in order of preference
PREVIEW_TAGS = [
    "PreviewImage",      # Primary preview (usually 1620x1080 or larger)
    "JpgFromRaw",        # Alternative tag name in some CR3 files
    "OtherImage",        # Used by some camera settings
    "ThumbnailImage",    # Smallest preview (typically 160x120, last resort)
]

# JPEG file signatures for validation
JPEG_START_SIGNATURE = b'\xff\xd8'
JPEG_END_SIGNATURE = b'\xff\xd9'

# Default output directory
DEFAULT_OUTPUT_DIR = "extracted"

# File extensions
CR3_EXTENSIONS = {".cr3", ".CR3"}
JPEG_EXTENSION = ".jpg"
