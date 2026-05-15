# Database Seed Data

The following data was injected into the SQLite database for testing purposes.

## Test Users
All normal users have the password: `password123`

| Username | Email |
| :--- | :--- |
| `reader1` | reader1@example.com |
| `reader2` | reader2@example.com |
| `reader3` | reader3@example.com |
| `reader4` | reader4@example.com |
| `reader5` | reader5@example.com |

*(Note: The system also has the `admin` user with password `adminpass123` created earlier).*

## Books Inventory

| Title | Author | ISBN | Total Copies | Current Available | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| The Great Gatsby | F. Scott Fitzgerald | 9780743273565 | 5 | **4** | 1 borrowed |
| To Kill a Mockingbird | Harper Lee | 9780060935467 | 3 | 3 | Available |
| 1984 | George Orwell | 9780451524935 | 4 | 4 | Available |
| Pride and Prejudice | Jane Austen | 9780141439518 | 2 | 2 | Available |
| The Catcher in the Rye | J.D. Salinger | 9780316769488 | 6 | 6 | Available |
| The Hobbit | J.R.R. Tolkien | 9780547928227 | 10 | 10 | Available |
| Fahrenheit 451 | Ray Bradbury | 9781451673319 | 4 | 4 | Available |
| Moby-Dick | Herman Melville | 9781503280786 | 1 | **0** | **OUT OF STOCK** |
| War and Peace | Leo Tolstoy | 9781400079988 | 2 | 2 | Available |
| Brave New World | Aldous Huxley | 9780060850524 | 5 | 5 | Available |

## Active Borrow Records (Test Cases)

1. **User `reader1` borrowed *Moby-Dick***
   - **Condition**: Borrowed normally.
   - **Test Purpose**: To test that `available_copies` drops to `0`. If you try to borrow this book again using any account, the API will correctly block the transaction and return a "No copies available" error.

2. **User `reader2` borrowed *The Great Gatsby***
   - **Condition**: Intentionally backdated.
   - **Test Purpose**: To test the Due Dates & Fines logic. The `due_date` was forced to be 6 days in the past. If you log in as `reader2` and attempt to return this book, the API will automatically calculate a fine of $6.00 and attach it to the `fine_amount` in the return record.
