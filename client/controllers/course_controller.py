# Standard library imports
from __future__ import annotations

from datetime import datetime
from typing import NoReturn

# Local imports
from controllers.assignment_controller import AssignmentController
from logging_config import get_logger
from models.course import Course
from models.term import Term
from utils import validate_date_order

logger = get_logger()


class CourseController:
    """Controller for managing Course operations."""

    @staticmethod
    def _raise_key_error(message: str) -> NoReturn:
        """Log an uncaught lookup error and raise it as a KeyError.

        Args:
            message: The lookup error message.
        """
        logger.error("%s", message)
        raise KeyError(message)

    @staticmethod
    def _raise_value_error(message: str) -> NoReturn:
        """Log an uncaught validation error and raise it as a ValueError.

        Args:
            message: The validation error message.
        """
        logger.error("%s", message)
        raise ValueError(message)

    def _validate_date_order(self, start_date: datetime, end_date: datetime,
            message: str) -> None:
        """Validate date order and raise a Course-specific error on failure.

        Args:
            start_date: The start date to validate.
            end_date: The end date to validate.
            message: The validation error message to raise.
        """
        try:
            validate_date_order(start_date, end_date)
        except (TypeError, ValueError) as e:
            logger.warning("Invalid Course date order: %s", e)
            self._raise_value_error(message)

    def __init__(self, term: Term) -> None:
        self._term: Term = term
        # Maps title (lowercase) -> id; only used internally
        self._title_to_id: dict[str, str] = {}
        # Order of Courses by ID
        self._course_order: list[str] = []
        self._active_course: Course | None = None
        self._assignment_controller: AssignmentController | None = None
        
        # Initialize controller indexes from existing Courses in the term
        self._initialize_indexes_from_term()

    @property
    def course_order(self) -> tuple[str]:
        """Get a read-only view of the Course order."""
        return tuple(self._course_order)

    @property
    def active_course(self) -> Course:
        """Get the active Course.
        
        Raises:
            ValueError: If no Course is selected.
        """
        if self._active_course is None:
            self._raise_value_error("No Course selected.")
        return self._active_course

    @property
    def assignment_controller(self) -> AssignmentController:
        """Get the Assignment controller.
        
        Raises:
            ValueError: If no Course is selected.
        """
        if self._assignment_controller is None:
            self._raise_value_error("No Course selected.")
        return self._assignment_controller

    def _initialize_indexes_from_term(self) -> None:
        """Initialize controller indexes from existing Courses in the term.
        
        This ensures that when a CourseController is created for a term that
        already has Courses, the controller's indexes are populated correctly.
        """
        for course_id, course in self._term.course_list.items():
            self._title_to_id[course.title.lower()] = course_id
            self._course_order.append(course_id)

    def get_course_list(self) -> dict[str, Course]:
        """Get the Course list of the current Term.
        
        Returns:
            dict[str, Course]: A dictionary mapping Course IDs to 
                Course objects.
        """
        return self._term.course_list

    def get_course_id(self, title: str) -> str:
        """Get the ID of a Course by its title.
        
        Args:
            title: The title of the Course.
            
        Returns:
            str: The ID of the Course.

        Raises:
            KeyError: If the Course is not found.
        """
        title_lower = title.lower()
        term_id = self._title_to_id.get(title_lower)
        if term_id is not None:
            return term_id
        self._raise_key_error(f"Course with title '{title}' not found.")

    def add_course(
            self,
            title: str,
            description: str,
            start_date: datetime,
            end_date: datetime,
            num_credits: int,
            active: bool) -> None:
        """Add a Course to the Course list.

        Args:
            title: The title of the Course being added.
            description: The description of the Course being added.
            start_date: The start date of the Course being added.
            end_date: The end date of the Course being added.
            num_credits: The number of credits of the Course being added.
            active: Whether the Course being added is active.

        Raises:
            ValueError: If a Course with the same title already exists.
            RuntimeError: If there is an unexpected error when trying to add the Course.
        """
        if title.lower() in self._title_to_id:
            self._raise_value_error(f"Course with title '{title}' already exists.")

        course = Course(title, description, start_date, end_date, num_credits, active)
        try:
            self._term.add_course(course)
        except RuntimeError as e:
            logger.warning("Unexpected error while adding Course '%s': %s", title, e)
            logger.error("Failed to add Course '%s': %s", title, e)
            raise RuntimeError(
                f"An unexpected error occurred when adding Course '{title}'.") from e

        self._title_to_id[course.title.lower()] = course.id
        self._course_order.append(course.id)
        
    def edit_title(self, course_id: str, new_title: str) -> None:
        """Edit the title of a Course.
        
        Args:
            course_id: The ID of the Course to edit.
            new_title: The new title of the Course.
            
        Raises:
            KeyError: If a Course with the given ID is not found.
            ValueError: If a Course with the same title already exists.
        """
        if course_id not in self._term.course_list:
            self._raise_key_error(f"Course with ID '{course_id}' not found.")
        course = self._term.find_course(course_id)
        old_title_lower = course.title.lower()
        
        if (
            new_title.lower() in self._title_to_id 
            and self._title_to_id[new_title.lower()] != course_id
        ):
            self._raise_value_error(f"Course with title '{new_title}' already exists.")

        course.title = new_title
        del self._title_to_id[old_title_lower]
        self._title_to_id[new_title.lower()] = course_id
        
    def edit_description(self, course_id: str, new_description: str) -> None:
        """Edit the description of a Course.
        
        Args:
            course_id: The ID of the Course to edit.
            new_description: The new description of the Course.
            
        Raises:
            KeyError: If a Course with the given ID is not found.
        """
        if course_id not in self._term.course_list:
            self._raise_key_error(f"Course with ID '{course_id}' not found.")
        course = self._term.find_course(course_id)
        course.description = new_description
        
    def edit_start_date(self, course_id: str, new_start_date: datetime) -> None:
        """Edit the start date of a Course.
        
        Args:
            course_id: The ID of the Course to edit.
            new_start_date: The new start date of the Course.
            
        Raises:
            KeyError: If a Course with the given ID is not found.
            ValueError: If the new start date is after the end date.
        """
        if course_id not in self._term.course_list:
            self._raise_key_error(f"Course with ID '{course_id}' not found.")
        course = self._term.find_course(course_id)
        self._validate_date_order(
            new_start_date, course.end_date, "Course start date cannot be after the end date.")
        course.start_date = new_start_date
        
    def edit_end_date(self, course_id: str, new_end_date: datetime) -> None:
        """Edit the end date of a Course.
        
        Args:
            course_id: The ID of the Course to edit.
            new_end_date: The new end date of the Course.
            
        Raises:
            KeyError: If a Course with the given ID is not found.
            ValueError: If the new end date is before the start date.
        """
        if course_id not in self._term.course_list:
            self._raise_key_error(f"Course with ID '{course_id}' not found.")
        course = self._term.find_course(course_id)
        self._validate_date_order(
            course.start_date, new_end_date, "Course end date cannot be before the start date.")
        course.end_date = new_end_date
        
    def edit_start_and_end_date(self, course_id: str, new_start_date: datetime, 
        new_end_date: datetime) -> None:
        """Edit both the start and end dates of a Course.
        
        Args:
            course_id: The ID of the Course to edit.
            new_start_date: The new start date of the Course.
            new_end_date: The new end date of the Course.

        Raises:
            KeyError: If a Course with the given ID is not found.
            ValueError: If the new start date is after the end date or vice versa.
        """
        if course_id not in self._term.course_list:
            self._raise_key_error(f"Course with ID '{course_id}' not found.")
        course = self._term.find_course(course_id)
        self._validate_date_order(
            new_start_date, new_end_date, "Course end date cannot be before the start date.")
        course.start_date = new_start_date
        course.end_date = new_end_date

    def edit_num_credits(self, course_id: str, new_num_credits: int) -> None:
        """Edit the number of credits of a Course.
        
        Args:
            course_id: The ID of the Course to edit.
            new_num_credits: The new number of credits of the Course.
            
        Raises:
            KeyError: If a Course with the given ID is not found.
            ValueError: If the new number of credits is less than 0.
        """
        if course_id not in self._term.course_list:
            self._raise_key_error(f"Course with ID '{course_id}' not found.")
        course = self._term.find_course(course_id)
        course.num_credits = new_num_credits
        
    def edit_active(self, course_id: str, new_active: bool) -> None:
        """Edit the active status of a Course.
        
        Args:
            course_id: The ID of the Course to edit.
            new_active: The new active status of the Course.
            
        Raises:
            KeyError: If a Course with the given ID is not found.
        """
        if course_id not in self._term.course_list:
            self._raise_key_error(f"Course with ID '{course_id}' not found.")
        course = self._term.find_course(course_id)
        course.active = new_active
        
    def remove_course(self, title: str) -> None:
        """Remove a Course by title.
        
        Args:
            title: The title of the Course to remove.
            
        Raises:
            KeyError: If a Course with the given title is not found.
        """
        if title.lower() not in self._title_to_id:
            self._raise_key_error(f"Course with title '{title}' not found.")
        course_id = self.get_course_id(title)
        
        if self._active_course is not None and self._active_course.id == course_id:
            self._active_course = None
            self._assignment_controller = None
            
        self._term.remove_course(course_id)
        del self._title_to_id[title.lower()]
        self._course_order.remove(course_id)
        
    def find_course(self, title: str) -> Course:
        """Find a Course by title.
        
        Args:
            title: The title of the Course to find.
            
        Returns:
            Course: The Course with the given title.
            
        Raises:
            KeyError: If a Course with the given title is not found.
        """
        course_id = self.get_course_id(title)
        return self._term.find_course(course_id)
    
    def select_course(self, title: str) -> None:
        """Select a Course by title.
        
        Args:
            title: The title of the Course to select.
            
        Raises:
            KeyError: If the Course with the given ID is not found.
        """
        course_id = self.get_course_id(title)
        self._active_course = self._term.find_course(course_id)
        self._assignment_controller = AssignmentController(self._active_course)