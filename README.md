# 📚 Production-Ready Library Management API

A robust, secure, and highly optimized REST API built with **Django** and **Django REST Framework (DRF)**. This system manages a library's inventory, user authentication, and borrowing transactions with built-in protection against race conditions and automated fine calculations.

---

## 🌟 Key Features

### 🔐 Security & Authentication
- **JWT Authentication**: Secure user registration and login using JSON Web Tokens (SimpleJWT).
- **Role-Based Access Control (RBAC)**: 
  - **Admins**: Full CRUD access to the book inventory.
  - **Users**: Browse books, borrow, return, and view personal history.
- **Rate Limiting**: Protects endpoints from abuse (10 req/day for anon, 100 req/day for users).

### 📖 Library Management
- **Transaction-Safe Borrowing**: Uses database-level locking (`select_for_update`) and atomic transactions to prevent over-borrowing and race conditions.
- **Automated Fines**: Automatically calculates a **$1.00/day fine** if a book is returned after its 14-day due date.
- **Soft Deletion**: Books are marked `is_active=False` rather than being deleted, preserving historical borrowing records.
- **Advanced Search & Filter**: Search by title/author and filter by availability or specific authors.
- **Performance Caching**: Book listings are cached to ensure high performance under load.

### 🛠️ Developer Experience
- **Interactive Documentation**: Full OpenAPI/Swagger UI and ReDoc integration.
- **Automated Testing**: Comprehensive unit tests and a PowerShell automation script for end-to-end verification.
- **Structured Logging**: All critical actions and errors are logged to `logs/library.log`.

---

## ⚙️ Quick Start Guide

### Option 1: Local Setup (Recommended)

1. **Clone the Repository**
2. **Create & Activate Virtual Environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   source venv/bin/activate # Mac/Linux
   ```
3. **Install Dependencies**:
   *Note: If `pip` throws a "Fatal error in launcher", use `python -m pip` instead.*
   ```bash
   python -m pip install -r requirements.txt
   ```
4. **Initialize Database**:
   ```bash
   python manage.py migrate
   ```
5. **Create Admin User**:
   ```bash
   python manage.py createsuperuser
   ```
   *(Username: `admin`, Password: `adminpass123` is recommended for the test script).*
6. **Seed Data (Optional)**:
   ```bash
   python seed_data.py
   ```
7. **Run Server**:
   ```bash
   python manage.py runserver
   ```
   API Root: `http://127.0.0.1:8000/api/v1/`

---

### Option 2: Docker Setup
If you have Docker installed, simply run:
```bash
docker-compose up --build
```
The application will be available at `http://127.0.0.1:8000`.

---

## 🧪 Testing the API

### Interactive Docs (Swagger)
The easiest way to test the API is through the Swagger UI:
👉 [http://127.0.0.1:8000/api/docs/](http://127.0.0.1:8000/api/docs/)

### Automated Testing (Windows)
While the server is running, open a new terminal and execute:
```powershell
.\test_endpoints.ps1
```
This script handles the full flow: Registration -> Login -> Create Book -> Borrow -> Return.

---

## 🚀 API Endpoints Summary

| Category | Endpoint | Method | Description |
| :--- | :--- | :--- | :--- |
| **Auth** | `/api/v1/register/` | `POST` | Create a new user account |
| **Auth** | `/api/v1/login/` | `POST` | Get Access/Refresh JWT tokens |
| **Books** | `/api/v1/books/` | `GET` | List/Search books (Cached) |
| **Books** | `/api/v1/books/` | `POST` | Create a book (Admin Only) |
| **Action** | `/api/v1/borrow/<id>/` | `POST` | Borrow a book (Atomic) |
| **Action** | `/api/v1/return/<id>/` | `POST` | Return a book (Fine calc) |
| **History** | `/api/v1/my-borrows/` | `GET` | View your borrowing history |

---

## 📁 Project Evolution
This project was developed in stages, moving from a basic prototype to a production-grade system. Key updates included:
- **Update 1-3**: Core Auth and Model setup.
- **Update 4-6**: CRUD operations and Admin Portal customization.
- **Update 8**: Implementation of production features (Docker, Fines, Throttling, Caching, and Versioning).

---
*Developed with Django 5.2 & DRF 3.17*
