"""Command-line interface for cr3extract."""

import sys
from pathlib import Path
from typing import Tuple

import click

# Make tqdm optional
try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    tqdm = None

from . import __version__
from .config import DEFAULT_OUTPUT_DIR
from .extractor import CR3Extractor, ExtractionError, NoPreviewError, ExifToolNotFoundError
from .utils import find_cr3_files, generate_output_path, handle_existing_file, format_file_size


@click.command()
@click.argument("input", nargs=-1, required=True, type=click.Path(exists=True))
@click.option(
    "-o", "--output",
    type=click.Path(),
    default=DEFAULT_OUTPUT_DIR,
    help=f"Output directory for extracted JPEGs (default: {DEFAULT_OUTPUT_DIR})"
)
@click.option(
    "--overwrite",
    is_flag=True,
    help="Overwrite existing output files"
)
@click.option(
    "--skip-existing",
    is_flag=True,
    help="Skip extraction if output file already exists"
)
@click.option(
    "--preserve-structure",
    is_flag=True,
    help="Preserve input directory structure in output"
)
@click.option(
    "--suffix",
    default="",
    help="Add suffix to output filenames (e.g., '_preview')"
)
@click.option(
    "--recursive/--no-recursive",
    default=False,
    help="Process directories recursively"
)
@click.option(
    "--preview-size",
    type=click.Choice(["large", "thumbnail"]),
    default="large",
    help="Size of preview to extract (default: large)"
)
@click.option(
    "--exiftool-path",
    default="exiftool",
    help="Path to exiftool binary (default: exiftool in PATH)"
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Show what would be extracted without doing it"
)
@click.option(
    "-v", "--verbose",
    is_flag=True,
    help="Verbose output"
)
@click.option(
    "-q", "--quiet",
    is_flag=True,
    help="Suppress progress output"
)
@click.version_option(version=__version__, prog_name="cr3extract")
def extract(
    input: Tuple[str, ...],
    output: str,
    overwrite: bool,
    skip_existing: bool,
    preserve_structure: bool,
    suffix: str,
    recursive: bool,
    preview_size: str,
    exiftool_path: str,
    dry_run: bool,
    verbose: bool,
    quiet: bool
):
    """
    Extract embedded JPEG previews from Canon CR3 RAW files.

    INPUT can be one or more CR3 files or directories containing CR3 files.

    Examples:

    \b
        # Extract from single file
        cr3extract IMG_1234.CR3

    \b
        # Extract from multiple files
        cr3extract IMG_*.CR3 -o output/

    \b
        # Process directory recursively
        cr3extract photos/ --recursive -o previews/

    \b
        # Preserve directory structure
        cr3extract photos/ --recursive --preserve-structure -o output/

    \b
        # Skip existing files (resume interrupted extraction)
        cr3extract photos/ --recursive --skip-existing -o output/
    """
    # Convert input paths to Path objects
    input_paths = [Path(p) for p in input]
    output_dir = Path(output)

    # Find all CR3 files
    if not quiet:
        click.echo("Searching for CR3 files...")

    cr3_files = find_cr3_files(input_paths, recursive=recursive)

    if not cr3_files:
        click.echo("No CR3 files found.", err=True)
        sys.exit(1)

    if not quiet:
        click.echo(f"Found {len(cr3_files)} CR3 file(s)")

    if dry_run:
        click.echo("\nDry run mode - no files will be extracted\n")

    # Determine base input directory for preserve_structure
    base_input_dir = None
    if preserve_structure and len(input_paths) == 1 and input_paths[0].is_dir():
        base_input_dir = input_paths[0]

    # Initialize extractor (this will verify ExifTool is available)
    try:
        extractor = CR3Extractor(exiftool_path=exiftool_path)
    except ExifToolNotFoundError as e:
        click.echo(str(e), err=True)
        sys.exit(1)

    # Statistics
    stats = {
        "success": 0,
        "skipped": 0,
        "failed": 0,
        "total_size": 0
    }

    # Process each CR3 file
    if HAS_TQDM and not verbose and not quiet:
        pbar = tqdm(
            cr3_files,
            desc="Extracting JPEGs",
            unit="file",
            bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]"
        )
    else:
        pbar = cr3_files

    for cr3_file in pbar:
        try:
            # Generate output path
            output_file = generate_output_path(
                cr3_file,
                output_dir,
                base_input_dir=base_input_dir,
                preserve_structure=preserve_structure,
                suffix=suffix
            )

            # Handle existing files
            final_output, action = handle_existing_file(
                output_file,
                overwrite=overwrite,
                skip_existing=skip_existing
            )

            if action == "skip":
                stats["skipped"] += 1
                if verbose:
                    click.echo(f"Skipping {cr3_file.name} (already exists)")
                elif HAS_TQDM and not quiet:
                    pbar.set_postfix_str(f"skipped: {cr3_file.name}")
                continue

            # Show what would be done in dry-run mode
            if dry_run:
                if verbose or not quiet:
                    click.echo(f"Would extract: {cr3_file} -> {final_output}")
                stats["success"] += 1
                continue

            # Update progress bar with current file
            if HAS_TQDM and not verbose and not quiet:
                pbar.set_postfix_str(f"extracting: {cr3_file.name}")

            # Extract the JPEG
            if verbose:
                click.echo(f"Processing {cr3_file.name}...", nl=False)

            extracted_path = extractor.extract_jpeg(
                cr3_file,
                final_output,
                preview_size=preview_size
            )

            # Update statistics
            stats["success"] += 1
            if extracted_path.exists():
                stats["total_size"] += extracted_path.stat().st_size

            if verbose:
                size_str = format_file_size(extracted_path.stat().st_size)
                click.echo(f" ✓ Extracted to {extracted_path} ({size_str})")
            elif HAS_TQDM and not quiet:
                size_str = format_file_size(extracted_path.stat().st_size)
                pbar.set_postfix_str(f"✓ {cr3_file.name} ({size_str})")

        except NoPreviewError as e:
            stats["failed"] += 1
            if verbose or not quiet:
                if HAS_TQDM and not quiet and not verbose:
                    pbar.write(f"⚠ {cr3_file.name}: {e}")
                else:
                    click.echo(f"⚠ {cr3_file.name}: {e}", err=True)

        except ExtractionError as e:
            stats["failed"] += 1
            if verbose or not quiet:
                if HAS_TQDM and not quiet and not verbose:
                    pbar.write(f"✗ {cr3_file.name}: {e}")
                else:
                    click.echo(f"✗ {cr3_file.name}: {e}", err=True)

        except Exception as e:
            stats["failed"] += 1
            if verbose or not quiet:
                if HAS_TQDM and not quiet and not verbose:
                    pbar.write(f"✗ {cr3_file.name}: Unexpected error: {e}")
                else:
                    click.echo(f"✗ {cr3_file.name}: Unexpected error: {e}", err=True)

    # Close progress bar if using tqdm
    if HAS_TQDM and not verbose and not quiet and hasattr(pbar, 'close'):
        pbar.close()

    # Print summary
    if not quiet:
        click.echo("\n" + "=" * 50)
        click.echo("Extraction complete!")
        click.echo("=" * 50)

        if dry_run:
            click.echo(f"Would extract:     {stats['success']} file(s)")
        else:
            click.echo(f"Successfully extracted: {stats['success']} file(s)")

        if stats["skipped"] > 0:
            click.echo(f"Skipped (existing):     {stats['skipped']} file(s)")

        if stats["failed"] > 0:
            click.echo(f"Failed:                 {stats['failed']} file(s)")

        if not dry_run and stats["total_size"] > 0:
            total_size_str = format_file_size(stats["total_size"])
            click.echo(f"Total size:             {total_size_str}")

        click.echo(f"Output directory:       {output_dir.absolute()}")

    # Exit with error code if any failures
    if stats["failed"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    extract()
