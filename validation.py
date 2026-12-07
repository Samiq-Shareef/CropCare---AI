"""
Custom exceptions and bilingual validation messages for CropCare AI.

These exceptions allow the application to distinguish between different
input-validation failures and show users clear messages in English and Kannada.
"""


class ValidationError(Exception):
    """Base class for all expected validation errors."""

    code = "VALIDATION_ERROR"
    english_message = "The provided input is invalid."
    kannada_message = "ನೀಡಿರುವ ಇನ್‌ಪುಟ್ ಅಮಾನ್ಯವಾಗಿದೆ."

    def __init__(self, english_message=None, kannada_message=None):
        self.english_message = english_message or self.english_message
        self.kannada_message = kannada_message or self.kannada_message
        super().__init__(self.english_message)


# -----------------------------
# Image validation exceptions
# -----------------------------

class EmptyFileError(ValidationError):
    code = "EMPTY_FILE"
    english_message = "The uploaded file is empty. Please choose an image."
    kannada_message = "ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಫೈಲ್ ಖಾಲಿಯಾಗಿದೆ. ದಯವಿಟ್ಟು ಚಿತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಿ."


class UnsupportedImageFormatError(ValidationError):
    code = "UNSUPPORTED_IMAGE_FORMAT"
    english_message = "Unsupported image format. Please upload a JPG, JPEG or PNG image."
    kannada_message = "ಬೆಂಬಲಿಸದ ಚಿತ್ರ ಸ್ವರೂಪ. ದಯವಿಟ್ಟು JPG, JPEG ಅಥವಾ PNG ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."


class ImageTooLargeError(ValidationError):
    code = "IMAGE_TOO_LARGE"
    english_message = "The image is too large. Please upload a smaller image."
    kannada_message = "ಚಿತ್ರದ ಗಾತ್ರ ತುಂಬಾ ದೊಡ್ಡದಾಗಿದೆ. ದಯವಿಟ್ಟು ಚಿಕ್ಕ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."


class CorruptImageError(ValidationError):
    code = "CORRUPT_IMAGE"
    english_message = "The image could not be opened. It may be corrupted. Please upload another image."
    kannada_message = "ಚಿತ್ರವನ್ನು ತೆರೆಯಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ಅದು ಹಾನಿಗೊಂಡಿರಬಹುದು. ದಯವಿಟ್ಟು ಬೇರೆ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ."


# -----------------------------
# Manual input exceptions
# -----------------------------

class InvalidManualInputError(ValidationError):
    code = "INVALID_MANUAL_INPUT"
    english_message = "The manual input is invalid. Please check the entered value."
    kannada_message = "ಹಸ್ತಚಾಲಿತ ಇನ್‌ಪುಟ್ ಅಮಾನ್ಯವಾಗಿದೆ. ದಯವಿಟ್ಟು ನಮೂದಿಸಿದ ಮೌಲ್ಯವನ್ನು ಪರಿಶೀಲಿಸಿ."


class RequiredFieldError(InvalidManualInputError):
    code = "REQUIRED_FIELD_MISSING"
    english_message = "This field is required. Please provide a value."
    kannada_message = "ಈ ಕ್ಷೇತ್ರವನ್ನು ಭರ್ತಿ ಮಾಡುವುದು ಕಡ್ಡಾಯ. ದಯವಿಟ್ಟು ಮೌಲ್ಯವನ್ನು ನಮೂದಿಸಿ."


class OutOfRangeError(InvalidManualInputError):
    code = "VALUE_OUT_OF_RANGE"
    english_message = "The entered value is outside the supported range."
    kannada_message = "ನಮೂದಿಸಿದ ಮೌಲ್ಯವು ಅನುಮತಿಸಲಾದ ಮಿತಿಯ ಹೊರಗಿದೆ."


class InvalidChoiceError(InvalidManualInputError):
    code = "INVALID_CHOICE"
    english_message = "Please select a valid option from the available choices."
    kannada_message = "ಲಭ್ಯವಿರುವ ಆಯ್ಕೆಗಳಲ್ಲಿ ಸರಿಯಾದ ಆಯ್ಕೆಯನ್ನು ಆರಿಸಿ."


def get_error_message(error, language="en"):
    """
    Return a user-friendly message in English or Kannada.

    Args:
        error: An instance of ValidationError.
        language: 'en' for English or 'kn' for Kannada.
    """
    if not isinstance(error, ValidationError):
        raise TypeError("error must be an instance of ValidationError")

    if language == "kn":
        return error.kannada_message

    return error.english_message


import io
from pathlib import Path

from PIL import Image, UnidentifiedImageError


MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_IMAGE_PIXELS = 25_000_000

SUPPORTED_IMAGE_FORMATS = {
    "JPEG": {".jpg", ".jpeg"},
    "PNG": {".png"},
}


def validate_uploaded_image(uploaded_file):
    """
    Validate an uploaded image before passing it to an AI model.

    Accepts a Streamlit UploadedFile or raw bytes.
    Returns a fully decoded RGB PIL image.
    """

    # 1. Read uploaded file safely
    if isinstance(uploaded_file, bytes):
        image_bytes = uploaded_file
        filename = "uploaded_image"
    else:
        filename = getattr(uploaded_file, "name", "")

        if hasattr(uploaded_file, "getvalue"):
            image_bytes = uploaded_file.getvalue()
        else:
            image_bytes = uploaded_file.read()

    # 2. Reject empty files
    if not image_bytes:
        raise EmptyFileError()

    # 3. Check file size
    if len(image_bytes) > MAX_IMAGE_SIZE_BYTES:
        raise ImageTooLargeError(
            f"Image exceeds the maximum allowed size of "
            f"{MAX_IMAGE_SIZE_BYTES // (1024 * 1024)} MB."
        )

    # 4. Check file extension
    extension = Path(filename).suffix.lower()

    if extension not in {".jpg", ".jpeg", ".png"}:
        raise UnsupportedImageFormatError()

    try:
        # 5. Verify actual image format and file integrity
        with Image.open(io.BytesIO(image_bytes)) as img:
            actual_format = img.format

            if actual_format not in SUPPORTED_IMAGE_FORMATS:
                raise UnsupportedImageFormatError()

            if extension not in SUPPORTED_IMAGE_FORMATS[actual_format]:
                raise UnsupportedImageFormatError(
                    "The file extension does not match its actual image format."
                )

            width, height = img.size

            if width <= 0 or height <= 0:
                raise CorruptImageError()

            if width * height > MAX_IMAGE_PIXELS:
                raise ImageTooLargeError(
                    "Image dimensions exceed the supported limit."
                )

            img.verify()

        # 6. Reopen and fully decode the verified image
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.load()
            validated_image = img.convert("RGB")

        return validated_image

    except ValidationError:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        SyntaxError,
        ValueError,
        Image.DecompressionBombError,
    ) as error:
        raise CorruptImageError() from error

def validate_manual_choice(selected_choice, allowed_choices):
    """
    Validate the optional manually selected demo label.

    The default 'Use model prediction' option is allowed.
    Other values must exist in the approved choices.
    """

    if selected_choice is None or not isinstance(selected_choice, str):
        raise InvalidChoiceError()

    if selected_choice not in allowed_choices:
        raise InvalidChoiceError(
            "The selected demo label is not supported. "
            "Please choose a valid label."
        )

    return selected_choice
