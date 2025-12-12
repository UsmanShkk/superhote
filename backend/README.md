# Airbnb Chatbot - Backend

Django REST API backend for the Airbnb Chatbot application.

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Virtual environment support

## Setup Instructions

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment (if not already created)

**Windows:**
```bash
python -m venv venv
```

**Linux/Mac:**
```bash
python3 -m venv venv
```

### 3. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Environment Variables

Create a `.env` file in the `backend` directory with the following variables:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
OPENAI_API_KEY=your-openai-api-key
Qdrant_URL=your-qdrant-url
Qdrant_API_KEY=your-qdrant-api-key
```

### 6. Database Setup

Run migrations to set up the database:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create Superuser (Optional)

Create an admin user to access Django admin panel:

```bash
python manage.py createsuperuser
```

### 8. Run Development Server

```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

## API Endpoints

- Admin API: `/api/admin/`
- Chatbot API: `/api/chatbot/`
- Django Admin: `/admin/`

## Project Structure

```
backend/
├── admin_data/          # Main app with models, views, serializers
├── airbnb_chatbot/      # Django project settings
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
└── venv/               # Virtual environment (not in git)
```

## Common Commands

- **Run migrations:** `python manage.py migrate`
- **Create migrations:** `python manage.py makemigrations`
- **Start server:** `python manage.py runserver`
- **Django shell:** `python manage.py shell`
- **Collect static files:** `python manage.py collectstatic`

## Troubleshooting

- If you get import errors, make sure the virtual environment is activated
- If migrations fail, try deleting `db.sqlite3` and running migrations again
- Make sure all environment variables are set in `.env` file

