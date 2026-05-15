from decimal import Decimal

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Book, BorrowRecord


# ─── Helpers ──────────────────────────────────────────────────────────────────

def make_book(title='Test Book', author='Author', isbn='1234567890', copies=2):
    return Book.objects.create(
        title=title, author=author, isbn=isbn,
        total_copies=copies, available_copies=copies
    )


def get_tokens(client, username, password):
    response = client.post('/api/v1/login/', {'username': username, 'password': password})
    return response.data['access'], response.data.get('refresh')


# ─── Auth Tests ───────────────────────────────────────────────────────────────

class AuthTestCase(APITestCase):
    def test_register_success(self):
        response = self.client.post('/api/v1/register/', {
            'username': 'newuser', 'password': 'StrongPass123!', 'email': 'u@x.com'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('id', response.data)

    def test_register_weak_password_rejected(self):
        """#11 — Password validation must reject weak passwords."""
        response = self.client.post('/api/v1/register/', {
            'username': 'weakuser', 'password': '123'
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_common_password_rejected(self):
        """#11 — 'password' is too common."""
        response = self.client.post('/api/v1/register/', {
            'username': 'baduser', 'password': 'password'
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_returns_tokens(self):
        User.objects.create_user(username='loginuser', password='StrongPass123!')
        response = self.client.post('/api/v1/login/', {
            'username': 'loginuser', 'password': 'StrongPass123!'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_token_refresh(self):
        """#9 — /token/refresh/ must return a new access token."""
        User.objects.create_user(username='refreshuser', password='StrongPass123!')
        _, refresh = get_tokens(self.client, 'refreshuser', 'StrongPass123!')
        response = self.client.post('/api/v1/token/refresh/', {'refresh': refresh})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_unauthenticated_request_returns_401(self):
        """Unauthenticated access must be rejected."""
        response = self.client.get('/api/v1/books/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# ─── Book Tests ───────────────────────────────────────────────────────────────

class BookTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='reader', password='StrongPass123!')
        self.admin = User.objects.create_superuser(username='admin', password='AdminPass123!')
        self.book = make_book()
        self.user_token, _ = get_tokens(self.client, 'reader', 'StrongPass123!')
        self.admin_token, _ = get_tokens(self.client, 'admin', 'AdminPass123!')

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_list_books(self):
        from django.core.cache import cache
        cache.clear()  # Ensure no stale cache from prior test runs
        self.auth(self.user_token)
        response = self.client.get('/api/v1/books/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data['results']), 1)

    def test_search_by_isbn(self):
        """#17 — ISBN must be searchable."""
        self.auth(self.user_token)
        response = self.client.get('/api/v1/books/?search=1234567890')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['results'][0]['isbn'], '1234567890')

    def test_create_book_admin_only(self):
        """Non-admins cannot create books."""
        self.auth(self.user_token)
        response = self.client.post('/api/v1/books/', {
            'title': 'New', 'author': 'A', 'isbn': '9999999999',
            'total_copies': 1, 'available_copies': 1
        })
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_book(self):
        self.auth(self.admin_token)
        response = self.client.post('/api/v1/books/', {
            'title': 'Admin Book', 'author': 'A', 'isbn': '8888888888',
            'total_copies': 3, 'available_copies': 3
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_soft_delete(self):
        """Deleted books should be inactive, not physically removed."""
        self.auth(self.admin_token)
        self.client.delete(f'/api/v1/books/{self.book.id}/')
        self.book.refresh_from_db()
        self.assertFalse(self.book.is_active)

    def test_deleted_book_hidden_from_list(self):
        self.auth(self.admin_token)
        self.client.delete(f'/api/v1/books/{self.book.id}/')
        self.auth(self.user_token)
        response = self.client.get('/api/v1/books/')
        self.assertEqual(len(response.data['results']), 0)

    def test_book_genre_field(self):
        """#6 — Genre field must be present in API response."""
        self.auth(self.user_token)
        response = self.client.get(f'/api/v1/books/{self.book.id}/')
        self.assertIn('genre', response.data)
        self.assertIn('description', response.data)


# ─── Borrow / Return Tests ────────────────────────────────────────────────────

class BorrowReturnTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='borrower', password='StrongPass123!')
        self.admin = User.objects.create_superuser(username='admin2', password='AdminPass123!')
        self.book = make_book(isbn='5555555555', copies=2)
        self.user_token, _ = get_tokens(self.client, 'borrower', 'StrongPass123!')
        self.admin_token, _ = get_tokens(self.client, 'admin2', 'AdminPass123!')

    def auth_user(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.user_token}')

    def test_borrow_and_return(self):
        self.auth_user()
        r = self.client.post(f'/api/v1/borrow/{self.book.id}/')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 1)

        r = self.client.post(f'/api/v1/return/{self.book.id}/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)

    def test_duplicate_borrow_rejected(self):
        self.auth_user()
        self.client.post(f'/api/v1/borrow/{self.book.id}/')
        r = self.client.post(f'/api/v1/borrow/{self.book.id}/')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_return_unborrowed_book_rejected(self):
        self.auth_user()
        r = self.client.post(f'/api/v1/return/{self.book.id}/')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_borrow_unavailable_book_rejected(self):
        self.book.available_copies = 0
        self.book.total_copies = 0
        self.book.save()
        self.auth_user()
        r = self.client.post(f'/api/v1/borrow/{self.book.id}/')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_borrow_limit_enforced(self):
        """#5 — User cannot borrow more than MAX_BORROW_LIMIT books."""
        from django.conf import settings
        limit = settings.MAX_BORROW_LIMIT
        # Create enough books
        books = [make_book(isbn=f'100000000{i}', copies=1) for i in range(limit + 1)]
        self.auth_user()
        for book in books[:limit]:
            r = self.client.post(f'/api/v1/borrow/{book.id}/')
            self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        # The (limit+1)th borrow must be rejected
        r = self.client.post(f'/api/v1/borrow/{books[limit].id}/')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('limit', r.data['error'].lower())

    def test_serializer_exposes_due_date_and_fine(self):
        """#2 — due_date and fine_amount must appear in borrow record response."""
        self.auth_user()
        r = self.client.post(f'/api/v1/borrow/{self.book.id}/')
        self.assertIn('due_date', r.data)
        self.assertIn('fine_amount', r.data)
        self.assertIn('is_overdue', r.data)

    def test_overdue_fine_calculated_on_return(self):
        """Fine of $1/day must be applied when returning late."""
        self.auth_user()
        self.client.post(f'/api/v1/borrow/{self.book.id}/')

        # Backdate the due_date to simulate overdue
        record = BorrowRecord.objects.get(user=self.user, book=self.book, is_returned=False)
        record.due_date = timezone.now() - timezone.timedelta(days=3)
        record.save()

        r = self.client.post(f'/api/v1/return/{self.book.id}/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(r.data['fine_amount']), Decimal('3.00'))

    def test_no_fine_when_returned_on_time(self):
        self.auth_user()
        self.client.post(f'/api/v1/borrow/{self.book.id}/')
        r = self.client.post(f'/api/v1/return/{self.book.id}/')
        self.assertEqual(Decimal(r.data['fine_amount']), Decimal('0.00'))

    def test_my_borrows_returns_only_own_records(self):
        other = User.objects.create_user(username='other', password='StrongPass123!')
        BorrowRecord.objects.create(user=other, book=self.book)

        self.auth_user()
        r = self.client.get('/api/v1/my-borrows/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        # my-borrows uses ListAPIView with pagination, results are in 'results' key
        records = r.data['results'] if isinstance(r.data, dict) else r.data
        for record in records:
            self.assertEqual(record['user'], self.user.id)
