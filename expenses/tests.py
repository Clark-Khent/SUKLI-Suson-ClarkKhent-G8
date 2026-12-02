
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django.views.defaults import server_error

from .models import Expense


User = get_user_model()


class ExpenseFlowTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='user_one',
            email='one@example.com',
            full_name='Test User',
            role='USER',
            password='StrongTestPass!278'
        )

        cls.other = User.objects.create_user(
            username='user_two',
            email='two@example.com',
            full_name='Other User',
            role='USER',
            password='StrongTestPass!279'
        )

        cls.admin = User.objects.create_user(
            username='site_admin',
            email='admin@example.com',
            full_name='Admin User',
            role='ADMIN',
            password='StrongTestPass!280'
        )

        cls.own_expense = Expense.objects.create(
            user=cls.user,
            title='Lunch',
            category='FOOD',
            amount=Decimal('150.00'),
            expense_date=timezone.localdate()
        )

        cls.other_expense = Expense.objects.create(
            user=cls.other,
            title='Private taxi fare',
            category='TRANSPORT',
            amount=Decimal('200.00'),
            expense_date=timezone.localdate()
        )

    def payload(self, **changes):
        values = {
            'title': 'Notebook',
            'category': 'SCHOOL',
            'amount': '50.25',
            'expense_date': str(timezone.localdate()),
            'notes': 'For school',
        }
        values.update(changes)
        return values

    # Original PD2 tests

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

        response = self.client.post(
            reverse('expenses:create'), data
        )

        self.assertRedirects(
            response, reverse('expenses:list')
        )

        expense = Expense.objects.get(title='Notebook')
        self.assertEqual(expense.user, self.user)
        self.assertEqual(expense.amount, Decimal('50.25'))

    def test_update_own_expense(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('expenses:edit', args=[self.own_expense.pk]),
            self.payload(title='Lunch updated')
        )

        self.assertRedirects(
            response, reverse('expenses:list')
        )

        self.own_expense.refresh_from_db()
        self.assertEqual(
            self.own_expense.title, 'Lunch updated'
        )

    def test_other_users_cannot_read_or_edit_or_delete_record(self):
        self.client.force_login(self.user)

        for name in ['edit', 'delete']:
            url = reverse(
                f'expenses:{name}',
                args=[self.other_expense.pk]
            )

            self.assertEqual(
                self.client.get(url).status_code, 404
            )

            self.assertEqual(
                self.client.post(
                    url, self.payload()
                ).status_code,
                404
            )

        self.assertTrue(
            Expense.objects.filter(
                pk=self.other_expense.pk
            ).exists()
        )

    def test_delete_requires_post_and_confirmation(self):
        self.client.force_login(self.user)

        url = reverse(
            'expenses:delete',
            args=[self.own_expense.pk]
        )

        self.assertEqual(
            self.client.get(url).status_code, 200
        )

        self.assertTrue(
            Expense.objects.filter(
                pk=self.own_expense.pk
            ).exists()
        )

        self.assertRedirects(
            self.client.post(url),
            reverse('expenses:list')
        )

        self.assertFalse(
            Expense.objects.filter(
                pk=self.own_expense.pk
            ).exists()
        )

    def test_amount_cannot_be_zero_or_negative(self):
        self.client.force_login(self.user)

        for amount in ['0', '-5']:
            response = self.client.post(
                reverse('expenses:create'),
                self.payload(amount=amount)
            )

            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'Amount')

            self.assertFalse(
                Expense.objects.filter(
                    title='Notebook'
                ).exists()
            )

    def test_future_date_is_rejected(self):
        self.client.force_login(self.user)

        future = str(
            timezone.localdate() + timedelta(days=1)
        )

        response = self.client.post(
            reverse('expenses:create'),
            self.payload(expense_date=future)
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, 'cannot be in the future'
        )

    def test_admin_cannot_enter_user_expense_workspace(self):
        self.client.force_login(self.admin)

        self.assertEqual(
            self.client.get(
                reverse('expenses:list')
            ).status_code,
            403
        )

        self.assertEqual(
            self.client.get(
                reverse('expenses:create')
            ).status_code,
            403
        )

        self.assertEqual(
            self.client.get(
                reverse(
                    'expenses:edit',
                    args=[self.own_expense.pk]
                )
            ).status_code,
            403
        )

    # New PD3 security and validation tests

    def test_all_expense_views_require_login(self):
        urls = [
            reverse('expenses:list'),
            reverse('expenses:create'),
            reverse(
                'expenses:edit',
                args=[self.own_expense.pk]
            ),
            reverse(
                'expenses:delete',
                args=[self.own_expense.pk]
            ),
        ]

        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn('/login/', response['Location'])

    def test_invalid_expense_id_returns_404(self):
        self.client.force_login(self.user)

        for name in ['edit', 'delete']:
            url = reverse(
                f'expenses:{name}',
                args=[999999]
            )

            self.assertEqual(
                self.client.get(url).status_code,
                404
            )

            self.assertEqual(
                self.client.post(
                    url, self.payload()
                ).status_code,
                404
            )

    def test_blank_title_is_rejected(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('expenses:create'),
            self.payload(title='   ')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            response.context['form'].errors.get('title')
        )

        self.assertFalse(
            Expense.objects.filter(
                title='Notebook'
            ).exists()
        )

    def test_invalid_category_is_rejected(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('expenses:create'),
            self.payload(category='INVALID_CATEGORY')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            response.context['form'].errors.get('category')
        )

        self.assertFalse(
            Expense.objects.filter(
                title='Notebook'
            ).exists()
        )

    def test_unsupported_http_methods_return_405(self):
        self.client.force_login(self.user)

        self.assertEqual(
            self.client.post(
                reverse('expenses:list'),
                self.payload()
            ).status_code,
            405
        )

        self.assertEqual(
            self.client.put(
                reverse('expenses:create')
            ).status_code,
            405
        )

        self.assertEqual(
            self.client.put(
                reverse(
                    'expenses:edit',
                    args=[self.own_expense.pk]
                )
            ).status_code,
            405
        )

        self.assertEqual(
            self.client.delete(
                reverse(
                    'expenses:delete',
                    args=[self.own_expense.pk]
                )
            ).status_code,
            405
        )

        self.assertTrue(
            Expense.objects.filter(
                pk=self.own_expense.pk
            ).exists()
        )

    def test_admin_cannot_modify_expenses(self):
        self.client.force_login(self.admin)

        self.assertEqual(
            self.client.post(
                reverse('expenses:create'),
                self.payload()
            ).status_code,
            403
        )

        self.assertEqual(
            self.client.post(
                reverse(
                    'expenses:edit',
                    args=[self.own_expense.pk]
                ),
                self.payload(title='Unauthorized edit')
            ).status_code,
            403
        )

        self.assertEqual(
            self.client.post(
                reverse(
                    'expenses:delete',
                    args=[self.own_expense.pk]
                )
            ).status_code,
            403
        )

        self.own_expense.refresh_from_db()
        self.assertEqual(self.own_expense.title, 'Lunch')

        self.assertTrue(
            Expense.objects.filter(
                pk=self.own_expense.pk
            ).exists()
        )

    def test_csrf_protection_on_write_actions(self):
        protected_client = Client(
            enforce_csrf_checks=True
        )
        protected_client.force_login(self.user)

        responses = [
            protected_client.post(
                reverse('expenses:create'),
                self.payload()
            ),
            protected_client.post(
                reverse(
                    'expenses:edit',
                    args=[self.own_expense.pk]
                ),
                self.payload(title='Unauthorized change')
            ),
            protected_client.post(
                reverse(
                    'expenses:delete',
                    args=[self.own_expense.pk]
                )
            ),
        ]

        for response in responses:
            self.assertEqual(response.status_code, 403)

        self.own_expense.refresh_from_db()
        self.assertEqual(self.own_expense.title, 'Lunch')

    def test_expense_forms_include_csrf_token(self):
        self.client.force_login(self.user)

        urls = [
            reverse('expenses:create'),
            reverse(
                'expenses:edit',
                args=[self.own_expense.pk]
            ),
            reverse(
                'expenses:delete',
                args=[self.own_expense.pk]
            ),
        ]

        for url in urls:
            response = self.client.get(url)
            self.assertContains(
                response, 'name="csrfmiddlewaretoken"'
            )

    @override_settings(
        DEBUG=False,
        ALLOWED_HOSTS=['testserver']
    )
    def test_custom_404_page(self):
        response = self.client.get(
            '/pd3-nonexistent-page/'
        )

        self.assertEqual(response.status_code, 404)
        self.assertContains(
            response,
            'Page Not Found',
            status_code=404
        )

    def test_custom_500_handler(self):
        request = RequestFactory().get('/')

        response = server_error(request)

        self.assertEqual(response.status_code, 500)
        self.assertIn(
            b'Something Went Wrong',
            response.content
        )


class StandardFeatureRegressionTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='standard_user',
            email='standard@example.com',
            full_name='Standard User',
            role='USER',
            password='StrongTestPass!281'
        )

        cls.admin = User.objects.create_user(
            username='standard_admin',
            email='standard-admin@example.com',
            full_name='Standard Admin',
            role='ADMIN',
            password='StrongTestPass!282'
        )

    def test_registration_and_login_pages_load(self):
        self.assertEqual(
            self.client.get(
                reverse('register')
            ).status_code,
            200
        )

        self.assertEqual(
            self.client.get(
                reverse('login')
            ).status_code,
            200
        )

    def test_registration_creates_user_account(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'new_pd3_user',
                'full_name': 'New PD3 User',
                'email': 'newpd3@example.com',
                'contact_number': '',
                'password1': 'SafeDemoPass!592',
                'password2': 'SafeDemoPass!592',
            }
        )

        self.assertRedirects(
            response, reverse('login')
        )

        created = User.objects.get(
            username='new_pd3_user'
        )
        self.assertEqual(created.role, 'USER')

    def test_login_and_logout_flow(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'standard_user',
                'password': 'StrongTestPass!281',
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response['Location'],
            reverse('dashboard')
        )

        self.assertEqual(
            self.client.get(
                reverse('user_dashboard')
            ).status_code,
            200
        )

        self.assertEqual(
            self.client.get(
                reverse('logout')
            ).status_code,
            405
        )

        response = self.client.post(
            reverse('logout')
        )

        self.assertRedirects(
            response, reverse('login')
        )

        self.assertEqual(
            self.client.get(
                reverse('profile')
            ).status_code,
            302
        )

    def test_role_based_dashboard_access(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('dashboard')
        )
        self.assertEqual(
            response['Location'],
            reverse('user_dashboard')
        )

        self.assertEqual(
            self.client.get(
                reverse('admin_dashboard')
            ).status_code,
            403
        )

        self.client.force_login(self.admin)

        response = self.client.get(
            reverse('dashboard')
        )
        self.assertEqual(
            response['Location'],
            reverse('admin_dashboard')
        )

        self.assertEqual(
            self.client.get(
                reverse('user_dashboard')
            ).status_code,
            403
        )

    def test_profile_access_and_update(self):
        self.assertEqual(
            self.client.get(
                reverse('profile')
            ).status_code,
            302
        )

        self.client.force_login(self.user)

        self.assertEqual(
            self.client.get(
                reverse('profile')
            ).status_code,
            200
        )

        response = self.client.post(
            reverse('profile'),
            {
                'full_name': 'Updated Standard User',
                'email': 'standard@example.com',
                'contact_number': '09123456789',
            }
        )

        self.assertRedirects(
            response, reverse('profile')
        )

        self.user.refresh_from_db()
        self.assertEqual(
            self.user.full_name,
            'Updated Standard User'
        )
