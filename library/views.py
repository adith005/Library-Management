import logging
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.cache import cache
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Book, BorrowRecord
from .permissions import IsAdminOrReadOnly
from .serializers import BookSerializer, BorrowRecordSerializer, UserSerializer

logger = logging.getLogger('library')

# ─── Pagination ───────────────────────────────────────────────────────────────

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


# ─── Auth ─────────────────────────────────────────────────────────────────────

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = UserSerializer


# ─── Books ────────────────────────────────────────────────────────────────────

BOOKS_CACHE_KEY = 'books_list'


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.filter(is_active=True)
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['author', 'available_copies']
    # #17 — ISBN added to search fields
    search_fields = ['title', 'author', 'isbn']
    ordering_fields = ['title', 'id']
    ordering = ['id']

    @method_decorator(cache_page(60))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    # #1 — Invalidate cache on any write operation
    def _invalidate_cache(self):
        cache.clear()
        logger.info("Book list cache invalidated.")

    def perform_create(self, serializer):
        book = serializer.save()
        self._invalidate_cache()
        logger.info("Book created: %s (id=%s)", book.title, book.pk)

    def perform_update(self, serializer):
        book = serializer.save()
        self._invalidate_cache()
        logger.info("Book updated: %s (id=%s)", book.title, book.pk)

    def destroy(self, request, *args, **kwargs):
        book = self.get_object()
        book.is_active = False
        book.save()
        self._invalidate_cache()
        logger.info("Book soft-deleted: %s (id=%s)", book.title, book.pk)
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Borrow ───────────────────────────────────────────────────────────────────

class BorrowBookView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, book_id):
        user = request.user

        with transaction.atomic():
            book = get_object_or_404(Book.objects.select_for_update(), id=book_id)

            if book.available_copies <= 0:
                return Response(
                    {"error": "No copies available for borrowing."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if BorrowRecord.objects.filter(user=user, book=book, is_returned=False).exists():
                return Response(
                    {"error": "You have already borrowed this book and not returned it."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # #5 — Per-user borrow limit
            from django.conf import settings as django_settings
            max_borrows = getattr(django_settings, 'MAX_BORROW_LIMIT', 5)
            active_count = BorrowRecord.objects.filter(user=user, is_returned=False).count()
            if active_count >= max_borrows:
                return Response(
                    {"error": f"Borrow limit of {max_borrows} books reached. Return a book before borrowing another."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            book.available_copies -= 1
            book.save()

            borrow_record = BorrowRecord.objects.create(user=user, book=book)
            serializer = BorrowRecordSerializer(borrow_record)

            logger.info("User '%s' borrowed '%s' (due: %s)", user.username, book.title, borrow_record.due_date)
            return Response(serializer.data, status=status.HTTP_201_CREATED)


# ─── Return ───────────────────────────────────────────────────────────────────

class ReturnBookView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, book_id):
        user = request.user

        with transaction.atomic():
            book = get_object_or_404(Book.objects.select_for_update(), id=book_id)

            borrow_record = BorrowRecord.objects.filter(
                user=user, book=book, is_returned=False
            ).first()
            if not borrow_record:
                return Response(
                    {"error": "You do not have an active borrow record for this book."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            borrow_record.is_returned = True
            borrow_record.return_date = timezone.now()

            if borrow_record.return_date > borrow_record.due_date:
                days_late = (borrow_record.return_date - borrow_record.due_date).days
                if days_late > 0:
                    borrow_record.fine_amount = Decimal('1.00') * days_late
                    logger.warning(
                        "User '%s' returned '%s' %d day(s) late. Fine: $%s",
                        user.username, book.title, days_late, borrow_record.fine_amount
                    )

            borrow_record.save()
            book.available_copies += 1
            book.save()

            serializer = BorrowRecordSerializer(borrow_record)
            logger.info("User '%s' returned '%s'.", user.username, book.title)
            return Response(serializer.data, status=status.HTTP_200_OK)


# ─── My Borrows ───────────────────────────────────────────────────────────────

class MyBorrowsView(generics.ListAPIView):
    serializer_class = BorrowRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return BorrowRecord.objects.filter(user=self.request.user).order_by('-borrow_date')
