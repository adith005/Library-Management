# 📚 Lumina Library API

A production-grade, transaction-safe REST API for managing a library system. Built with **Django** and **Django REST Framework**, this project demonstrates high-concurrency safe business logic, robust security, and cloud-native deployment patterns.

---

## 🚀 Live Documentation
- **Swagger UI**: `/api/docs/`
- **ReDoc**: `/api/redoc/`
- **API Base URL**: `/api/v1/`

---

## ✨ Key Features

### 🛡️ Security & Authentication
- **JWT Authentication**: Secure user sessions using `djangorestframework-simplejwt`.
- **Role-Based Access Control (RBAC)**: Distinct permissions for `Admins` (Inventory Management) and `Readers` (Borrowing/Browsing).
- **Throttling**: Built-in rate limiting to prevent API abuse.
- **Environment Safety**: Configuration management via `django-environ` to keep secrets secure.

### ⚡ Performance & Reliability
- **Transaction Safety**: Uses database-level locking (`select_for_update`) and atomic transactions to prevent race conditions during borrowing.
- **Smart Caching**: List-view caching with automatic invalidation on any write operation (Create/Update/Delete).
- **Soft Deletion**: Books are deactivated rather than physically deleted to preserve borrowing history integrity.

### 📖 Library Logic
- **Automated Fines**: Real-time fine calculation ($1.00/day) for overdue books.
- **Borrow Limits**: Configurable per-user maximum active borrows.
- **Advanced Search**: Search by Title, Author, or ISBN with pagination.

---

## 🛠️ Tech Stack
- **Backend**: Django 5.2, Django REST Framework
- **Database**: SQLite (Development) / PostgreSQL compatible (Production)
- **Server**: Gunicorn (WSGI)
- **Static Files**: WhiteNoise
- **Containerization**: Docker & Docker Compose
- **Documentation**: drf-spectacular (OpenAPI 3.0)

---

## 💻 Local Development

### 1. Setup Environment
```bash
# Clone the repository
git clone https://github.com/your-username/Library-Management.git
cd Library-Management

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration
Create a `.env` file in the root directory (use `.env.example` as a template):
```env
DEBUG=True
SECRET_KEY=your-local-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### 3. Initialize Database
```bash
python manage.py migrate
python manage.py createsuperuser  # Create an admin account
python seed_data.py               # Optional: Populate with test data
```

### 4. Run Backend Server
```bash
python manage.py runserver
```

### 5. Setup Frontend
```bash
cd frontend
npm install
npm run dev
```
The frontend will be available at `http://localhost:5173`. It is configured to proxy API requests to the backend at `http://localhost:8000`.

---

## 🚢 Production Deployment

This project is optimized for platforms like **Render**, **Railway**, or **DigitalOcean**.

### Render.com Deployment Steps:
1. **New Web Service**: Connect your GitHub repository.
2. **Environment Variables**:
   - `DEBUG`: `False`
   - `SECRET_KEY`: A long, random string.
   - `ALLOWED_HOSTS`: Your production domain (e.g., `my-library.onrender.com`).
   - `DATABASE_URL`: Your production database URI.
3. **Build Command**: `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput`
4. **Start Command**: `gunicorn library_system.wsgi:application`

---

## 🧪 Testing
Run the automated test suite to verify logic:
```bash
python manage.py test
```
*A PowerShell script `.\test_endpoints.ps1` is also available for integration testing.*

---

## 📄 License
This project is licensed under the MIT License.
