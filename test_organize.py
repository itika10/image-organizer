"""Unit tests for parse_filename. Run with: pytest -v"""

from organize import parse_filename
from pathlib import Path
import pytest

def test_messy_hero_name_is_cleaned():
    assert parse_filename(Path("iPhone10 Hero .JPG")) == ("iphone10", "hero")

def test_messy_thumb_name_with_hyphen_is_cleaned():
    assert parse_filename(Path("galaxy s9-thumb.PNG")) == ("galaxys9", "thumbnail")

def test_messy_thumbnail_name_with_underscore_is_cleaned():
    assert parse_filename(Path("galaxy s9_thumbnail.PNG")) == ("galaxys9", "thumbnail")

def test_same_type_twice_is_accepted():
    assert parse_filename(Path("iphone10 thumbnail thumb.PNG")) == ("iphone10", "thumbnail")

def test_unsupported_extension_is_rejected():
    with pytest.raises(ValueError, match="unsupported file type"):
        parse_filename(Path("notes.txt"))

def test_missing_image_type_is_rejected():
    with pytest.raises(ValueError, match="no image type found"):
        parse_filename(Path("iphone10.png"))

def test_multiple_image_types_is_rejected():
    with pytest.raises(ValueError, match="multiple image types found"):
        parse_filename(Path("airpods hero thumbnail.jpeg"))

def test_missing_device_name_is_rejected():
    with pytest.raises(ValueError, match="device name not provided"):
        parse_filename(Path("thumbnail.jpg"))
