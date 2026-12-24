# Standard library imports
from __future__ import annotations

import sys
from datetime import datetime
from typing import TextIO

# Local imports
import utils
from logging_config import get_logger
from models.course import Course

logger = get_logger()


class Term:
    """Client-side Term model."""

    def __init__(
            self,
            title: str,
            start_date: datetime,
            end_date: datetime,
            active: bool) -> None:
        # UUID v4 generated during creation
        self.id: str = utils.generate_uuid()
        self._title: str = utils.validate_req_string(title, "Title", log_error=True)
        self._start_date: datetime = start_date
        self._end_date: datetime = end_date
        try:
            utils.validate_date_order(start_date, end_date)
        except TypeError as e:
            logger.error("Invalid Term date types: %s", e)
            raise
        except ValueError as e:
            logger.warning("Invalid Term date order: %s", e)
            utils.raise_validation_error("Term end date must not be before start date.")

        # Maps id -> Course
        self.course_list: dict[str, Course] = {}
        self.active: bool = active

    def __eq__(self, other: object) -> bool:
        """Checks equality of this object with another Term.
        
        Args:
            other: The object to compare with. Intended to be a Term.

        Returns:
            bool: True if the objects are the same, False otherwise.
        """
        if not isinstance(other, Term):
            return False
        return self.id == other.id

    @property
    def title(self) -> str:
        """Get the title of a Term."""
        return self._title
    
    @title.setter
    def title(self, value: str) -> None:
        self._title = utils.validate_req_string(value, "Title", log_error=True)
    
    @property
    def start_date(self) -> datetime:
        """Get the start date of a Term."""
        return self._start_date
    
    @start_date.setter
    def start_date(self, value: datetime) -> None:
        self._start_date = value
    
    @property
    def end_date(self) -> datetime:
        """Get the end date of a Term."""
        return self._end_date
    
    @end_date.setter
    def end_date(self, value: datetime) -> None:
        self._end_date = value

    @property
    def total_credits(self) -> int:
        """Recalculate and return the total number of credits taken in a Term."""
        return self._calculate_total_credits()

    @property
    def ovr_gpa(self) -> float:
        """Recalculate and return the overall GPA for a Term."""
        return self._calculate_ovr_gpa() 

    def _calculate_total_credits(self) -> int:
        """Calculate the total number of credits for all Courses in the Term.
        
        Returns:
            int: The total number of credits.
        """
        result = 0

        for _, course in self.course_list.items():
            result += course.num_credits

        return result

    def _calculate_ovr_gpa(self) -> float:
        """Calculate the overall GPA for all Courses in the Term.
        
        Returns:
            float: The overall GPA.
        """
        total_gpa = 0.0
        credits = self.total_credits

        # Default case to avoid division by zero
        if credits == 0:
            return 0.0

        for _, course in self.course_list.items():
            total_gpa += course.gpa_value * course.num_credits

        return round(total_gpa / float(credits), 2)

    def print_term_info(self, output_stream: TextIO = sys.stdout) -> None:
        """Print the Term information to the specified output stream.
        
        Args:
            output_stream: The output stream to write to.
        """
        print(f"ID: {self.id}", file=output_stream)
        print(f"Term: {self.title}", file=output_stream)
        print(f"Duration: {self.start_date} - {self.end_date}", file=output_stream)
        print(f"Total Credits: {self.total_credits}", file=output_stream)
        print(f"Overall GPA: {self.ovr_gpa:.2f}", file=output_stream)
        print(f"Current? {utils.bool_to_string(self.active)}", file=output_stream)

    def add_course(self, course: Course) -> None:
        """Adds a Course to course_list using the given input.

        Args:
            course: The Course that will be added to course_list.
        """
        key = course.id
        insert = key not in self.course_list

        # Throw error if course is already in the Term
        if not insert:
            utils.raise_validation_error(
                f"Course with ID {key} already exists in Term '{self.title}'.")

        self.course_list[key] = course

    def remove_course(self, course_id: str) -> None:
        """Removes a Course with the specified UUID.

        Args:
            course_id: The UUID of the Course to remove.
        """
        try:
            del self.course_list[course_id]
        except KeyError as e:
            logger.warning("Course not found during removal: %s", course_id)
            logger.error("Course not found: %s", course_id)
            raise KeyError("Course not found.") from e

    def find_course(self, course_id: str) -> Course:
        """Finds a Course in course_list based on ID.

        Args:
            course_id: The UUID of the Course to find.

        Returns:
            Course: The Course object matching the given UUID. Raises error if not found.
        """
        if course_id in self.course_list:
            return self.course_list[course_id]
        else:
            logger.error("Course not found: %s", course_id)
            raise KeyError("Course not found.")

    @classmethod
    def from_row(
            cls,
            term_id: str,
            title: str,
            start_date: datetime,
            end_date: datetime,
            active: bool) -> Term:
        """Constructs a Term from a persisted record, using the existing ID instead
        of generating a new one.

        Args:
            term_id: The ID of the Term to construct.
            title: The title of the Term.
            start_date: The start date of the Term.
            end_date: The end date of the Term.
            active: Whether the Term is currently active.
        
        Returns:
            Term object with the specified attributes and copied ID.
        """
        t = Term(title, start_date, end_date, active)
        t.id = term_id
        return t