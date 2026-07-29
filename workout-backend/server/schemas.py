"""
Marshmallow schemas for request/response serialization and validation.

This module defines schemas for all models with comprehensive validation rules
to ensure data integrity before database operations.
"""

from datetime import datetime
from marshmallow import Schema, fields, validate, validates, validates_schema, ValidationError
from models import VALID_CATEGORIES


class ExerciseSchema(Schema):
    """
    Schema for Exercise serialization and validation.

    Fields:
        id: Exercise ID (read-only)
        name: Exercise name (required, 2-255 characters)
        category: Exercise category (required, must be predefined)
        equipment_needed: Boolean indicating equipment requirement
    """

    id = fields.Int(dump_only=True)
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=255),
    )
    category = fields.Str(
        required=True,
        validate=validate.OneOf(sorted(VALID_CATEGORIES)),
    )
    equipment_needed = fields.Bool(required=True)

    @validates("name")
    def validate_name_not_blank(self, value):
        """
        Validate that name is not blank or whitespace-only.

        Args:
            value: The name value to validate

        Raises:
            ValidationError: If name is blank
        """
        if isinstance(value, str) and not value.strip():
            raise ValidationError("Exercise name cannot be blank")

    @validates("category")
    def validate_category_value(self, value):
        """
        Validate that category is one of the predefined categories.

        Args:
            value: The category value to validate

        Raises:
            ValidationError: If category is invalid
        """
        if value not in VALID_CATEGORIES:
            valid_cats = ", ".join(sorted(VALID_CATEGORIES))
            raise ValidationError(f"Category must be one of: {valid_cats}")

    @validates("equipment_needed")
    def validate_equipment_is_boolean(self, value):
        """
        Validate that equipment_needed is a boolean.

        Args:
            value: The value to validate

        Raises:
            ValidationError: If value is not a boolean
        """
        if not isinstance(value, bool):
            raise ValidationError("equipment_needed must be a boolean (true or false)")


class WorkoutSchema(Schema):
    """
    Schema for Workout serialization and validation.

    Fields:
        id: Workout ID (read-only)
        date: Workout date in ISO format (required, cannot be future)
        duration_minutes: Duration in minutes (required, 5-600)
        notes: Optional notes (max 500 characters)
        workout_exercises: Nested WorkoutExercise objects (read-only)
    """

    id = fields.Int(dump_only=True)
    date = fields.DateTime(
        required=True,
        format="iso",
    )
    duration_minutes = fields.Int(
        required=True,
        validate=validate.Range(min=5, max=600),
    )
    notes = fields.Str(
        required=False,
        allow_none=True,
        validate=validate.Length(max=500),
    )
    workout_exercises = fields.Nested(
        "WorkoutExerciseSchema",
        many=True,
        dump_only=True,
    )

    @validates("date")
    def validate_date_not_future(self, value):
        """
        Validate that workout date is not in the future.

        Args:
            value: The date value to validate

        Raises:
            ValidationError: If date is in the future
        """
        if value > datetime.utcnow():
            raise ValidationError("Workout date cannot be in the future")

    @validates("duration_minutes")
    def validate_duration_range(self, value):
        """
        Validate that duration is within acceptable range.

        Args:
            value: The duration value to validate

        Raises:
            ValidationError: If duration is outside range
        """
        if value is not None:
            if value < 5:
                raise ValidationError("Workout duration must be at least 5 minutes")
            if value > 600:
                raise ValidationError("Workout duration cannot exceed 600 minutes")

    @validates("notes")
    def validate_notes_not_blank(self, value):
        """
        Validate that notes are not blank if provided.

        Args:
            value: The notes value to validate

        Raises:
            ValidationError: If notes are blank
        """
        if isinstance(value, str) and not value.strip():
            raise ValidationError("Notes cannot be blank")

    class Meta:
        """Marshmallow meta configuration."""

        unknown = "RAISE"


class WorkoutExerciseSchema(Schema):
    """
    Schema for WorkoutExercise serialization and validation.

    Fields:
        id: WorkoutExercise ID (read-only)
        workout_id: Workout ID (read-only)
        exercise_id: Exercise ID (read-only)
        reps: Number of repetitions (optional)
        sets: Number of sets (optional, 1-20)
        duration_seconds: Duration in seconds (optional, max 7200)
        exercise: Nested Exercise object (read-only)
    """

    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(
        required=False,
        allow_none=True,
        validate=validate.Range(min=0),
    )
    sets = fields.Int(
        required=False,
        allow_none=True,
        validate=validate.Range(min=1, max=20),
    )
    duration_seconds = fields.Int(
        required=False,
        allow_none=True,
        validate=validate.Range(min=0, max=7200),
    )
    exercise = fields.Nested(
        ExerciseSchema,
        dump_only=True,
    )

    @validates("reps")
    def validate_reps_not_negative(self, value):
        """
        Validate that reps are non-negative if provided.

        Args:
            value: The reps value to validate

        Raises:
            ValidationError: If reps are negative
        """
        if value is not None and value < 0:
            raise ValidationError("Reps cannot be negative")

    @validates("sets")
    def validate_sets_range(self, value):
        """
        Validate that sets are within acceptable range if provided.

        Args:
            value: The sets value to validate

        Raises:
            ValidationError: If sets are outside range
        """
        if value is not None:
            if value < 1:
                raise ValidationError("Sets must be at least 1")
            if value > 20:
                raise ValidationError("Sets cannot exceed 20")

    @validates("duration_seconds")
    def validate_duration_seconds_range(self, value):
        """
        Validate that duration_seconds are within acceptable range if provided.

        Args:
            value: The duration_seconds value to validate

        Raises:
            ValidationError: If duration_seconds are outside range
        """
        if value is not None:
            if value < 0:
                raise ValidationError("Duration seconds cannot be negative")
            if value > 7200:
                raise ValidationError("Duration seconds cannot exceed 7200 (2 hours)")

    @validates_schema
    def validate_at_least_one_metric(self, data, **kwargs):
        """
        Validate that at least one performance metric is provided.

        Requirements:
        - At least one of reps or duration_seconds must be provided

        Args:
            data: The schema data to validate
            **kwargs: Additional validation context

        Raises:
            ValidationError: If no metrics are provided
        """
        reps = data.get("reps")
        duration_seconds = data.get("duration_seconds")

        if reps is None and duration_seconds is None:
            raise ValidationError(
                {
                    "validation": [
                        "At least one of 'reps' or 'duration_seconds' must be provided"
                    ]
                }
            )

    class Meta:
        """Marshmallow meta configuration."""

        unknown = "RAISE"
