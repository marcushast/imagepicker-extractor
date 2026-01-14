"""Core CR3 extraction logic."""

import shutil
import subprocess
from pathlib import Path
from typing import Optional

from .config import PREVIEW_TAGS, JPEG_START_SIGNATURE, JPEG_END_SIGNATURE


class ExtractionError(Exception):
    """Base exception for extraction errors."""
    pass


class NoPreviewError(ExtractionError):
    """Raised when no preview image is found in the CR3 file."""
    pass


class ExifToolNotFoundError(ExtractionError):
    """Raised when ExifTool is not found on the system."""
    pass


class CR3Extractor:
    """Extract embedded JPEG previews from Canon CR3 RAW files."""

    def __init__(self, exiftool_path: str = "exiftool"):
        """
        Initialize the CR3 extractor.

        Args:
            exiftool_path: Path to the exiftool binary (default: 'exiftool' in PATH)
        """
        self.exiftool_path = exiftool_path
        self._verify_exiftool()

    def _verify_exiftool(self):
        """Verify that ExifTool is available on the system."""
        if not shutil.which(self.exiftool_path):
            raise ExifToolNotFoundError(
                f"ExifTool not found at '{self.exiftool_path}'.\n"
                "Please install ExifTool:\n"
                "  Linux: sudo apt install libimage-exiftool-perl\n"
                "  macOS: brew install exiftool\n"
                "  Windows: Download from https://exiftool.org/"
            )

    def extract_jpeg(
        self,
        cr3_file: Path,
        output_file: Path,
        preview_size: str = "large"
    ) -> Path:
        """
        Extract embedded JPEG from CR3 file.

        Args:
            cr3_file: Path to the CR3 file
            output_file: Path where the JPEG should be saved
            preview_size: 'large' for full preview, 'thumbnail' for small preview

        Returns:
            Path to the extracted JPEG file

        Raises:
            ExtractionError: If extraction fails
            NoPreviewError: If no preview is found in the file
        """
        if not cr3_file.exists():
            raise ExtractionError(f"CR3 file not found: {cr3_file}")

        # Determine which tags to try based on preview size
        if preview_size == "thumbnail":
            tags_to_try = ["ThumbnailImage"]
        else:
            tags_to_try = PREVIEW_TAGS

        # Try each tag in order until one succeeds
        for tag in tags_to_try:
            try:
                data = self._extract_tag(cr3_file, tag)
                if data and self._is_valid_jpeg(data):
                    # Ensure output directory exists
                    output_file.parent.mkdir(parents=True, exist_ok=True)

                    # Write the JPEG data
                    output_file.write_bytes(data)
                    return output_file
            except subprocess.CalledProcessError:
                # This tag didn't work, try the next one
                continue

        # No preview found with any tag
        raise NoPreviewError(
            f"No preview image found in {cr3_file.name}. "
            "The file may not contain an embedded preview."
        )

    def _extract_tag(self, cr3_file: Path, tag: str) -> bytes:
        """
        Extract a specific tag from the CR3 file using ExifTool.

        Args:
            cr3_file: Path to the CR3 file
            tag: ExifTool tag name to extract

        Returns:
            Raw bytes of the extracted data

        Raises:
            subprocess.CalledProcessError: If ExifTool fails
        """
        cmd = [
            self.exiftool_path,
            "-b",  # Binary output
            f"-{tag}",  # Tag to extract
            str(cr3_file)
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            check=True
        )

        return result.stdout

    @staticmethod
    def _is_valid_jpeg(data: bytes) -> bool:
        """
        Validate that the data is a valid JPEG image.

        Args:
            data: Bytes to validate

        Returns:
            True if data appears to be a valid JPEG
        """
        if len(data) < 4:
            return False

        # Check JPEG signatures
        has_start = data.startswith(JPEG_START_SIGNATURE)
        has_end = data.endswith(JPEG_END_SIGNATURE)

        return has_start and has_end
