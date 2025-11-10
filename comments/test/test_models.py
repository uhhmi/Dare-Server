""" Testing file for Comments models."""
# pylint: disable= no-member, missing-class-docstring

from book.tests.utils import mock_book, mock_collected_book
from users.test.utils import mock_user
from django.test import TestCase
from ..models import PersonalComment

class TestComments(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.book = mock_book()
        cls.user = mock_user(email="mock@mock.com", password="bentley123")
        cls.collected_book = mock_collected_book(book=cls.book, user=cls.user)

        cls.comment = PersonalComment.objects.create(
            title="Because im cool.",
            subtitle="Thinking about you, ...",
            paragraph="""
              On this day at night i always crumble
              reminiscing the hugs we used to share
              all those moments gone
              without substitute
              an impossible replacement
              left alone just to cry, to the die i'll die
            """,
            pin="home",
            author=cls.user,
            book=cls.collected_book
        )

    def test_data_integrity(self):
        """Check relational integrity between comment, book, and user"""

        self.assertEqual(
            self.comment.book,
            self.collected_book,
            f"Expected comment.book ({self.comment.book}) == collected_book ({self.collected_book})"
        )

        self.assertEqual(
            self.comment.book.book,
            self.book,
            f"Expected comment.book.book ({self.comment.book.book}) == book ({self.book})"
        )

        self.assertEqual(
            self.comment.author,
            self.user,
            f"Expected author ({self.comment.author}) == user ({self.user})"
        )

        self.assertEqual(self.comment.author_id, self.user.id)
        self.assertEqual(self.comment.book_id, self.collected_book.id)
