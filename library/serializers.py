from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers

from .models import Book, BorrowRecord


# ─── User ─────────────────────────────────────────────────────────────────────

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email')
        extra_kwargs = {'password': {'write_only': True}}

    # #11 — Password strength validation
    def validate_password(self, value):
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(list(e.messages))
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user


# ─── Book ─────────────────────────────────────────────────────────────────────

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'


# ─── Borrow Record ────────────────────────────────────────────────────────────

class BorrowRecordSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_author = serializers.CharField(source='book.author', read_only=True)
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = BorrowRecord
        # #2 — due_date and fine_amount now exposed
        fields = (
            'id', 'user', 'book', 'book_title', 'book_author',
            'borrow_date', 'due_date', 'return_date',
            'is_returned', 'fine_amount', 'is_overdue',
        )
        read_only_fields = ('user', 'borrow_date', 'due_date', 'return_date', 'is_returned', 'fine_amount')

    def get_is_overdue(self, obj):
        from django.utils import timezone
        if obj.is_returned:
            return False
        return timezone.now() > obj.due_date
