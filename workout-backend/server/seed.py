"""
Database seeding script for initial data population.

This script safely seeds the database with realistic workout and exercise data.
It is idempotent - running it multiple times will not create duplicates.
"""

from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from extensions import db
from models import Exercise, Workout, WorkoutExercise


def seed_database():
    """
    Seed the database with initial data.

    This function:
    1. Creates the Flask app context
    2. Safely deletes existing records
    3. Creates 10 exercises
    4. Creates 10 workouts
    5. Creates 20 workout_exercise relationships
    6. Commits all changes to database

    The function is idempotent and can be run multiple times safely.
    """
    app = create_app("development")

    with app.app_context():
        print("Starting database seeding...")

        # Clear existing data (idempotent)
        print("Clearing existing data...")
        db.session.query(WorkoutExercise).delete()
        db.session.query(Workout).delete()
        db.session.query(Exercise).delete()
        db.session.commit()
        print("✓ Existing data cleared")

        # Create exercises
        exercises_data = [
            {
                "name": "Bench Press",
                "category": "Strength",
                "equipment_needed": True,
            },
            {
                "name": "Squats",
                "category": "Strength",
                "equipment_needed": True,
            },
            {
                "name": "Deadlifts",
                "category": "Powerlifting",
                "equipment_needed": True,
            },
            {
                "name": "Running",
                "category": "Cardio",
                "equipment_needed": False,
            },
            {
                "name": "Cycling",
                "category": "Cardio",
                "equipment_needed": True,
            },
            {
                "name": "Yoga Flow",
                "category": "Yoga",
                "equipment_needed": False,
            },
            {
                "name": "High Intensity Interval Training",
                "category": "HIIT",
                "equipment_needed": False,
            },
            {
                "name": "Shoulder Press",
                "category": "Strength",
                "equipment_needed": True,
            },
            {
                "name": "Hamstring Stretch",
                "category": "Mobility",
                "equipment_needed": False,
            },
            {
                "name": "Burpees",
                "category": "HIIT",
                "equipment_needed": False,
            },
        ]

        exercises = []
        print("\nCreating exercises...")
        for ex_data in exercises_data:
            exercise = Exercise(
                name=ex_data["name"],
                category=ex_data["category"],
                equipment_needed=ex_data["equipment_needed"],
            )
            db.session.add(exercise)
            exercises.append(exercise)

        db.session.commit()
        print(f"✓ Created {len(exercises)} exercises")

        # Create workouts
        workouts_data = []
        base_date = datetime.utcnow() - timedelta(days=30)

        for i in range(10):
            workout_date = base_date + timedelta(days=i * 3)
            workouts_data.append(
                {
                    "date": workout_date,
                    "duration_minutes": 45 + (i * 5),
                    "notes": f"Workout session {i + 1} - Morning training",
                }
            )

        workouts = []
        print("\nCreating workouts...")
        for wo_data in workouts_data:
            workout = Workout(
                date=wo_data["date"],
                duration_minutes=wo_data["duration_minutes"],
                notes=wo_data["notes"],
            )
            db.session.add(workout)
            workouts.append(workout)

        db.session.commit()
        print(f"✓ Created {len(workouts)} workouts")

        # Create workout_exercises relationships
        print("\nAssigning exercises to workouts...")
        workout_exercises_data = [
            # Workout 1 (index 0) - 2 exercises
            {
                "workout_idx": 0,
                "exercise_idx": 0,
                "reps": 10,
                "sets": 4,
                "duration_seconds": None,
            },
            {
                "workout_idx": 0,
                "exercise_idx": 1,
                "reps": 12,
                "sets": 3,
                "duration_seconds": None,
            },
            # Workout 2 (index 1) - 2 exercises
            {
                "workout_idx": 1,
                "exercise_idx": 3,
                "reps": None,
                "sets": None,
                "duration_seconds": 2400,
            },
            {
                "workout_idx": 1,
                "exercise_idx": 4,
                "reps": None,
                "sets": None,
                "duration_seconds": 1800,
            },
            # Workout 3 (index 2) - 2 exercises
            {
                "workout_idx": 2,
                "exercise_idx": 2,
                "reps": 8,
                "sets": 5,
                "duration_seconds": None,
            },
            {
                "workout_idx": 2,
                "exercise_idx": 5,
                "reps": None,
                "sets": None,
                "duration_seconds": 1800,
            },
            # Workout 4 (index 3) - 2 exercises
            {
                "workout_idx": 3,
                "exercise_idx": 6,
                "reps": None,
                "sets": None,
                "duration_seconds": 1500,
            },
            {
                "workout_idx": 3,
                "exercise_idx": 9,
                "reps": 20,
                "sets": 3,
                "duration_seconds": None,
            },
            # Workout 5 (index 4) - 2 exercises
            {
                "workout_idx": 4,
                "exercise_idx": 7,
                "reps": 12,
                "sets": 3,
                "duration_seconds": None,
            },
            {
                "workout_idx": 4,
                "exercise_idx": 0,
                "reps": 8,
                "sets": 4,
                "duration_seconds": None,
            },
            # Workout 6 (index 5) - 2 exercises
            {
                "workout_idx": 5,
                "exercise_idx": 5,
                "reps": None,
                "sets": None,
                "duration_seconds": 2700,
            },
            {
                "workout_idx": 5,
                "exercise_idx": 8,
                "reps": None,
                "sets": None,
                "duration_seconds": 900,
            },
            # Workout 7 (index 6) - 2 exercises
            {
                "workout_idx": 6,
                "exercise_idx": 3,
                "reps": None,
                "sets": None,
                "duration_seconds": 1800,
            },
            {
                "workout_idx": 6,
                "exercise_idx": 6,
                "reps": None,
                "sets": None,
                "duration_seconds": 1200,
            },
            # Workout 8 (index 7) - 2 exercises
            {
                "workout_idx": 7,
                "exercise_idx": 1,
                "reps": 15,
                "sets": 3,
                "duration_seconds": None,
            },
            {
                "workout_idx": 7,
                "exercise_idx": 2,
                "reps": 6,
                "sets": 5,
                "duration_seconds": None,
            },
            # Workout 9 (index 8) - 2 exercises
            {
                "workout_idx": 8,
                "exercise_idx": 4,
                "reps": None,
                "sets": None,
                "duration_seconds": 2700,
            },
            {
                "workout_idx": 8,
                "exercise_idx": 7,
                "reps": 10,
                "sets": 4,
                "duration_seconds": None,
            },
            # Workout 10 (index 9) - 2 exercises
            {
                "workout_idx": 9,
                "exercise_idx": 9,
                "reps": 30,
                "sets": 3,
                "duration_seconds": None,
            },
            {
                "workout_idx": 9,
                "exercise_idx": 6,
                "reps": None,
                "sets": None,
                "duration_seconds": 1500,
            },
        ]

        workout_exercises = []
        for we_data in workout_exercises_data:
            workout_exercise = WorkoutExercise(
                workout_id=workouts[we_data["workout_idx"]].id,
                exercise_id=exercises[we_data["exercise_idx"]].id,
                reps=we_data.get("reps"),
                sets=we_data.get("sets"),
                duration_seconds=we_data.get("duration_seconds"),
            )
            db.session.add(workout_exercise)
            workout_exercises.append(workout_exercise)

        db.session.commit()
        print(f"✓ Created {len(workout_exercises)} workout_exercise relationships")

        print("\n" + "=" * 50)
        print("Database seeding completed successfully!")
        print("=" * 50)
        print(f"\nSummary:")
        print(f"  - {len(exercises)} Exercises created")
        print(f"  - {len(workouts)} Workouts created")
        print(f"  - {len(workout_exercises)} Workout-Exercise assignments created")
        print("\nThe database is now ready for use.")


if __name__ == "__main__":
    seed_database()
