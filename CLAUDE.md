# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

cr3extract is a CLI tool that extracts embedded JPEG previews from Canon CR3 RAW files. It uses ExifTool as an external dependency to parse the ISO Base Media File Format container used by CR3 files.

## Development Commands

```bash
# Install in development mode
pip install -e .

# Run tests
pytest tests/ -v

# Run a single test
pytest tests/test_file.py::test_function -v

# Code formatting
black cr3extract/
flake8 cr3extract/

# Run the CLI directly
python -m cr3extract <args>
# or after installation:
cr3extract <args>
```

## Architecture

- **cli.py**: Click-based CLI interface. Entry point is the `extract()` function decorated with click options. Handles file discovery, progress display (via optional tqdm), and extraction orchestration.

- **extractor.py**: Core extraction logic in `CR3Extractor` class. Calls ExifTool via subprocess to extract binary image data from specific EXIF tags. Validates extracted data by checking JPEG signatures.

- **config.py**: Constants including `PREVIEW_TAGS` (ordered list of EXIF tags to try: PreviewImage, JpgFromRaw, OtherImage, ThumbnailImage), JPEG signatures for validation, and file extension mappings.

- **utils.py**: File handling utilities: finding CR3 files (recursive/non-recursive), generating output paths with optional directory structure preservation, handling existing file conflicts, and formatting file sizes.

## Key Implementation Details

- ExifTool is required as an external binary; the code verifies its presence at startup via `shutil.which()`
- Preview extraction tries multiple EXIF tags in order of preference (largest to smallest preview)
- tqdm is an optional dependency; the CLI gracefully degrades without progress bars
- The `test/` directory contains sample CR3 files for manual testing
