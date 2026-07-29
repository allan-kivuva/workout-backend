# Workout Tracking Backend

A simple Flask API for tracking workouts and exercises.

## What does it do?

- Create, view, and delete workouts
- Create, view, and delete exercises
- Assign exercises to workouts
- Track reps, sets, and duration

## Technologies Used

- Flask (web framework)
- SQLAlchemy (database)
- SQLite (database storage)
- Marshmallow (validation)
- Python 3.8+

## Project Structure

```
workout-backend/
│
├── Pipfile                          # Python dependencies
├── README.md                         # This file
├── .gitignore                        # Git ignore rules
│
└── server/
    ├── app.py                        # Flask app factory and route definitions
    ├── models.py                     # SQLAlchemy models (Exercise, Workout, WorkoutExercise)
    ├── schemas.py                    # Marshmallow schemas for validation
    ├── seed.py                       # Database seeding script
    ├── config.py                     # Configuration management
    ├── extensions.py                 # Flask extensions initialization
    │
    ├── migrations/                   # Flask-Migrate database migrations
    │
    └── instance/                     # Instance folder (database files, not in git)
        └── workout.db                # SQLite database file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- Pipenv package manager

### Setup Steps

1. **Navigate to project directory**
   ```bash
   cd workout-backend
   ```

2. **Install dependencies using Pipenv**
   ```bash
   pipenv install
   ```

3. **Activate the virtual environment**
   ```bash
   pipenv shell
   ```

4. **Initialize the database**
   ```bash
   cd server
   flask db upgrade
   ```

5. **Seed the database with initial data**
   ```bash
   python seed.py
   ```

6. **Run the development server**
   ```bash
   python app.py
   ```

   The API will be available at `http://localhost:5000`

### Alternative: Using requirements.txt

```bash
pip install -r requirements.txt
```

## Running the Application

### Development Mode

```bash
cd server
python app.py
```

The server will run on `http://localhost:5000` with auto-reloading enabled.

### Production Mode

```bash
cd server
export FLASK_ENV=production
export DATABASE_URL=your_database_url
gunicorn app:app
```

## Database Migrations

### Creating Migrations

After modifying models, create a migration:

```bash
cd server
flask db migrate -m "Description of changes"
```

### Applying Migrations

```bash
cd server
flask db upgrade
```

### Reverting Migrations

```bash
cd server
flask db downgrade
```

## Database Seeding

### Seed Initial Data

Run the professional seed script:

```bash
cd server
python seed.py
```

This creates:
- 10 exercises (various categories: Strength, Cardio, Mobility, HIIT, Yoga, Powerlifting)
- 10 workouts (30-day history with varying durations)
- 20 workout-exercise relationships with performance metrics

The seed script is idempotent - running it multiple times will not create duplicates.

### Reset Database

To clear all data and reseed:

```bash
cd server
python seed.py
```

## REST API Endpoints

### Exercise Endpoints

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|------------|
| GET | `/exercises` | Get all exercises | 200 |
| GET | `/exercises/<id>` | Get exercise by ID | 200/404 |
| POST | `/exercises` | Create new exercise | 201/400 |
| DELETE | `/exercises/<id>` | Delete exercise | 200/404 |

### Workout Endpoints

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|------------|
| GET | `/workouts` | Get all workouts | 200 |
| GET | `/workouts/<id>` | Get workout by ID with exercises | 200/404 |
| POST | `/workouts` | Create new workout | 201/400 |
| DELETE | `/workouts/<id>` | Delete workout | 200/404 |

### Workout-Exercise Endpoints

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|------------|
| GET | `/workouts/<workout_id>/exercises` | Get exercises in workout | 200/404 |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Assign exercise to workout | 201/400/404 |
| DELETE | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Remove exercise from workout | 200/404 |

### Health Check

| Method | Endpoint | Description | Status Code |
|--------|----------|-------------|------------|
| GET | `/health` | API health status | 200 |

## Database Constraints

The application implements 7+ table constraints ensuring data integrity:

### Exercise Table Constraints
- `uq_exercise_name`: Exercise names are unique
- `ck_exercise_name_not_empty`: Exercise name cannot be empty
- `ck_exercise_category_not_null`: Category must be specified
- `ck_exercise_equipment_boolean`: Equipment field must be boolean

### Workout Table Constraints
- `ck_workout_date_not_null`: Date must be specified
- `ck_workout_duration_not_null`: Duration must be specified
- `ck_workout_duration_positive`: Duration must be positive
- `ck_workout_duration_range`: Duration must be 5-600 minutes
- `ck_workout_notes_max_length`: Notes limited to 500 characters

### WorkoutExercise Table Constraints
- `ck_workout_exercise_workout_id_not_null`: Workout ID required
- `ck_workout_exercise_exercise_id_not_null`: Exercise ID required
- `ck_workout_exercise_reps_non_negative`: Reps cannot be negative
- `ck_workout_exercise_sets_range`: Sets must be 1-20
- `ck_workout_exercise_duration_range`: Duration must be 0-7200 seconds

## Model Validations

The application implements 8+ model-level validations:

### Exercise Validations
1. **Name**: 2-255 characters, title case, not empty
2. **Category**: Must be one of (Strength, Cardio, Mobility, HIIT, Yoga, Powerlifting)
3. **Equipment Needed**: Must be boolean

### Workout Validations
4. **Date**: Cannot be in the future
5. **Duration Minutes**: Must be 5-600 minutes
6. **Notes**: Maximum 500 characters, cannot be blank

### WorkoutExercise Validations
7. **Reps**: Non-negative integer if provided
8. **Sets**: 1-20 range if provided
9. **Duration Seconds**: 0-7200 range if provided

