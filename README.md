# Mini Library Management API

A comprehensive REST API built with Django and Django REST Framework for managing a library system. This project includes robust JWT authentication, role-based permissions (admin vs normal users), full CRUD operations for books, and transaction-safe borrowing and returning logic.

## Features
- **JWT Authentication**: Secure user registration and login using JSON Web Tokens.
- **Role-Based Access Control**: Admins can manage books; normal users can only read and borrow.
- **Book Management**: Full CRUD operations for books with pagination and search functionality.
- **Transaction-Safe Borrowing**: Prevents race conditions and duplicate borrows using database-level locking (`select_for_update`) and atomic transactions.
- **Custom Admin Portal**: A highly customized Django admin interface for easy management of inventory and borrowing history.

---

## 🛠️ Prerequisites & Installation

1. **Clone or Download the Repository**
2. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   ```
3. **Activate the Virtual Environment**:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. **Install Dependencies**:
   ```bash
   pip install django djangorestframework djangorestframework-simplejwt
   ```

---

## ⚙️ Database Setup & Running the Server

1. **Apply Migrations** (Creates the SQLite database):
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
2. **Create an Admin Superuser**:
   ```bash
   python manage.py createsuperuser
   ```
   *(Follow the prompts to set a username, email, and password)*
3. **Run the Development Server**:
   ```bash
   python manage.py runserver
   ```
   The API will be available at `http://127.0.0.1:8000/api/v1/`. You can access the admin portal at `http://127.0.0.1:8000/admin/`.

---

## 🧪 Automated Testing
For convenience, a Windows PowerShell script is included to test the core logic automatically.
1. Make sure the server is running.
2. In a new PowerShell window, run:
   ```powershell
   .\test_endpoints.ps1
   ```
*(Note: You must have created the `admin` user with the password `adminpass123` for this specific script to work out-of-the-box, otherwise you can test manually using the endpoints below).*

---

## 📚 API Documentation

### 1. Authentication Endpoints

#### Register a New User
- **URL**: `/api/v1/register/`
- **Method**: `POST`
- **Auth Required**: No
- **Payload**:
  ```json
  {
    "username": "testuser",
    "password": "testpass123",
    "email": "test@example.com"
  }
  ```

#### Login (Obtain JWT Tokens)
- **URL**: `/api/v1/login/`
- **Method**: `POST`
- **Auth Required**: No
- **Payload**:
  ```json
  {
    "username": "testuser",
    "password": "testpass123"
  }
  ```
- **Response**: Returns an `access` token and a `refresh` token. 
*(Pass the `access` token in the `Authorization` header as `Bearer <token>` for all protected endpoints below).*

---

### 2. Book Management Endpoints

#### List & Search Books
- **URL**: `/api/v1/books/` (Supports `?search=title_or_author`)
- **Method**: `GET`
- **Auth Required**: Yes (Any authenticated user)

#### Create a Book
- **URL**: `/api/v1/books/`
- **Method**: `POST`
- **Auth Required**: Yes (Admin / `is_staff=True` only)
- **Payload**:
  ```json
  {
    "title": "Dune",
    "author": "Frank Herbert",
    "isbn": "9780441172719",
    "total_copies": 5,
    "available_copies": 5
  }
  ```

#### Update or Delete a Book
- **URL**: `/api/v1/books/<book_id>/`
- **Method**: `PUT`, `PATCH`, `DELETE`
- **Auth Required**: Yes (Admin only)

---

### 3. Borrowing & Returning Endpoints

#### Borrow a Book
- **URL**: `/api/v1/borrow/<book_id>/`
- **Method**: `POST`
- **Auth Required**: Yes (Any authenticated user)
- **Description**: Decrements available copies by 1. Fails if 0 copies are available or if the user already has an active, unreturned copy.

#### Return a Book
- **URL**: `/api/v1/return/<book_id>/`
- **Method**: `POST`
- **Auth Required**: Yes (Any authenticated user)
- **Description**: Marks the borrow record as returned, timestamps it, and increments available copies by 1.

#### View Borrowing History
- **URL**: `/api/v1/my-borrows/`
- **Method**: `GET`
- **Auth Required**: Yes (Any authenticated user)
- **Response**: Returns a list of all active and past borrowed books for the logged-in user.
