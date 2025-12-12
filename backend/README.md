# Airbnb Chatbot - Backend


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



### . Database Setup

Run migrations to set up the database:

```bash
python manage.py makemigrations
python manage.py migrate
```




###  Run Development Server

```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

## API Endpoints

### Admin API (`/api/admin/`)

- **GET** `/api/admin/properties/` - List all properties
- **POST** `/api/admin/properties/create/` - Create new property
- **GET** `/api/admin/properties/{id}/` - Get specific property
- **PUT/PATCH** `/api/admin/properties/{id}/update/` - Update property
- **DELETE** `/api/admin/properties/{id}/delete/` - Delete property

- **POST** `/api/admin/knowledge/{property_id}/update/` - Update property knowledge
- **GET** `/api/admin/knowledge/{property_id}/` - Get property knowledge
- **POST** `/api/admin/knowledge/upload-json/` - Upload knowledge via JSON
- **GET** `/api/admin/knowledge/export/` - Export all knowledge as JSON


## Project Structure

```
backend/
├── admin_data/              # Main Django app
│   ├── models.py           # Property and PropertyKnowledge models
│   ├── views.py            # Admin API views
│   ├── chatbot_views.py    # Chatbot API views
│   ├── serializers.py      # DRF serializers
│   ├── qdrant_service.py   # Qdrant vector database service
│   ├── urls.py             # Admin URL routing
│   ├── chatbot_urls.py     # Chatbot URL routing
│   └── migrations/         # Database migrations
├── airbnb_chatbot/         # Django project settings
│   ├── settings.py         # Django configuration
│   ├── urls.py             # Root URL configuration
│   ├── wsgi.py             # WSGI configuration
│   └── asgi.py             # ASGI configuration
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not in git)
└── venv/                   # Virtual environment (not in git)
```

