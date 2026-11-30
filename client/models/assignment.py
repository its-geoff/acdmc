# Standard library imports
from __future__ import annotations

import sys
from datetime import datetime
from typing import NoReturn, TextIO

# Local imports
import utils
from logging_config import get_logger

logger = get_logger()


class Assignment:
    """Client-side Assignment model."""

    def __init__(
            self,
            title: str,
            description: str,
            category: str,
            due_date: datetime,
            completed: bool,
            grade: float) -> None:
        self.id: str = utils.generate_uuid()
        self._title: str = self._validate_required_string(title, "Title")
        # Only set description if it's not empty or whitespace
        self._description: str = description if description and not description.isspace() else ""
        self._category: str = self._validate_required_string(category, "Category")
        self._due_date: datetime = due_date
        self.completed: bool = completed
        # Grade is validated for all Assignments but only stored for completed ones
        validated_grade = self._validate_grade_percentage(grade)
        if completed:
            self._grade: float = round(validated_grade, 2)
        else:
            self._grade: float = 0.0
            if grade:
                logger.debug("Ignoring grade %s for incomplete Assignment '%s'", grade, self._title)

    def __eq__(self, other: object) -> bool:
        """Checks equality of this object with another Assignment.
        
        Args:
            other: The object to compare with. Intended to be an Assignment.

        Returns:
            bool: True if the objects are the same, False otherwise.
        """
        if not isinstance(other, Assignment):
            return False
        return self.id == other.id

    @staticmethod
    def _raise_validation_error(message: str) -> NoReturn:
        """Log an uncaught validation error and raise it as a ValueError.

        Args:
            message: The validation error message.
        """
        logger.error("%s", message)
        raise ValueError(message)

    @classmethod
    def _validate_required_string(cls, value: str, field_name: str) -> str:
        """Validate a required Assignment string field.

        Args:
            value: The string to validate.
            field_name: The user-facing name of the field.

        Returns:
            The validated string.
        """
        if not isinstance(value, str) or not value or value.isspace():
            cls._raise_validation_error(
                f"{field_name} must be a non-empty string and cannot contain only whitespace.")
        return value

    @classmethod
    def _validate_grade_percentage(cls, value: float) -> float:
        """Validate a percentage-based grade.

        Args:
            value: The grade percentage to validate.

        Returns:
            The validated grade percentage.
        """
        try:
            in_range = 0.0 <= value <= 150.0
        except TypeError:
            logger.warning("Grade percentage must be numeric; got %s", type(value).__name__)
            cls._raise_validation_error("Grade percentage must be a number between 0 and 150.")
        if not in_range:
            cls._raise_validation_error(
                f"Grade percentage must be between 0 and 150; got {value}.")
        return value

    @property
    def title(self) -> str:
        """Get the title of an Assignment."""
        return self._title
    
    @title.setter
    def title(self, value: str) -> None:
        self._title = self._validate_required_string(value, "Title")

    @property
    def description(self) -> str:
        """Get the description of an Assignment."""
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = value if value and not value.isspace() else ""

    @property
    def category(self) -> str:
        """Get the category of an Assignment."""
        return self._category

    @category.setter
    def category(self, value: str) -> None:
        self._category = self._validate_required_string(value, "Category")

    @property
    def due_date(self) -> datetime:
        """Get the due date of an Assignment."""
        return self._due_date
    
    @due_date.setter
    def due_date(self, value: datetime) -> None:
        self._due_date = value

    @property
    def grade(self) -> float:
        """Get the grade of an Assignment."""
        return self._grade

    @grade.setter
    def grade(self, value: tuple[float, ...]) -> None:
        """Set the grade of an Assignment.
        
        This setter works for both percentage-based and point-based grading. If only a single
        value is entered, percentage-based grading is used and the percentage will be
        added as the grade. If two values are entered, point-based grading
        is used and the percentage will be calculated before adding the grade.

        Args:
            value: The grade to be added or the number of points earned and total points.

        Raises:
            ValueError: If total points are less than or equal to 0 or if 
                the grade is not a tuple of length 1 or 2.
        """
        try:
            length = len(value)
        except TypeError:
            logger.warning("Assignment grade must be a tuple; got %s", type(value).__name__)
            self._raise_validation_error(
                "Grade must be a tuple of length 1 (percentage) "
                "or tuple of length 2 (points_earned, total_points).")

        if length == 0 or length > 2:
            self._raise_validation_error(
                "Grade must be a tuple of length 1 (percentage) "
                f"or tuple of length 2 (points_earned, total_points); got {length} values.")

        if length == 2:
            # Point-based: (points_earned, total_points)
            points_earned, total_points = value
            try:
                if points_earned < 0.0:
                    self._raise_validation_error(
                        f"Points earned cannot be negative; got {points_earned}.")
                if total_points <= 0.0:
                    self._raise_validation_error(
                        f"Total points must be greater than 0; got {total_points}.")
                percentage = (points_earned / total_points) * 100.0
            except TypeError:
                logger.warning("Grade points must be numeric; got %r", value)
                self._raise_validation_error(
                    "Points earned and total points must be numeric.")
            self._grade = round(self._validate_grade_percentage(percentage), 2)
        else:
            # Percentage-based: (percentage,)
            self._grade = round(self._validate_grade_percentage(value[0]), 2)

    def print_assignment_info(self, output_stream: TextIO = sys.stdout) -> None:
        """Print the Assignment information to the specified output stream.
        
        Args:
            output_stream: The output stream to write to.
        """
        print(f"ID: {self.id}", file=output_stream)
        print(f"Assignment: {self.title}", file=output_stream)
        if self._description:
            print(f"Description: {self.description}", file=output_stream)
        print(f"Category: {self.category}", file=output_stream)
        print(f"Due Date: {self.due_date}", file=output_stream)
        print(f"Completed? {utils.bool_to_string(self.completed)}", file=output_stream)
        print(f"Grade: {self.grade:.2f}%", file=output_stream)

    @classmethod
    def from_row(
        cls,
        assignment_id: str,
        title: str,
        description: str,
        category: str,
        due_date: datetime,
        completed: bool,
        grade: float) -> Assignment:
        """Constructs a Assignment from a persisted record, using the existing ID instead
        of generating a new one.

        Args:
            assignment_id: The ID of the Assignment to construct.
            title: The title of the Assignment.
            description: A description of the Assignment.
            category: The category of the Assignment.
            due_date: The start date of the Assignment.
            completed: Whether the Assignment is completed.
            grade: The grade of the Assignment.
        
        Returns:
            Assignment object with the specified attributes and copied ID.
        """
        a = Assignment(title, description, category, due_date, completed, grade)
        a.id = assignment_id
        return a