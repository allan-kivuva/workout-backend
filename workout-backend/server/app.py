"""
Flask application factory and API endpoints for Workout Tracking Application.

This module creates the Flask application, initializes extensions, and defines
all REST API endpoints with comprehensive error handling and validation.
"""

import os
from datetime import datetime
from functools import wraps

from flask import Flask, request, jsonify
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from marshmallow import ValidationError

from config import config
from extensions import db, migrate
from models import Exercise, Workout, WorkoutExercise
from schemas import (
    ExerciseSchema,
    WorkoutSchema,
    WorkoutExerciseSchema,
)


def create_app(config_name=None):
    """
    Application factory function.

    Creates and configures the Flask application with all extensions and routes.

    Args:
        config_name: Configuration name (development, testing, production)
                    Defaults to FLASK_ENV environment variable or 'development'

    Returns:
        Flask: Configured Flask application instance
    """
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config.get(config_name, config["development"]))

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints and routes
    register_routes(app)
    register_error_handlers(app)

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


def register_error_handlers(app):
    """
    Register global error handlers for the application.

    Args:
        app: Flask application instance
    """

    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500

    @app.errorhandler(ValidationError)
    def validation_error(error):
        """Handle Marshmallow validation errors."""
        return jsonify({"errors": error.messages}), 400


