import datetime

from django.contrib.auth.models import User
from django.db import models
from django.db.models import CheckConstraint, F, Q
from django.utils import timezone


def get_default_due_date():
    return timezone.now() + datetime.timedelta(days=14)


# ─── Book ─────────────────────────────────────────────────────────────────────

class Book(models.Model):
    GENRE_CHOICES = [
        ('fiction', 'Fiction'),
        ('non_fiction', 'Non-Fiction'),
        ('sci_fi', 'Science Fiction'),
        ('fantasy', 'Fantasy'),
        ('mystery', 'Mystery'),
        ('thriller', 'Thriller'),
        ('romance', 'Romance'),
        ('history', 'History'),
        ('biography', 'Biography'),
        ('science', 'Science'),
        ('technology', 'Technology'),
        ('philosophy', 'Philosophy'),
        ('self_help', 'Self-Help'),
        ('children', "Children's"),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(max_length=13, unique=True)
    total_copies = models.IntegerField(default=1)
    available_copies = models.IntegerField(default=1)
    is_active = models.BooleanField(default=True)

    # #6 — Genre / category / description fields
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES, blank=True, default='other')
    description = models.TextField(blank=True, default='')
    published_year = models.PositiveIntegerField(null=True, blank=True)
    cover_image_url = models.URLField(blank=True, default='')

    def __str__(self):
        return f"{self.title} by {self.author}"

    class Meta:
        ordering = ['title']
        # #4 — DB-level constraint: 0 ≤ available_copies ≤ total_copies
        constraints = [
            CheckConstraint(
                check=Q(available_copies__gte=0),
                name='available_copies_non_negative'
            ),
            CheckConstraint(
                check=Q(available_copies__lte=F('total_copies')),
                name='available_copies_lte_total'
            ),
        ]


# ─── Borrow Record ────────────────────────────────────────────────────────────

class BorrowRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrow_records')
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name='borrow_records')
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(default=get_default_due_date)
    return_date = models.DateTimeField(null=True, blank=True)
    is_returned = models.BooleanField(default=False)
    fine_amount = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.user.username} borrowed {self.book.title}"

    class Meta:
        ordering = ['-borrow_date']
