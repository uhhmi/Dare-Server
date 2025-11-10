""" Utils elements based on User model. """
from ..models import DareUser

def mock_user(email, password):
    """ Mock User for testing purposes."""

    return DareUser.objects.create(
        email=email,
        password=password,
    )
