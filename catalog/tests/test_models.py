import datetime

from django.test import TestCase

from catalog.models import Author, Book, BookInstance, Genre


class AuthorModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = Author.objects.create(first_name='Big', last_name='Bob')

    def test_first_name_label(self):
        field_label = self.author._meta.get_field('first_name').verbose_name
        self.assertEqual(field_label, 'first name')

    def test_date_of_death_label(self):
        field_label = self.author._meta.get_field('date_of_death').verbose_name
        self.assertEqual(field_label, 'Died')

    def test_first_name_max_length(self):
        max_length = self.author._meta.get_field('first_name').max_length
        self.assertEqual(max_length, 100)

    def test_object_name(self):
        self.assertEqual(str(self.author), 'Bob, Big')

    def test_get_absolute_url(self):
        self.assertEqual(self.author.get_absolute_url(), '/catalog/author/%s' % self.author.id)


class BookModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.book = Book.objects.create(title='Book Title', summary='My summary', isbn='1234567890123')
        cls.book.genre.set([Genre.objects.create(name='Fantasy'), Genre.objects.create(name='Novel')])

    def test_object_name(self):
        self.assertEqual(str(self.book), 'Book Title')

    def test_display_genre(self):
        self.assertEqual(self.book.display_genre(), 'Fantasy, Novel')

    def test_get_absolute_url(self):
        self.assertEqual(self.book.get_absolute_url(), '/catalog/book/%s' % self.book.id)


class BookInstanceModelTest(TestCase):
    def test_is_overdue(self):
        today = datetime.date.today()
        day = datetime.timedelta(days=1)
        self.assertTrue(BookInstance(due_back=today - day).is_overdue)
        self.assertFalse(BookInstance(due_back=today).is_overdue)
        self.assertFalse(BookInstance(due_back=today + day).is_overdue)
        self.assertFalse(BookInstance().is_overdue)
