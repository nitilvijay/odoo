# API Reference

Base URL: `http://localhost:8000/api/`

## Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register/` | Register a new user |
| POST | `/auth/token/` | Login (Get Access/Refresh Token) |
| POST | `/auth/token/refresh/` | Refresh Access Token |
| GET | `/auth/profile/` | Get current user details |

## Trips

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/trips/` | List all trips (My trips + Collab + Public) |
| POST | `/trips/` | Create a new trip |
| GET | `/trips/{id}/` | Get trip details |
| POST | `/trips/{id}/validate/` | Run constraint validation logic |
| POST | `/trips/{id}/fork/` | Fork a trip (maintains parent link) |
| POST | `/trips/{id}/copy/` | Copy a trip (clean copy) |
| POST | `/trips/{id}/add-collaborator/` | Add a user as collaborator |

## Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analytics/trip-stats/` | System-wide stats (Admin only) |
| GET | `/analytics/popular-cities/` | Top 5 cities (Admin only) |

## Locations

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/locations/cities/` | List supported cities |
| GET | `/locations/activities/` | List activities |
