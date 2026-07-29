"""
SQLAlchemy models for the Workout Tracking Application.

This module defines three core models:
- Exercise: Represents individual exercises
- Workout: Represents individual workout sessions
- WorkoutExercise: Association table representing exercises assigned to workouts

Includes comprehensive validations and constraints to ensure data integrity.
"""

from datetime import datetime
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates
from extensions import db


VALID_CATEGORIES = {"Strength", "Cardio", "Mobility", "HIIT", "Yoga", "Powerlifting"}


class Exercise(db.Model):
    """
    Exercise model representing individual exercises.

    Attributes:
        id: Primary key
        name: Exercise name (unique, required)
        category: Exercise category (must be from VALID_CATEGORIES)
        equipment_needed: Boolean indicating if equipment is required
    """

    __tablename__ = "exercise"
    __table_args__ = (
        UniqueConstraint("name", name="uq_exercise_name"),
        CheckConstraint("name IS NOT NULL AND name != ''", name="ck_exercise_name_not_empty"),
        CheckConstraint("category IS NOT NULL", name="ck_exercise_category_not_null"),
        CheckConstraint(
            "equipment_needed IN (0, 1)", name="ck_exercise_equipment_boolean"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
        lazy="select",
    )
    workouts = db.relationship(
        "Workout",
        secondary="workout_exercise",
        back_populates="exercises",
        viewonly=True,
    )

    @validates("name")
    def validate_name(self, key, value):
        """
        Validate exercise name.

        Requirements:
        - Cannot be empty or None
        - Minimum 2 characters
        - Maximum 255 characters
        - Convert to title case

        Args:
            key: The attribute name (unused)
            value: The name value to validate

        Returns:
            str: Validated and formatted name

        Raises:
            ValueError: If name fails validation
        """
        if not value or not isinstance(value, str):
            raise ValueError("Exercise name is required and must be a string")

        value = value.strip()

        if len(value) < 2:
            raise ValueError("Exercise name must be at least 2 characters long")

        if len(value) > 255:
            raise ValueError("Exercise name cannot exceed 255 characters")

        return value.title()

    @validates("category")
    def validate_category(self, key, value):
        """
        Validate exercise category.

        Requirements:
        - Must be from VALID_CATEGORIES

        Args:
            key: The attribute name (unused)
            value: The category value to validate

        Returns:
            str: Validated category

        Raises:
            ValueError: If category is not valid
        """
        if value not in VALID_CATEGORIES:
            raise ValueError(
                f"Category must be one of: {', '.join(sorted(VALID_CATEGORIES))}"
            )

        return value

    @validates("equipment_needed")
    def validate_equipment_needed(self, key, value):
        """
        Validate equipment_needed is boolean.

        Args:
            key: The attribute name (unused)
            value: The value to validate

        Returns:
            bool: Validated boolean value

        Raises:
            ValueError: If value is not a boolean
        """
        if not isinstance(value, bool):
            raise ValueError("equipment_needed must be a boolean value")

        return value

    def to_dict(self):
        """
        Convert exercise to dictionary representation.

        Returns:
            dict: Dictionary representation of exercise
        """
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "equipment_needed": self.equipment_needed,
        }

    def __repr__(self):
        return f"<Exercise {self.id}: {self.name}>"


