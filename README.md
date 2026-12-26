# Image Organizer

A Python command-line tool that turns a folder of messily named product images into clean, correctly sized files in a consistent folder structure, and explains every file it skips.

It's a rebuild of a catalog automation script I wrote earlier in my career: product images arrived with inconsistent names (`hero.png`, `Hero .JPG`, `iphone10_thumb.png`), and a single wrong name or path broke the product page. This version adds validation, duplicate detection, a dry-run mode, logging and unit tests.

## What it does

```
incoming/                              att/images/
  iPhone10 Hero .JPG          ──►        iphone10/hero_image.png   (1200×600)
  iphone10 thumb thumbnail.png ──►       iphone10/thumbnail.png    (300×300)
  Galaxy S9 hero.jpeg         ──►        galaxys9/hero_image.png
  galaxys9-Thumbnail.PNG      ──►        galaxys9/thumbnail.png
  airpods HERO.png            ──►        airpods/hero_image.png
  iphone10_banner.jpg         ✗ skipped: no image type found
  hero.png                    ✗ skipped: device name not provided
  broken hero.png             ✗ skipped: not a valid image file
  notes.txt                   ✗ skipped: unsupported file type '.txt'
```

For each file it:

1. **Normalizes the name**: lowercases it and splits on spaces, `_` and `-`
2. **Finds the image type** from keywords (`hero`, `thumb`, `thumbnail`); the remaining words become the device name
3. **Validates**: rejects unsupported extensions, unknown types, missing device names, conflicting types (`hero thumb`) and duplicate outputs
4. **Crops and resizes in memory** to the required size without stretching, then converts to PNG
5. **Writes to disk** only after every check has passed, so a bad file never leaves empty folders behind

## Quick start

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt

python make_test_data.py       # creates sample messy images in incoming/
python organize.py --dry-run   # preview: shows what would happen, changes nothing
python organize.py             # process the images
```

### Options

| Option | Effect |
|---|---|
| `--dry-run` | Runs every check (including opening each image) but creates no folders and saves no files |
| `--verbose` | Includes debug messages |
| `--help` | Shows usage |

### Example output

```
INFO    Saved: iPhone10 Hero .JPG -> att/images/iphone10/hero_image.png
WARNING SKIPPED: iphone10_thumb.png - duplicate output (already written by 'iphone10 thumb thumbnail.png')
WARNING SKIPPED: broken hero.png - not a valid image file
INFO    --- Summary ---
INFO    Processed: 5
INFO    Skipped: 6
```

Everything is also written, with timestamps, to `organize.log`.

## Tests

```bash
pytest -v
```

Eight unit tests cover `parse_filename`: messy names, different separators, a repeated type keyword, and each validation error (checked by exception type and message).

## Design notes

- **Rules live in data, not `if` statements.** Image types, output names and sizes are dictionaries at the top of `organize.py`, so supporting a new type (e.g. `banner`) means adding entries there.
- **Pure functions are separate from side effects.** `parse_filename` and `build_output_path` only calculate; folder creation and saving happen in one place in `main()`. That keeps the logic easy to test and makes the dry-run mode a single `if`.
- **Check first, change after.** Images are opened and resized in memory before any folder is created, and a file is recorded as processed only after it's saved.
- **Importable and testable.** The program runs from `main()` behind `if __name__ == "__main__":`, and logging is configured only at that entry point, so tests can import the module without side effects.

## Project structure

```
organize.py          # the tool
test_organize.py     # pytest unit tests
make_test_data.py    # generates sample input
requirements.txt
```

## Possible improvements

- Read the rules (types, names, sizes) from a config file instead of the code
- Support SVG input (needs a separate converter such as CairoSVG; Pillow can't open SVG)
- Rotating log files for long-running use
- Tests for `main()` using a temporary folder (`tmp_path`) and `caplog`
