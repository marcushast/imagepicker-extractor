# cr3extract

Extract embedded JPEG previews from Canon CR3 RAW files.

A simple command-line tool to extract the internal JPEG previews from Canon CR3 RAW files (tested with Canon R5 Mark II). Perfect for quickly generating JPEGs for image selection workflows without needing to process the full RAW files.

## Features

- Extract high-quality JPEG previews from CR3 files
- Batch processing with progress bars
- Recursive directory scanning
- Preserve directory structure option
- Resume capability (skip already extracted files)
- Cross-platform support (Linux, macOS, Windows via WSL)
- Simple command-line interface

## Requirements

- Python 3.8 or higher
- ExifTool (external dependency)
- tqdm (optional, for progress bars - recommended)

## Installation

### 1. Install ExifTool

ExifTool is required for CR3 file processing.

**Linux (Debian/Ubuntu):**
```bash
sudo apt install libimage-exiftool-perl
```

**macOS:**
```bash
brew install exiftool
```

**Windows:**
- Download from [https://exiftool.org/](https://exiftool.org/)
- Or use Windows Subsystem for Linux (WSL) and follow Linux instructions

**Verify installation:**
```bash
exiftool -ver
```

### 2. Install cr3extract

**From source:**
```bash
# Clone or download this repository
cd imagepicker-extract

# Install dependencies (including tqdm for progress bars)
pip install -r requirements.txt

# Install in development mode
pip install -e .

# Or install normally
pip install .
```

**Note:** If you're on a system-managed Python environment (like Ubuntu 23.04+), you may need to use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

**Without tqdm (no progress bars):**
If you can't install tqdm, the tool will still work but won't show progress bars. Just install click manually or run directly with `python3 -m cr3extract`.

## Usage

### Basic Usage

Extract from a single CR3 file:
```bash
cr3extract IMG_1234.CR3
```

Extract from multiple files:
```bash
cr3extract IMG_*.CR3 -o output/
```

### Directory Processing

Process all CR3 files in a directory:
```bash
cr3extract photos/ --recursive -o output/
```

Preserve directory structure:
```bash
cr3extract photos/ --recursive --preserve-structure -o output/
```

### Resume Interrupted Extraction

Skip files that have already been extracted:
```bash
cr3extract photos/ --recursive --skip-existing -o output/
```

### Advanced Options

Add a suffix to output filenames:
```bash
cr3extract photos/ --recursive --suffix "_preview" -o output/
# Produces: IMG_1234_preview.jpg
```

Extract smaller thumbnails instead of full previews:
```bash
cr3extract IMG_1234.CR3 --preview-size thumbnail
```

Dry run (see what would be extracted):
```bash
cr3extract photos/ --recursive --dry-run
```

Verbose output:
```bash
cr3extract photos/ --recursive -v
```

### All Options

```
Usage: cr3extract [OPTIONS] INPUT...

Options:
  -o, --output PATH              Output directory (default: ./extracted)
  --overwrite                    Overwrite existing output files
  --skip-existing                Skip extraction if output file exists
  --preserve-structure           Preserve input directory structure
  --suffix TEXT                  Add suffix to output filenames
  --recursive / --no-recursive   Process directories recursively
  --preview-size [large|thumbnail]
                                 Size of preview to extract (default: large)
  --exiftool-path TEXT           Path to exiftool binary
  --dry-run                      Show what would be extracted
  -v, --verbose                  Verbose output
  -q, --quiet                    Suppress progress output
  --version                      Show version and exit
  --help                         Show this message and exit
```

## Examples

### Example 1: Quick extraction for image selection

You have a folder of CR3 files from a photo shoot and want to quickly extract JPEGs for culling:

```bash
cr3extract photoshoot/ --recursive -o previews/
```

This extracts all embedded JPEGs to the `previews/` folder, which you can then review in your image selection tool.

### Example 2: Maintain folder organization

You have CR3 files organized by date and want to keep that structure:

```bash
cr3extract photos/ --recursive --preserve-structure -o output/
```

If your input is:
```
photos/
  2024-01-15/
    IMG_0001.CR3
    IMG_0002.CR3
  2024-01-16/
    IMG_0003.CR3
```

Output will be:
```
output/
  2024-01-15/
    IMG_0001.jpg
    IMG_0002.jpg
  2024-01-16/
    IMG_0003.jpg
```

### Example 3: Resume after interruption

Your extraction was interrupted halfway through:

```bash
cr3extract photos/ --recursive --skip-existing -o output/
```

This will skip files that were already extracted and only process the remaining ones.

## How It Works

Canon CR3 files (Canon Raw version 3) use an ISO Base Media File Format container (similar to MP4) that contains multiple image tracks:

- Full RAW sensor data
- High-quality JPEG preview (typically 1620×1080 or larger)
- Small thumbnail (typically 160×120)

This tool uses ExifTool to extract the embedded JPEG preview directly from the CR3 file without needing to process the RAW data. This is much faster than RAW processing and produces JPEGs suitable for image selection and culling.

## Troubleshooting

### "ExifTool not found"

Make sure ExifTool is installed and available in your PATH. Test with:
```bash
exiftool -ver
```

If ExifTool is installed but not in PATH, specify its location:
```bash
cr3extract IMG_1234.CR3 --exiftool-path /path/to/exiftool
```

### "No preview image found"

Some CR3 files may not contain embedded previews if they were disabled in camera settings. The tool will skip these files and report them in the summary.

### Permission errors

Make sure you have read permission for CR3 files and write permission for the output directory.

## Development

### Setup development environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements-dev.txt
pip install -e .
```

### Run tests

```bash
pytest tests/ -v
```

### Code formatting

```bash
black cr3extract/
flake8 cr3extract/
```

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Related Projects

This tool is designed to work with external image selection tools by providing quick JPEG previews for culling before full RAW processing.

## Acknowledgments

- ExifTool by Phil Harvey - the only tool that properly handles Canon CR3 files
- Canon for the R5 Mark II and CR3 format
