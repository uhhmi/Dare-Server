""" Pdf Model Validators """
# pylint: disable=invalid-name
from django.core.exceptions import ValidationError
from PIL import Image

# Not used at the moment
def resolution_validator (i):
    """
      Image validator to ensure the size and dimension are correct

      i (PIL Image.Image) : Image to validate
    """

    MAX_WIDTH = 320
    MAX_HEIGHT = 380

    MAX_SIZE = 2 * 1024 *1024

    if i.size > MAX_SIZE:
        raise ValidationError("the image must not exceed the max size (max size 5Mb)")
    with Image.open(i) as img:
        width, height = img.size

        if width > MAX_WIDTH:
            raise ValidationError(f"Max Width must not be exceeded ({MAX_WIDTH})")
        if height > MAX_HEIGHT:
            raise ValidationError(f"Max Height must not be exceeded ({MAX_HEIGHT})")

# JPEG2000 (JPX), Pdf validator
def detect_jpx(file):
    try:
        chunk_size = 1024 * 1024  # 1 MB

        while True:
            chunk = file.read(chunk_size)
            if not chunk:
                break

            if b"/JPXDecode" in chunk:
                raise ValidationError("This PDF contains JPEG2000 images not supported by the viewer.")
    finally:
        file.seek(0)