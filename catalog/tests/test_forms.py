import datetime

from django.test import TestCase

from catalog.forms import RenewBookForm


class RenewBookFormTest(TestCase):
    def check_date(self, date):
        form = RenewBookForm(data={'renewal_date': date})
        return form.is_valid()

    def test_help_text(self):
        form = RenewBookForm()
        self.assertEqual(form.fields['renewal_date'].help_text, 'Enter a date between now and 4 weeks (default 3).')

    def test_date_in_past(self):
        self.assertFalse(self.check_date(datetime.date.today() - datetime.timedelta(days=1)))

    def test_date_today(self):
        self.assertTrue(self.check_date(datetime.date.today()))

    def test_date_max(self):
        self.assertTrue(self.check_date(datetime.date.today() + datetime.timedelta(weeks=4)))

    def test_date_too_far_in_future(self):
        self.assertFalse(self.check_date(datetime.date.today() + datetime.timedelta(weeks=4, days=1)))
