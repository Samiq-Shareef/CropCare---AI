
import io

import pytest
from PIL import Image

from validation import (
    EmptyFileError,
    UnsupportedImageFormatError,
    ImageTooLargeError,
    CorruptImageError,
    InvalidChoiceError,
    validate_uploaded_image,
    validate_manual_choice,
)


def create_test_image(image_format="JPEG"):
    """Generate a valid image in memory."""
    image = Image.new("RGB", (100, 100), color="green")
    buffer = io.BytesIO()
    image.save(buffer, format=image_format)
    return buffer.getvalue()


class MockUploadedFile:
    """Simulate a Streamlit uploaded file."""

    def __init__(self, name, content):
        self.name = name
        self.content = content

    def getvalue(self):
        return self.content


# -----------------------------------
# VALID IMAGE TESTS
# -----------------------------------

def test_valid_jpeg_image():
    uploaded = MockUploadedFile(
        "leaf.jpg",
        create_test_image("JPEG")
    )

    result = validate_uploaded_image(uploaded)

    assert result.mode == "RGB"
    assert result.size == (100, 100)


def test_valid_png_image():
    uploaded = MockUploadedFile(
        "leaf.png",
        create_test_image("PNG")
    )

    result = validate_uploaded_image(uploaded)

    assert result.mode == "RGB"
    assert result.size == (100, 100)


# -----------------------------------
# INVALID IMAGE TESTS
# -----------------------------------

def test_empty_file_rejected():
    uploaded = MockUploadedFile("leaf.jpg", b"")

    with pytest.raises(EmptyFileError):
        validate_uploaded_image(uploaded)


def test_unsupported_format_rejected():
    uploaded = MockUploadedFile("document.pdf", b"fake content")

    with pytest.raises(UnsupportedImageFormatError):
        validate_uploaded_image(uploaded)


def test_corrupt_image_rejected():
    uploaded = MockUploadedFile(
        "leaf.jpg",
        b"this is not a valid image"
    )

    with pytest.raises(CorruptImageError):
        validate_uploaded_image(uploaded)


def test_mismatched_extension_rejected():
    uploaded = MockUploadedFile(
        "leaf.jpg",
        create_test_image("PNG")
    )

    with pytest.raises(UnsupportedImageFormatError):
        validate_uploaded_image(uploaded)


def test_oversized_image_rejected():
    uploaded = MockUploadedFile(
        "leaf.jpg",
        b"x" * (10 * 1024 * 1024 + 1)
    )

    with pytest.raises(ImageTooLargeError):
        validate_uploaded_image(uploaded)


# -----------------------------------
# MANUAL INPUT TESTS
# -----------------------------------

def test_valid_manual_choice():
    choices = [
        "Use model prediction",
        "Apple___healthy",
        "Tomato___Early_blight"
    ]

    result = validate_manual_choice(
        "Apple___healthy",
        choices
    )

    assert result == "Apple___healthy"


def test_default_manual_choice_allowed():
    choices = [
        "Use model prediction",
        "Apple___healthy"
    ]

    result = validate_manual_choice(
        "Use model prediction",
        choices
    )

    assert result == "Use model prediction"


def test_invalid_manual_choice_rejected():
    choices = [
        "Use model prediction",
        "Apple___healthy"
    ]

    with pytest.raises(InvalidChoiceError):
        validate_manual_choice(
            "Unknown disease",
            choices
        )


def test_none_manual_choice_rejected():
    with pytest.raises(InvalidChoiceError):
        validate_manual_choice(None, ["Apple___healthy"])
