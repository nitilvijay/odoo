# Diverge

**Constraint-Aware, Budget-First Travel Planning Application**

Diverge is a comprehensive travel planning platform that goes beyond simple itinerary building. It enforces logical constraints (time overlaps, daily limits), provides real-time budget tracking, and enables social collaboration through trip forking and sharing.

## features

### Core Logic
- **Constraint Engine**: Automatically checks for overlapping activities and daily duration validity (max 16 hours/day).
- **Budget Aggregation**: Tracks actual vs. estimated costs in real-time.
- **Trip Copying**: "Fork" a trip to keep attribution or "Copy" for a clean template.

### Frontend (Flutter)
- **Cross-Platform**: Built with Flutter 3.x (Linux validified).
- **Premium UI**: Material 3 design with Deep Purple/Teal theme.
- **Interactive**: Support for Calendar views, Maps (OpenStreetMap), and Budget visualization.
- **Social**: Community feed to view and fork popular trips.

### Backend (Django)
- **Robust API**: Django REST Framework with JWT Authentication.
- **Scalable**: PostgreSQL database (Dockerized).
- **Analytics**: Admin dashboard for tracking system usage and trends.

## Tech Stack

- **Frontend**: Flutter, Provider, Http, Fluter Map, Table Calendar.
- **Backend**: Python, Django, Django REST Framework, SimpleJWT.
- **Database**: PostgreSQL.
- **DevOps**: Docker, Docker Compose.

## Setup Instructions

### Prerequisites
- Docker & Docker Compose
- Flutter SDK (>=3.0.0)

### 1. Backend Setup

The backend and database run in Docker containers.

```bash
cd backend
# Build and start services
docker-compose up --build -d
```
*Alternatively, for local dev without Docker:*
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### 2. Frontend Setup

Run the Flutter application (Desktop or Mobile).

```bash
cd frontend
flutter pub get
flutter run -d linux  # or chrome, android, etc.
```

### 3. Usage

1. **Register** a new account in the app.
2. **Create a Trip** via the Dashboard.
3. **Add Activities** (Currently via Django Admin or shell, UI allows Trip creation).
4. **Visualize** using the Maps and Calendar tabs.
5. **Collaborate** by adding other users using the "Add Collaborator" button.

## Directory Structure

```
diverge/
├── backend/                # Django Project
│   ├── apps/
│   │   ├── analytics/      # Admin Stats
│   │   ├── locations/      # Cities, Activities
│   │   ├── trips/          # Logic: Constraints, Models
│   │   └── users/          # Custom User Model
│   ├── diverge_core/       # Settings & URLs
│   └── Dockerfile
├── frontend/               # Flutter Project
│   ├── lib/
│   │   ├── models/
│   │   ├── providers/
│   │   ├── screens/
│   │   ├── services/
│   │   └── widgets/
│   └── pubspec.yaml
├── docs/                   # Documentation
└── docker-compose.yml
```
