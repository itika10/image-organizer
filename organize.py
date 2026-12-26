"""Organize messy product images into a clean, consistent folder structure.

Reads image files from ``incoming/``, works out the device and image type from
each (messy) file name, crops and resizes each image to the required size, and
saves it as a PNG under ``att/images/<device>/``. Files that can't be handled are
skipped with a clear reason, and a summary is logged at the end.

Usage:
    python organize.py               # process images
    python organize.py --dry-run     # show what would happen, change nothing
    python organize.py --verbose     # include debug messages
"""

from pathlib import Path
import re
import sys
import argparse
import logging
from PIL import Image, ImageOps, UnidentifiedImageError

INCOMING_DIR = Path("incoming")
OUTPUT_ROOT = Path("att") / "images"

# Words in a file name that identify the image type -> canonical type.
TYPE_KEYWORDS = {
    "hero": "hero",
    "thumb": "thumbnail",
    "thumbnail": "thumbnail",
}

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}

# Exact output file name expected by the website for each image type.
OUTPUT_NAMES = {
    "hero": "hero_image.png",
    "thumbnail": "thumbnail.png",
}

# Required output size (width, height) in pixels for each image type.
OUTPUT_SIZES = {
    "hero": (1200, 600),
    "thumbnail": (300, 300),
}

logger = logging.getLogger(__name__)

def setup_logging(verbose=False):
    """Configure logging to the console and to ``organize.log``.

    Called once from the entry point (not at import time), so importing this
    module, for example from tests, doesn't create a log file.

    Args:
        verbose: If True, show DEBUG messages; otherwise show INFO and above.
    """
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(message)s",
        handlers=[
            logging.StreamHandler(),               # to the screen
            logging.FileHandler("organize.log", encoding="utf-8"),   # to a file
        ],
    )
    logging.getLogger("PIL").setLevel(logging.INFO)

def parse_args():
    """Read command-line options.

    Returns:
        argparse.Namespace with ``dry_run`` and ``verbose`` (both bool).
    """
    parser = argparse.ArgumentParser(description="Organize product images.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show what would happen without changing any files",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="show debug messages",
    )

    return parser.parse_args()

def parse_filename(file):
    """Work out the device and image type from a messy file name.

    The name is lowercased and split on spaces, underscores and hyphens.
    Words found in ``TYPE_KEYWORDS`` give the image type; all other words are
    joined to form the device name.

    Args:
        file: Path to the image file. Only the name is used; the file is not opened.

    Returns:
        A ``(device, image_type)`` tuple, e.g. ``("iphone10", "hero")``.

    Raises:
        ValueError: If the extension isn't supported, no image type is found,
            two different image types are found, or no device name remains.

    Example:
        >>> parse_filename(Path("iPhone10 Hero .JPG"))
        ('iphone10', 'hero')
    """
    if file.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f"unsupported file type '{file.suffix}'")

    name_lower = file.stem.lower().strip()
    filename_parts = re.split(r"[\s_-]+", name_lower)

    image_type = None
    device_parts = []

    for part in filename_parts:
        if part in TYPE_KEYWORDS:
            new_type = TYPE_KEYWORDS[part]
            if image_type is not None and image_type != new_type:
                raise ValueError(f"multiple image types found ({image_type}, {new_type})")
            image_type = new_type
        else:
            device_parts.append(part)

    if image_type is None:
        raise ValueError("no image type found")

    device = "".join(device_parts)
    if not device:
        raise ValueError("device name not provided")

    return (device, image_type)

def build_output_path(device, image_type):
    """Return the output path for a device and image type.

    Calculates the path only; nothing is created on disk.

    Example:
        >>> build_output_path("iphone10", "hero")
        PosixPath('att/images/iphone10/hero_image.png')  # WindowsPath on Windows
    """
    image_name = OUTPUT_NAMES[image_type]
    return OUTPUT_ROOT / device / image_name

def prepare_image(source_file, size):
    """Open an image and crop/resize it to ``size`` in memory.

    Crops the centre to the target aspect ratio before resizing, so the image
    isn't stretched. Nothing is written to disk, so a corrupted file fails here
    before any folders are created.

    Args:
        source_file: Path to the source image.
        size: Target ``(width, height)`` in pixels.

    Returns:
        A new PIL ``Image`` of exactly ``size``.

    Raises:
        PIL.UnidentifiedImageError: If the file isn't a readable image.
    """
    with Image.open(source_file) as img:
        return ImageOps.fit(img, size)

def main(dry_run=False):
    """Process every file in ``INCOMING_DIR`` and log a summary.

    Each file is validated, checked for duplicate output, and prepared in
    memory before anything is written. Successes are recorded only after the
    image is saved.

    Args:
        dry_run: If True, run all checks but don't create folders or save files.
    """
    logger.debug(f"dry_run = {dry_run}")

    if not INCOMING_DIR.exists():
        logger.error("Incoming directory does not exist. Please run make_test_data.py first.")
        sys.exit(1)

    files = sorted(INCOMING_DIR.iterdir())

    processed = []
    skipped = []
    written = {}

    for file in files:
        if not file.is_file():
            continue

        try:
            device, image_type = parse_filename(file)
        except ValueError as error:
            reason = str(error)
            skipped.append((file.name, reason))
            logger.warning(f"SKIPPED: {file.name} - {reason}")
            continue

        output_path = build_output_path(device, image_type)

        if output_path in written:
            first_file = written[output_path]
            reason = f"duplicate output (already written by '{first_file}')"
            skipped.append((file.name, reason))
            logger.warning(f"SKIPPED: {file.name} - {reason}")
            continue

        size = OUTPUT_SIZES[image_type]

        try:
            resized_img = prepare_image(file, size)
        except UnidentifiedImageError:
            reason = "not a valid image file"
            skipped.append((file.name, reason))
            logger.warning(f"SKIPPED: {file.name} - {reason}")
            continue

        if dry_run:
            logger.info(f"[DRY RUN] would save: {file.name} -> {output_path}")
        else:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            resized_img.save(output_path, format="PNG")
            logger.info(f"Saved: {file.name} -> {output_path}")

        processed.append(file.name)
        written[output_path] = file.name

    title = "--- Summary (dry run, no files changed) ---" if dry_run else "--- Summary ---"
    logger.info(title)
    logger.info(f"Processed: {len(processed)}")
    logger.info(f"Skipped: {len(skipped)}")
    for name, reason in skipped:
        logger.info(f" - {name}: {reason}")


if __name__ == "__main__":
    args = parse_args()
    setup_logging(verbose=args.verbose)
    main(dry_run=args.dry_run)
