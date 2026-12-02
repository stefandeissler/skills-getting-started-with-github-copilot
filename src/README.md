# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- See current participants in each activity card, updated after signup or unregistration
- Sign up for activities
- Unregister participants using the delete icon next to their email

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   python app.py
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## Testing

From the repository root, install the dependencies and run the backend tests:

```bash
python -m pip install -r requirements.txt
python -m pytest
```

Tests live in `tests/` and use pytest with FastAPI's `TestClient`; no running
server is required. Each test receives isolated in-memory activity data so
signups and unregistrations do not affect other tests or the application's data.

Follow Arrange-Act-Assert (AAA) when adding tests: prepare inputs and initial
state, make the request being tested, then check the response and resulting
state. Label these phases with `# Arrange`, `# Act`, and `# Assert` comments,
and separate them with blank lines.

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity                                             |
| DELETE | `/activities/{activity_name}/participants?email=student@mergington.edu` | Unregister a participant (404 if the activity or registration does not exist) |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
