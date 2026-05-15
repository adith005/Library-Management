from django.contrib import admin

from .models import Book, BorrowRecord


# ─── Book Admin ───────────────────────────────────────────────────────────────

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'genre', 'available_copies', 'total_copies', 'is_active')
    list_filter = ('is_active', 'genre', 'author')
    search_fields = ('title', 'author', 'isbn')
    readonly_fields = ('available_copies',)
    list_editable = ('is_active',)
    list_per_page = 25
    fieldsets = (
        ('Book Info', {
            'fields': ('title', 'author', 'isbn', 'genre', 'description', 'published_year', 'cover_image_url')
        }),
        ('Inventory', {
            'fields': ('total_copies', 'available_copies', 'is_active')
        }),
    )


# ─── Borrow Record Admin ──────────────────────────────────────────────────────

@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'borrow_date', 'due_date', 'return_date', 'is_returned', 'fine_amount')
    list_filter = ('is_returned',)
    search_fields = ('user__username', 'book__title', 'book__isbn')
    readonly_fields = ('borrow_date', 'fine_amount', 'due_date')
    date_hierarchy = 'borrow_date'
    list_per_page = 25
    ordering = ('-borrow_date',)
