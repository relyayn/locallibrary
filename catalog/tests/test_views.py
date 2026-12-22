import datetime
import uuid

from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from catalog.models import Author, Book, BookInstance


class AuthorListViewTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        # 13 авторов, чтобы проверить страницы
        for author_num in range(13):
            Author.objects.create(first_name='Christian %s' % author_num, last_name='Surname %s' % author_num)

    def test_view_url_exists(self):
        resp = self.client.get('/catalog/authors/')
        self.assertEqual(resp.status_code, 200)

    def test_view_uses_correct_template(self):
        resp = self.client.get(reverse('authors'))
        self.assertTemplateUsed(resp, 'catalog/author_list.html')

    def test_pagination_is_ten(self):
        resp = self.client.get(reverse('authors'))
        self.assertTrue(resp.context['is_paginated'])
        self.assertEqual(len(resp.context['author_list']), 10)

    def test_second_page(self):
        resp = self.client.get(reverse('authors') + '?page=2')
        self.assertEqual(len(resp.context['author_list']), 3)


class LibraryTestCase(TestCase):
    """Общие данные: читатель, библиотекарь и две выданные книги"""

    def setUp(self):
        self.user1 = User.objects.create_user(username='testuser1', password='12345')
        self.user2 = User.objects.create_user(username='testuser2', password='12345')
        permission = Permission.objects.get(codename='can_mark_returned')
        self.user2.user_permissions.add(permission)

        self.author = Author.objects.create(first_name='John', last_name='Smith')
        self.book = Book.objects.create(title='Book Title', summary='My summary', isbn='1234567890123', author=self.author)
        date = datetime.date.today() + datetime.timedelta(days=5)
        self.copy1 = BookInstance.objects.create(book=self.book, imprint='2016', due_back=date, borrower=self.user1, status='o')
        self.copy2 = BookInstance.objects.create(book=self.book, imprint='2016', due_back=date, borrower=self.user2, status='o')


class LoanedBooksByUserListViewTest(LibraryTestCase):
    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('my-borrowed'))
        self.assertRedirects(resp, '/accounts/login/?next=/catalog/mybooks/')

    def test_only_own_books_in_list(self):
        self.client.login(username='testuser1', password='12345')
        resp = self.client.get(reverse('my-borrowed'))
        self.assertEqual(list(resp.context['bookinstance_list']), [self.copy1])


class LoanedBooksAllListViewTest(LibraryTestCase):
    def test_user_without_permission(self):
        self.client.login(username='testuser1', password='12345')
        resp = self.client.get(reverse('all-borrowed'))
        self.assertEqual(resp.status_code, 403)

    def test_librarian_sees_all_books(self):
        self.client.login(username='testuser2', password='12345')
        resp = self.client.get(reverse('all-borrowed'))
        self.assertEqual(len(resp.context['bookinstance_list']), 2)


class RenewBookInstancesViewTest(LibraryTestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse('renew-book-librarian', kwargs={'pk': self.copy1.pk})

    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(resp.url.startswith('/accounts/login/'))

    def test_user_without_permission(self):
        self.client.login(username='testuser1', password='12345')
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, 403)

    def test_404_for_wrong_book(self):
        self.client.login(username='testuser2', password='12345')
        resp = self.client.get(reverse('renew-book-librarian', kwargs={'pk': uuid.uuid4()}))
        self.assertEqual(resp.status_code, 404)

    def test_initial_date_is_three_weeks_ahead(self):
        self.client.login(username='testuser2', password='12345')
        resp = self.client.get(self.url)
        date = datetime.date.today() + datetime.timedelta(weeks=3)
        self.assertEqual(resp.context['form'].initial['renewal_date'], date)

    def test_renew_book(self):
        self.client.login(username='testuser2', password='12345')
        date = datetime.date.today() + datetime.timedelta(weeks=2)
        resp = self.client.post(self.url, {'renewal_date': date})
        self.assertRedirects(resp, reverse('all-borrowed'))
        self.copy1.refresh_from_db()
        self.assertEqual(self.copy1.due_back, date)

    def test_date_in_past(self):
        self.client.login(username='testuser2', password='12345')
        date = datetime.date.today() - datetime.timedelta(weeks=1)
        resp = self.client.post(self.url, {'renewal_date': date})
        self.assertFormError(resp.context['form'], 'renewal_date', 'Invalid date - renewal in past')


class AuthorCreateViewTest(LibraryTestCase):
    def test_redirect_if_not_logged_in(self):
        resp = self.client.get(reverse('author_create'))
        self.assertRedirects(resp, '/accounts/login/?next=/catalog/author/create/')

    def test_user_without_permission(self):
        self.client.login(username='testuser1', password='12345')
        resp = self.client.get(reverse('author_create'))
        self.assertEqual(resp.status_code, 403)

    def test_librarian_creates_author(self):
        self.client.login(username='testuser2', password='12345')
        resp = self.client.post(reverse('author_create'), {'first_name': 'New', 'last_name': 'Author'})
        author = Author.objects.get(last_name='Author')
        self.assertRedirects(resp, author.get_absolute_url())
