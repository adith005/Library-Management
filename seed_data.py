import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'library_system.settings')
django.setup()

from django.contrib.auth.models import User
from library.models import Book, BorrowRecord
from datetime import timedelta
from django.utils import timezone

def seed():
    print("Creating users...")
    users = []
    for i in range(1, 6):
        username = f"reader{i}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(username=username, email=f"{username}@example.com", password="password123")
            users.append(user)
        else:
            users.append(User.objects.get(username=username))

    print("Creating books...")
    book_data = [
        {"title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "isbn": "9780743273565", "total_copies": 5},
        {"title": "To Kill a Mockingbird", "author": "Harper Lee", "isbn": "9780060935467", "total_copies": 3},
        {"title": "1984", "author": "George Orwell", "isbn": "9780451524935", "total_copies": 4},
        {"title": "Pride and Prejudice", "author": "Jane Austen", "isbn": "9780141439518", "total_copies": 2},
        {"title": "The Catcher in the Rye", "author": "J.D. Salinger", "isbn": "9780316769488", "total_copies": 6},
        {"title": "The Hobbit", "author": "J.R.R. Tolkien", "isbn": "9780547928227", "total_copies": 10},
        {"title": "Fahrenheit 451", "author": "Ray Bradbury", "isbn": "9781451673319", "total_copies": 4},
        {"title": "Moby-Dick", "author": "Herman Melville", "isbn": "9781503280786", "total_copies": 1},
        {"title": "War and Peace", "author": "Leo Tolstoy", "isbn": "9781400079988", "total_copies": 2},
        {"title": "Brave New World", "author": "Aldous Huxley", "isbn": "9780060850524", "total_copies": 5},
    ]

    books = []
    for data in book_data:
        book, created = Book.objects.get_or_create(
            isbn=data['isbn'],
            defaults={
                'title': data['title'],
                'author': data['author'],
                'total_copies': data['total_copies'],
                'available_copies': data['total_copies']
            }
        )
        books.append(book)

    print("Creating borrow records...")
    # Give some users some borrowed books
    # Let's borrow Moby-Dick to reader1 (making it 0 copies available)
    book = Book.objects.get(isbn="9781503280786") # Moby-Dick
    if book.available_copies > 0 and not BorrowRecord.objects.filter(user=users[0], book=book, is_returned=False).exists():
        BorrowRecord.objects.create(user=users[0], book=book)
        book.available_copies -= 1
        book.save()

    # Create an overdue book for reader2
    book2 = Book.objects.get(isbn="9780743273565") # Gatsby
    if book2.available_copies > 0 and not BorrowRecord.objects.filter(user=users[1], book=book2, is_returned=False).exists():
        record = BorrowRecord.objects.create(user=users[1], book=book2)
        # Hack the dates to make it overdue
        record.borrow_date = timezone.now() - timedelta(days=20)
        record.due_date = timezone.now() - timedelta(days=6)
        record.save()
        book2.available_copies -= 1
        book2.save()

    print("Database seeded successfully!")

if __name__ == '__main__':
    seed()
