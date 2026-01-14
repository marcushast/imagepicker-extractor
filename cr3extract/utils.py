"""Utility functions for file handling and naming."""

from pathlib import Path
from typing import List, Optional, Tuple

from .config import CR3_EXTENSIONS, JPEG_EXTENSION


def is_cr3_file(file_path: Path) -> bool:
    """
    Check if a file is a CR3 file based on extension.

    Args:
        file_path: Path to check

    Returns:
        True if the file has a CR3 extension
    """
    return file_path.suffix in CR3_EXTENSIONS


def find_cr3_files(
    paths: List[Path],
    recursive: bool = False
) -> List[Path]:
    """
    Find all CR3 files in the given paths.

    Args:
        paths: List of file or directory paths to search
        recursive: If True, search directories recursively

    Returns:
        List of CR3 file paths
    """
    cr3_files = []

    for path in paths:
        if path.is_file():
            if is_cr3_file(path):
                cr3_files.append(path)
        elif path.is_dir():
            if recursive:
                # Recursively find all CR3 files
                for ext in CR3_EXTENSIONS:
                    cr3_files.extend(path.rglob(f"*{ext}"))
            else:
                # Only find CR3 files in the top level
                for ext in CR3_EXTENSIONS:
                    cr3_files.extend(path.glob(f"*{ext}"))

    # Sort for consistent ordering
    return sorted(set(cr3_files))


def generate_output_path(
    cr3_path: Path,
    output_dir: Path,
    base_input_dir: Optional[Path] = None,
    preserve_structure: bool = False,
    suffix: str = ""
) -> Path:
    """
    Generate the output path for an extracted JPEG.

    Args:
        cr3_path: Path to the CR3 file
        output_dir: Base output directory
        base_input_dir: Base input directory (needed for preserve_structure)
        preserve_structure: If True, maintain subdirectory structure
        suffix: Optional suffix to add to filename (e.g., '_preview')

    Returns:
        Path where the JPEG should be saved
    """
    # Generate the JPEG filename
    jpeg_name = f"{cr3_path.stem}{suffix}{JPEG_EXTENSION}"

    if preserve_structure and base_input_dir:
        # Calculate relative path from base input dir
        try:
            relative_path = cr3_path.relative_to(base_input_dir)
            # Create output path maintaining directory structure
            output_path = output_dir / relative_path.parent / jpeg_name
        except ValueError:
            # cr3_path is not relative to base_input_dir, use flat structure
            output_path = output_dir / jpeg_name
    else:
        # Flat structure - all files in output_dir
        output_path = output_dir / jpeg_name

    return output_path


def handle_existing_file(
    output_file: Path,
    overwrite: bool = False,
    skip_existing: bool = False
) -> Tuple[Path, str]:
    """
    Handle the case where the output file already exists.

    Args:
        output_file: The intended output file path
        overwrite: If True, allow overwriting
        skip_existing: If True, skip if file exists

    Returns:
        Tuple of (final_path, action) where action is 'overwrite', 'skip', or 'new'
    """
    if not output_file.exists():
        return output_file, "new"

    if skip_existing:
        return output_file, "skip"

    if overwrite:
        return output_file, "overwrite"

    # Generate a unique filename by adding a number
    counter = 1
    new_path = output_file
    while new_path.exists():
        new_name = f"{output_file.stem}_{counter}{output_file.suffix}"
        new_path = output_file.parent / new_name
        counter += 1

    return new_path, "new"


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted string (e.g., '1.5 MB')
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"
