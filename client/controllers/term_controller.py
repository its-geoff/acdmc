# Standard library imports
from __future__ import annotations

from datetime import datetime
from types import MappingProxyType
from typing import Mapping

# Local imports
import utils
from controllers.course_controller import CourseController
from models.term import Term


class TermController:
    """Controller for managing Term operations."""
    
    def __init__(self) -> None:
        # Maps id -> Term
        self._term_list: dict[str, Term] = {}
        # Maps title (lowercase) -> id; only used internally
        self._title_to_id: dict[str, str] = {}
        # Order of Terms by ID
        self._term_order: list[str] = []
        self._active_term: Term | None = None
        self._course_controller: CourseController | None = None

    @property
    def term_list(self) -> Mapping[str, Term]:
        """Get a read-only view of the Term list."""
        return MappingProxyType(self._term_list)

    @property
    def term_order(self) -> tuple[str]:
        """Get a read-only view of the Term order."""
        return tuple(self._term_order)

    @property
    def active_term(self) -> Term:
        """Get the active Term.
        
        Raises:
            ValueError: If no Term is selected.
        """
        if self._active_term is None:
            utils.raise_validation_error("No Term selected.")
        return self._active_term

    @property
    def course_controller(self) -> CourseController:
        """Get the Course controller.
        
        Raises:
            ValueError: If no Term is selected.
        """
        if self._course_controller is None:
            utils.raise_validation_error("No Term selected.")
        return self._course_controller

    def get_term_id(self, title: str) -> str:
        """Get the ID of a Term by its title.
        
        Args:
            title: The title of the Term.
            
        Returns:
            The ID of the Term.

        Raises:
            KeyError: If the Term is not found.
        """
        title_lower = title.lower()
        term_id = self._title_to_id.get(title_lower)
        if term_id is not None:
            return term_id
        utils.raise_key_error(f"Term with title '{title}' not found.")

    def add_term(self, title: str, start_date: datetime, end_date: datetime, active: bool) -> None:
        """Add a Term to the Term list and verify Term title uniqueness.

        Args:
            title: The title of the Term being added.
            start_date: The start date of the Term being added.
            end_date: The end date of the Term being added.
            active: Whether the Term being added is active.

        Raises:
            ValueError: If a Term with the same title already exists.
            RuntimeError: If there is an unexpected error when trying to add the Term.
        """
        if title.lower() in self._title_to_id:
            utils.raise_validation_error(f"Term with title '{title}' already exists.")

        term = Term(title, start_date, end_date, active)
        self._term_list[term.id] = term
        self._title_to_id[term.title.lower()] = term.id
        self._term_order.append(term.id)
        
    def edit_title(self, term_id: str, new_title: str) -> None:
        """Edit the title of a Term.
        
        Args:
            term_id: The ID of the Term to edit.
            new_title: The new title of the Term.

        Raises:
            KeyError: If a Term with the given ID is not found
            ValueError: If a Term with the same title already exists.
        """
        if term_id not in self._term_list:
            utils.raise_key_error(f"Term with ID '{term_id}' not found.")
        term = self._term_list[term_id]
        old_title_lower = term.title.lower()
        
        if (
            new_title.lower() in self._title_to_id 
            and self._title_to_id[new_title.lower()] != term_id
        ):
            utils.raise_validation_error(f"Term with title '{new_title}' already exists.")
        
        term.title = new_title
        del self._title_to_id[old_title_lower]
        self._title_to_id[term.title.lower()] = term_id

    def edit_start_date(self, term_id: str, new_start_date: datetime) -> None:
        """Edit the start date of a Term.
        
        Args:
            term_id: The ID of the Term to edit.
            new_start_date: The new start date of the Term.

        Raises:
            KeyError: If a Term with the given ID is not found.
            ValueError: If the new start date is after the end date.
        """
        if term_id not in self._term_list:
            utils.raise_key_error(f"Term with ID '{term_id}' not found.")
        term = self._term_list[term_id]
        utils.validate_date_order_message(
            new_start_date,
            term.end_date,
            entity="Term",
            message="Term start date cannot be after the end date.")
        term.start_date = new_start_date

    def edit_end_date(self, term_id: str, new_end_date: datetime) -> None:
        """Edit the end date of a Term.
        
        Args:
            term_id: The ID of the Term to edit.
            new_end_date: The new end date of the Term.

        Raises:
            KeyError: If a Term with the given ID is not found.
            ValueError: If the new end date is before the start date.
        """
        if term_id not in self._term_list:
            utils.raise_key_error(f"Term with ID '{term_id}' not found.")
        term = self._term_list[term_id]
        utils.validate_date_order_message(
            term.start_date,
            new_end_date,
            entity="Term",
            message="Term end date cannot be before the start date.")
        term.end_date = new_end_date

    def edit_start_and_end_date(self, term_id: str, new_start_date: datetime, 
        new_end_date: datetime) -> None:
        """Edit both the start and end dates of a Term.
        
        Args:
            term_id: The ID of the Term to edit.
            new_start_date: The new start date of the Term.
            new_end_date: The new end date of the Term.

        Raises:
            KeyError: If a Term with the given ID is not found.
            ValueError: If the new start date is after the end date or vice versa.
        """
        if term_id not in self._term_list:
            utils.raise_key_error(f"Term with ID '{term_id}' not found.")
        term = self._term_list[term_id]
        utils.validate_date_order_message(
            new_start_date,
            new_end_date,
            entity="Term",
            message="Term end date cannot be before the start date.")
        term.start_date = new_start_date
        term.end_date = new_end_date

    def edit_active(self, term_id: str, active: bool) -> None:
        """Edit the active status of a Term.
        
        Args:
            term_id: The ID of the Term to edit.
            active: The new active status of the Term.

        Raises:
            KeyError: If a Term with the given ID is not found.
        """
        if term_id not in self._term_list:
            utils.raise_key_error(f"Term with ID '{term_id}' not found.")
        self._term_list[term_id].active = active

    def remove_term(self, title: str) -> None:
        """Remove a term from the Term list.

        Args:
            title: The title of the Term to remove.

        Raises:
            KeyError: If a Term with the given title is not found.
        """
        if title.lower() not in self._title_to_id:
            utils.raise_key_error(f"Term with title '{title}' not found.")
        term_id = self.get_term_id(title)

        if (self._active_term is not None and self._active_term.id == term_id):
            self._active_term = None
            self._course_controller = None

        del self._term_list[term_id]
        del self._title_to_id[title.lower()]
        self._term_order.remove(term_id)

    def find_term(self, title: str) -> Term:
        """Find a Term by title.
        
        Args:
            title: The title of the Term to find.
            
        Returns:
            The Term with the given title.
            
        Raises:
            KeyError: If a Term with the given title is not found.
        """
        term_id = self.get_term_id(title)
        return self._term_list[term_id]

    def select_term(self, title: str) -> None:
        """Select a Term by title.
        
        Args:
            title: The title of the Term to select.

        Raises:
            KeyError: If a Term with the given ID is not found.
        """
        term = self.find_term(title)
        self._active_term = term
        self._course_controller = CourseController(self._active_term)