def validate_json(f):
    """
    Decorator to validate that request contains JSON data.

    Returns:
        function: Decorated function

    Raises:
        JSONDecodeError if request body is not valid JSON
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if request.method in ["POST", "PUT", "PATCH"]:
            if not request.is_json:
                return (
                    jsonify({"error": "Request must contain valid JSON"}),
                    400,
                )
        return f(*args, **kwargs)

    return decorated_function


def register_routes(app):
    """
    Register all API routes.

    Args:
        app: Flask application instance
    """

    # ==================== EXERCISE ENDPOINTS ====================

    @app.route("/exercises", methods=["GET"])
    def get_exercises():
        """
        Retrieve all exercises.

        Returns:
            JSON: List of exercises with 200 status code
        """
        try:
            exercises = Exercise.query.all()
            schema = ExerciseSchema(many=True)
            return (
                jsonify(
                    {
                        "message": f"Retrieved {len(exercises)} exercises",
                        "data": schema.dump(exercises),
                    }
                ),
                200,
            )
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route("/exercises/<int:exercise_id>", methods=["GET"])
    def get_exercise(exercise_id):
        """
        Retrieve a specific exercise by ID.

        Args:
            exercise_id: Exercise ID from URL parameter

        Returns:
            JSON: Exercise details with 200 status code, or 404 if not found
        """
        try:
            exercise = Exercise.query.get(exercise_id)
            if not exercise:
                return jsonify({"error": "Exercise not found"}), 404

            schema = ExerciseSchema()
            return (
                jsonify(
                    {"message": "Exercise retrieved successfully", "data": schema.dump(exercise)}
                ),
                200,
            )
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route("/exercises", methods=["POST"])
    @validate_json
    def create_exercise():
        """
        Create a new exercise.

        Request JSON:
            name (str): Exercise name (required)
            category (str): Exercise category (required, must be valid category)
            equipment_needed (bool): Whether equipment is needed (required)

        Returns:
            JSON: Created exercise with 201 status code
            JSON: Validation errors with 400 status code
        """
        try:
            data = request.get_json()
            schema = ExerciseSchema()

            # Validate input data
            validated_data = schema.load(data)

            # Create exercise
            exercise = Exercise(
                name=validated_data["name"],
                category=validated_data["category"],
                equipment_needed=validated_data["equipment_needed"],
            )

            db.session.add(exercise)
            db.session.commit()

            return (
                jsonify(
                    {
                        "message": "Exercise created successfully",
                        "data": schema.dump(exercise),
                    }
                ),
                201,
            )

        except ValidationError as e:
            return jsonify({"errors": e.messages}), 400
        except ValueError as e:
            db.session.rollback()
            return jsonify({"errors": {"validation": [str(e)]}}), 400
        except IntegrityError as e:
            db.session.rollback()
            if "uq_exercise_name" in str(e):
                return (
                    jsonify({"errors": {"name": ["Exercise name already exists"]}}),
                    400,
                )
            return jsonify({"error": "Database integrity error"}), 400
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route("/exercises/<int:exercise_id>", methods=["DELETE"])
    def delete_exercise(exercise_id):
        """
        Delete an exercise by ID.

        Args:
            exercise_id: Exercise ID from URL parameter

        Returns:
            JSON: Success message with 200 status code
            JSON: 404 if exercise not found
        """
        try:
            exercise = Exercise.query.get(exercise_id)
            if not exercise:
                return jsonify({"error": "Exercise not found"}), 404

            db.session.delete(exercise)
            db.session.commit()

            return (
                jsonify(
                    {
                        "message": f"Exercise {exercise_id} deleted successfully",
                    }
                ),
                200,
            )

        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    # ==================== WORKOUT ENDPOINTS ====================

    @app.route("/workouts", methods=["GET"])
    def get_workouts():
        """
        Retrieve all workouts.

        Returns:
            JSON: List of workouts with 200 status code
        """
        try:
            workouts = Workout.query.all()
            schema = WorkoutSchema(many=True)
            return (
                jsonify(
                    {
                        "message": f"Retrieved {len(workouts)} workouts",
                        "data": schema.dump(workouts),
                    }
                ),
                200,
            )
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route("/workouts/<int:workout_id>", methods=["GET"])
    def get_workout(workout_id):
        """
        Retrieve a specific workout by ID with nested exercises.

        Args:
            workout_id: Workout ID from URL parameter

        Returns:
            JSON: Workout details with nested exercises, or 404 if not found
        """
        try:
            workout = Workout.query.get(workout_id)
            if not workout:
                return jsonify({"error": "Workout not found"}), 404

            schema = WorkoutSchema()
            return (
                jsonify(
                    {"message": "Workout retrieved successfully", "data": schema.dump(workout)}
                ),
                200,
            )
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route("/workouts", methods=["POST"])
    @validate_json
    def create_workout():
        """
        Create a new workout.

        Request JSON:
            date (str): Workout date in ISO format (required, cannot be future)
            duration_minutes (int): Duration in minutes (required, 5-600)
            notes (str): Optional notes (max 500 characters)

        Returns:
            JSON: Created workout with 201 status code
            JSON: Validation errors with 400 status code
        """
        try:
            data = request.get_json()
            schema = WorkoutSchema()

            # Validate input data
            validated_data = schema.load(data)

            # Create workout
            workout = Workout(
                date=validated_data["date"],
                duration_minutes=validated_data["duration_minutes"],
                notes=validated_data.get("notes"),
            )

            db.session.add(workout)
            db.session.commit()

            return (
                jsonify(
                    {
                        "message": "Workout created successfully",
                        "data": schema.dump(workout),
                    }
                ),
                201,
            )

        except ValidationError as e:
            return jsonify({"errors": e.messages}), 400
        except ValueError as e:
            db.session.rollback()
            return jsonify({"errors": {"validation": [str(e)]}}), 400
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route("/workouts/<int:workout_id>", methods=["DELETE"])
    def delete_workout(workout_id):
        """
        Delete a workout by ID (cascade deletes all associated workout_exercises).

        Args:
            workout_id: Workout ID from URL parameter

        Returns:
            JSON: Success message with 200 status code
            JSON: 404 if workout not found
        """
        try:
            workout = Workout.query.get(workout_id)
            if not workout:
                return jsonify({"error": "Workout not found"}), 404

            db.session.delete(workout)
            db.session.commit()

            return (
                jsonify(
                    {
                        "message": f"Workout {workout_id} deleted successfully",
                    }
                ),
                200,
            )

        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    # ==================== WORKOUT EXERCISE ENDPOINTS ====================

    @app.route("/workouts/<int:workout_id>/exercises", methods=["GET"])
    def get_workout_exercises(workout_id):
        """
        Retrieve all exercises in a specific workout.

        Args:
            workout_id: Workout ID from URL parameter

        Returns:
            JSON: List of workout exercises with 200 status code
            JSON: 404 if workout not found
        """
        try:
            workout = Workout.query.get(workout_id)
            if not workout:
                return jsonify({"error": "Workout not found"}), 404

            workout_exercises = WorkoutExercise.query.filter_by(
                workout_id=workout_id
            ).all()
            schema = WorkoutExerciseSchema(many=True)

            return (
                jsonify(
                    {
                        "message": f"Retrieved {len(workout_exercises)} exercises for workout",
                        "data": schema.dump(workout_exercises),
                    }
                ),
                200,
            )

        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route(
        "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
        methods=["POST"],
    )
    @validate_json
    def assign_exercise_to_workout(workout_id, exercise_id):
        """
        Assign an exercise to a workout with performance metrics.

        Args:
            workout_id: Workout ID from URL parameter
            exercise_id: Exercise ID from URL parameter

        Request JSON:
            reps (int): Number of repetitions (optional)
            sets (int): Number of sets (optional, 1-20)
            duration_seconds (int): Duration in seconds (optional, max 7200)
            At least one of reps or duration_seconds must be provided.

        Returns:
            JSON: Created workout_exercise with 201 status code
            JSON: Validation errors with 400 status code
            JSON: 404 if workout or exercise not found
        """
        try:
            # Verify workout and exercise exist
            workout = Workout.query.get(workout_id)
            if not workout:
                return jsonify({"error": "Workout not found"}), 404

            exercise = Exercise.query.get(exercise_id)
            if not exercise:
                return jsonify({"error": "Exercise not found"}), 404

            # Check if workout_exercise already exists
            existing = WorkoutExercise.query.filter_by(
                workout_id=workout_id, exercise_id=exercise_id
            ).first()
            if existing:
                return (
                    jsonify(
                        {
                            "error": "This exercise is already assigned to this workout"
                        }
                    ),
                    400,
                )

            data = request.get_json() or {}
            schema = WorkoutExerciseSchema()

            # Validate input data
            validated_data = schema.load(data)

            # Ensure at least one metric is provided
            if (
                validated_data.get("reps") is None
                and validated_data.get("duration_seconds") is None
            ):
                return (
                    jsonify(
                        {
                            "errors": {
                                "validation": [
                                    "At least one of 'reps' or 'duration_seconds' must be provided"
                                ]
                            }
                        }
                    ),
                    400,
                )

            # Create workout exercise
            workout_exercise = WorkoutExercise(
                workout_id=workout_id,
                exercise_id=exercise_id,
                reps=validated_data.get("reps"),
                sets=validated_data.get("sets"),
                duration_seconds=validated_data.get("duration_seconds"),
            )

            db.session.add(workout_exercise)
            db.session.commit()

            return (
                jsonify(
                    {
                        "message": "Exercise assigned to workout successfully",
                        "data": schema.dump(workout_exercise),
                    }
                ),
                201,
            )

        except ValidationError as e:
            return jsonify({"errors": e.messages}), 400
        except ValueError as e:
            db.session.rollback()
            return jsonify({"errors": {"validation": [str(e)]}}), 400
        except IntegrityError as e:
            db.session.rollback()
            return jsonify({"error": "Database integrity error"}), 400
        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    @app.route(
        "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
        methods=["DELETE"],
    )
    def remove_exercise_from_workout(workout_id, exercise_id):
        """
        Remove an exercise from a workout.

        Args:
            workout_id: Workout ID from URL parameter
            exercise_id: Exercise ID from URL parameter

        Returns:
            JSON: Success message with 200 status code
            JSON: 404 if workout_exercise not found
        """
        try:
            workout_exercise = WorkoutExercise.query.filter_by(
                workout_id=workout_id, exercise_id=exercise_id
            ).first()

            if not workout_exercise:
                return jsonify({"error": "Workout exercise not found"}), 404

            db.session.delete(workout_exercise)
            db.session.commit()

            return (
                jsonify(
                    {
                        "message": "Exercise removed from workout successfully",
                    }
                ),
                200,
            )

        except SQLAlchemyError as e:
            db.session.rollback()
            return jsonify({"error": "Database error occurred"}), 500

    # ==================== HEALTH CHECK ====================

    @app.route("/health", methods=["GET"])
    def health_check():
        """
        Health check endpoint to verify API is running.

        Returns:
            JSON: Health status with 200 status code
        """
        return (
            jsonify(
                {
                    "status": "healthy",
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
