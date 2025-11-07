""" Pdf Model Validators """
# pylint: disable=invalid-name
from django.core.exceptions import ValidationError
from PIL import Image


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
