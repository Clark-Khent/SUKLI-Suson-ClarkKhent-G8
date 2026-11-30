from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Expense

User = get_user_model()


class ExpenseFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='user_one', email='one@example.com',
            full_name='Test User', role='USER', password='StrongTestPass!278'
        )
        cls.other = User.objects.create_user(
            username='user_two', email='two@example.com',
            full_name='Other User', role='USER', password='StrongTestPass!279'
        )
        cls.admin = User.objects.create_user(
            username='site_admin', email='admin@example.com',
            full_name='Admin User', role='ADMIN', password='StrongTestPass!280'
        )
        cls.own_expense = Expense.objects.create(
            user=cls.user, title='Lunch', category='FOOD',
            amount=Decimal('150.00'), expense_date=timezone.localdate()
        )
        cls.other_expense = Expense.objects.create(
            user=cls.other, title='Private taxi fare', category='TRANSPORT',
            amount=Decimal('200.00'), expense_date=timezone.localdate()
        )

    def payload(self, **changes):
        values = {
            'title': 'Notebook', 'category': 'SCHOOL',
            'amount': '50.25', 'expense_date': str(timezone.localdate()),
            'notes': 'For school',
        }
        values.update(changes)
        return values

    def test_anonymous_user_redirected_to_login(self):
        response = self.client.get(reverse('expenses:list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response['Location'])

    def test_user_sees_only_their_expenses(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('expenses:list'))
        self.assertContains(response, 'Lunch')
        self.assertNotContains(response, 'Private taxi fare')

    def test_create_record_and_owner_cannot_be_forged(self):
        self.client.force_login(self.user)
        data = self.payload(user=str(self.other.pk))
        response = self.client.post(reverse('expenses:create'), data)
        self.assertRedirects(response, reverse('expenses:list'))
        expense = Expense.objects.get(title='Notebook')
        self.assertEqual(expense.user, self.user)
        self.assertEqual(expense.amount, Decimal('50.25'))

    def test_update_own_expense(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('expenses:edit', args=[self.own_expense.pk]), self.payload(title='Lunch updated'))
        self.assertRedirects(response, reverse('expenses:list'))
        self.own_expense.refresh_from_db()
        self.assertEqual(self.own_expense.title, 'Lunch updated')

    def test_other_users_cannot_read_or_edit_or_delete_record(self):
        self.client.force_login(self.user)
        for name in ['edit', 'delete']:
            url = reverse(f'expenses:{name}', args=[self.other_expense.pk])
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(self.client.post(url, self.payload()).status_code, 404)
        self.assertTrue(Expense.objects.filter(pk=self.other_expense.pk).exists())

    def test_delete_requires_post_and_confirmation(self):
        self.client.force_login(self.user)
        url = reverse('expenses:delete', args=[self.own_expense.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Expense.objects.filter(pk=self.own_expense.pk).exists())
        self.assertRedirects(self.client.post(url), reverse('expenses:list'))
        self.assertFalse(Expense.objects.filter(pk=self.own_expense.pk).exists())

    def test_amount_cannot_be_zero_or_negative(self):
        self.client.force_login(self.user)
        for amount in ['0', '-5']:
            response = self.client.post(reverse('expenses:create'), self.payload(amount=amount))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'Amount')
        self.assertFalse(Expense.objects.filter(title='Notebook').exists())

    def test_future_date_is_rejected(self):
        self.client.force_login(self.user)
        future = str(timezone.localdate() + timedelta(days=1))
        response = self.client.post(reverse('expenses:create'), self.payload(expense_date=future))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'cannot be in the future')

    def test_admin_cannot_enter_user_expense_workspace(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('expenses:list')).status_code, 403)
        self.assertEqual(self.client.get(reverse('expenses:create')).status_code, 403)
        self.assertEqual(self.client.get(reverse('expenses:edit', args=[self.own_expense.pk])).status_code, 403)