class Workout(db.Model):
    """
    Workout model representing individual workout sessions.

    Attributes:
        id: Primary key
        date: Date of the workout (required)
        duration_minutes: Total duration of workout in minutes (required, 5-600)
        notes: Optional notes about the workout (max 500 characters)
    """

    __tablename__ = "workout"
    __table_args__ = (
        CheckConstraint("date IS NOT NULL", name="ck_workout_date_not_null"),
        CheckConstraint("duration_minutes IS NOT NULL", name="ck_workout_duration_not_null"),
        CheckConstraint(
            "duration_minutes > 0", name="ck_workout_duration_positive"
        ),
        CheckConstraint(
            "duration_minutes >= 5 AND duration_minutes <= 600",
            name="ck_workout_duration_range",
        ),
        CheckConstraint(
            "notes IS NULL OR LENGTH(notes) <= 500", name="ck_workout_notes_max_length"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    # Relationships
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
        lazy="select",
    )
    exercises = db.relationship(
        "Exercise",
        secondary="workout_exercise",
        back_populates="workouts",
        viewonly=True,
    )

    @validates("date")
    def validate_date(self, key, value):
        """
        Validate workout date.

        Requirements:
        - Cannot be in the future
        - Must be a datetime object

        Args:
            key: The attribute name (unused)
            value: The date value to validate

        Returns:
            datetime: Validated date

        Raises:
            ValueError: If date is invalid
        """
        if not isinstance(value, datetime):
            raise ValueError("Date must be a datetime object")

        if value > datetime.utcnow():
            raise ValueError("Workout date cannot be in the future")

        return value

    @validates("duration_minutes")
    def validate_duration_minutes(self, key, value):
        """
        Validate workout duration.

        Requirements:
        - Must be between 5 and 600 minutes
        - Must be a positive integer

        Args:
            key: The attribute name (unused)
            value: The duration value to validate

        Returns:
            int: Validated duration

        Raises:
            ValueError: If duration is invalid
        """
        if not isinstance(value, int):
            raise ValueError("Duration must be an integer")

        if value < 5:
            raise ValueError("Workout duration must be at least 5 minutes")

        if value > 600:
            raise ValueError("Workout duration cannot exceed 600 minutes")

        return value

    @validates("notes")
    def validate_notes(self, key, value):
        """
        Validate workout notes.

        Requirements:
        - Cannot exceed 500 characters
        - Can be None

        Args:
            key: The attribute name (unused)
            value: The notes value to validate

        Returns:
            str or None: Validated notes

        Raises:
            ValueError: If notes are invalid
        """
        if value is None:
            return value

        if not isinstance(value, str):
            raise ValueError("Notes must be a string")

        if len(value) > 500:
            raise ValueError("Notes cannot exceed 500 characters")

        return value.strip() if value else None

    def to_dict(self, include_exercises=False):
        """
        Convert workout to dictionary representation.

        Args:
            include_exercises: Whether to include nested exercises

        Returns:
            dict: Dictionary representation of workout
        """
        workout_dict = {
            "id": self.id,
            "date": self.date.isoformat(),
            "duration_minutes": self.duration_minutes,
            "notes": self.notes,
        }

        if include_exercises:
            workout_dict["workout_exercises"] = [
                we.to_dict(include_exercise=True) for we in self.workout_exercises
            ]

        return workout_dict

    def __repr__(self):
        return f"<Workout {self.id}: {self.date.date()}>"


class WorkoutExercise(db.Model):
    """
    Association table representing exercises assigned to workouts.

    This is a proper many-to-many relationship table that stores additional
    metadata about how an exercise was performed in a specific workout.

    Attributes:
        id: Primary key
        workout_id: Foreign key to Workout (required, cascades)
        exercise_id: Foreign key to Exercise (required, cascades)
        reps: Number of repetitions performed
        sets: Number of sets performed
        duration_seconds: Total duration of the exercise in seconds
    """

    __tablename__ = "workout_exercise"
    __table_args__ = (
        CheckConstraint(
            "workout_id IS NOT NULL", name="ck_workout_exercise_workout_id_not_null"
        ),
        CheckConstraint(
            "exercise_id IS NOT NULL", name="ck_workout_exercise_exercise_id_not_null"
        ),
        CheckConstraint("reps IS NULL OR reps >= 0", name="ck_workout_exercise_reps_non_negative"),
        CheckConstraint(
            "sets IS NULL OR (sets >= 1 AND sets <= 20)",
            name="ck_workout_exercise_sets_range",
        ),
        CheckConstraint(
            "duration_seconds IS NULL OR (duration_seconds >= 0 AND duration_seconds <= 7200)",
            name="ck_workout_exercise_duration_range",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer, db.ForeignKey("workout.id", ondelete="CASCADE"), nullable=False
    )
    exercise_id = db.Column(
        db.Integer, db.ForeignKey("exercise.id", ondelete="CASCADE"), nullable=False
    )
    reps = db.Column(db.Integer, nullable=True)
    sets = db.Column(db.Integer, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)

    # Relationships
    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    @validates("reps")
    def validate_reps(self, key, value):
        """
        Validate reps value.

        Requirements:
        - Must be non-negative if provided
        - Can be None

        Args:
            key: The attribute name (unused)
            value: The reps value to validate

        Returns:
            int or None: Validated reps

        Raises:
            ValueError: If reps is invalid
        """
        if value is None:
            return value

        if not isinstance(value, int):
            raise ValueError("Reps must be an integer")

        if value < 0:
            raise ValueError("Reps cannot be negative")

        return value

    @validates("sets")
    def validate_sets(self, key, value):
        """
        Validate sets value.

        Requirements:
        - Must be between 1 and 20 if provided
        - Can be None

        Args:
            key: The attribute name (unused)
            value: The sets value to validate

        Returns:
            int or None: Validated sets

        Raises:
            ValueError: If sets is invalid
        """
        if value is None:
            return value

        if not isinstance(value, int):
            raise ValueError("Sets must be an integer")

        if value < 1 or value > 20:
            raise ValueError("Sets must be between 1 and 20")

        return value

    @validates("duration_seconds")
    def validate_duration_seconds(self, key, value):
        """
        Validate duration_seconds value.

        Requirements:
        - Must be non-negative if provided
        - Cannot exceed 7200 seconds (2 hours)
        - Can be None

        Args:
            key: The attribute name (unused)
            value: The duration_seconds value to validate

        Returns:
            int or None: Validated duration_seconds

        Raises:
            ValueError: If duration_seconds is invalid
        """
        if value is None:
            return value

        if not isinstance(value, int):
            raise ValueError("Duration seconds must be an integer")

        if value < 0:
            raise ValueError("Duration seconds cannot be negative")

        if value > 7200:
            raise ValueError("Duration seconds cannot exceed 7200 seconds (2 hours)")

        return value

    def to_dict(self, include_exercise=False):
        """
        Convert workout exercise to dictionary representation.

        Args:
            include_exercise: Whether to include nested exercise details

        Returns:
            dict: Dictionary representation of workout exercise
        """
        we_dict = {
            "id": self.id,
            "workout_id": self.workout_id,
            "exercise_id": self.exercise_id,
            "reps": self.reps,
            "sets": self.sets,
            "duration_seconds": self.duration_seconds,
        }

        if include_exercise:
            we_dict["exercise"] = self.exercise.to_dict()

        return we_dict

    def __repr__(self):
        return f"<WorkoutExercise {self.id}: Workout {self.workout_id} - Exercise {self.exercise_id}>"
