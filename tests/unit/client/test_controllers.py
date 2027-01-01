"""Tests for the TermController and CourseController classes."""
# Standard library imports
import logging
import math
import re
from datetime import datetime

import pytest

# Local imports
from controllers.assignment_controller import AssignmentController
from controllers.course_controller import CourseController
from controllers.term_controller import TermController
from models.assignment import Assignment
from models.course import Course
from models.term import Term


class TestAssignmentController:
    """Test suite for AssignmentController."""

    @pytest.fixture
    def course(self) -> Course:
        """Create a sample Course for testing.
        
        Returns:
            Course: A sample Course with default values.
        """
        return Course(
            "ENGR 195A",
            "",
            datetime(2026, 1, 2),
            datetime(2026, 5, 12),
            3,
            False
        )

    @pytest.fixture
    def controller(self, course: Course) -> AssignmentController:
        """Create an AssignmentController instance for testing.
        
        Args:
            course: A sample Course instance.
            
        Returns:
            AssignmentController: A fresh AssignmentController instance.
        """
        return AssignmentController(course)

    @pytest.mark.assignment_controller_smoke
    def test_assignment_list_getter(self, controller):
        """Test that assignment_list getter returns correct assignments."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        controller.add_assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)

        assignment_list = controller.get_assignment_list()
        assert len(assignment_list) == 2

        # Check if both added assignments are in the list
        id1 = controller.get_assignment_id("Homework 1")
        assert id1 in assignment_list

        id2 = controller.get_assignment_id("Homework 2")
        assert id2 in assignment_list

    @pytest.mark.assignment_controller_smoke
    def test_assignment_id_getter(self, controller):
        """Test that get_assignment_id returns a valid UUID."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        controller.add_assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)

        id = controller.get_assignment_id("Homework 1")

        # Check if the ID is in the correct UUID format
        uuid_pattern = r"""
            ^[0-9a-fA-F]{8}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{12}$
        """
        assert re.match(uuid_pattern, id, re.VERBOSE)

    @pytest.mark.assignment_controller_smoke
    def test_add_assignment(self, controller):
        """Test adding an assignment to the controller."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert selected_assignment.description == ""
        assert selected_assignment.category == "Homework"
        assert selected_assignment.due_date == datetime(2026, 1, 12)
        assert selected_assignment.completed is True
        assert math.isclose(selected_assignment.grade, 90.0, abs_tol=1e-9)

    @pytest.mark.assignment_controller_smoke
    def test_edit_title(self, controller):
        """Test editing an assignment's title."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        id = controller.get_assignment_id("Homework 1")
        controller.edit_title(id, "Homework 3")

        # Check that title has been edited and title -> id mapping is correct
        selected_assignment = controller.find_assignment("Homework 3")
        assert selected_assignment.title == "Homework 3"
        assert controller.get_assignment_id("Homework 3") == id

    @pytest.mark.assignment_controller_smoke
    def test_edit_description(self, controller):
        """Test editing an assignment's description."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        id = controller.get_assignment_id("Homework 1")
        controller.edit_description(id, "Linked lists and hash maps")

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.description == "Linked lists and hash maps"

    @pytest.mark.assignment_controller_smoke
    def test_edit_category(self, controller):
        """Test editing an assignment's category."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        id = controller.get_assignment_id("Homework 1")
        controller.edit_category(id, "Midterm")

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.category == "Midterm"

    @pytest.mark.assignment_controller_smoke
    def test_edit_due_date(self, controller):
        """Test editing an assignment's due date."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        id = controller.get_assignment_id("Homework 1")
        controller.edit_due_date(id, datetime(2026, 1, 15))

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.due_date == datetime(2026, 1, 15)

    @pytest.mark.assignment_controller_smoke
    def test_add_grade_percentage(self, controller):
        """Test adding a grade as a percentage."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        controller.add_grade("Homework 1", grade=89.92)

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert math.isclose(selected_assignment.grade, 89.92, abs_tol=1e-9)
        assert selected_assignment.completed is True

    @pytest.mark.assignment_controller_smoke
    def test_add_grade_points(self, controller):
        """Test adding a grade as points."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        controller.add_grade("Homework 1", points_earned=18, total_points=20)

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert math.isclose(selected_assignment.grade, 90.0, abs_tol=1e-9)
        assert selected_assignment.completed is True

    @pytest.mark.assignment_controller_smoke
    def test_remove_grade(self, controller):
        """Test removing a grade from an assignment."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        controller.remove_grade("Homework 1")

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert math.isclose(selected_assignment.grade, 0.0, abs_tol=1e-9)
        assert selected_assignment.completed is False

    @pytest.mark.assignment_controller_smoke
    def test_remove_assignment(self, controller):
        """Test removing an assignment from the controller."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        controller.add_assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)

        controller.remove_assignment("Homework 1")

        assignment_list = controller.get_assignment_list()
        assert len(assignment_list) == 1

        # Raise KeyError since the assignment is not in the list
        with pytest.raises(KeyError):
            controller.get_assignment_id("Homework 1")

        id2 = controller.get_assignment_id("Homework 2")
        assert id2 in assignment_list

    @pytest.mark.assignment_controller_smoke
    def test_find_assignment(self, controller):
        """Test finding an assignment by title."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        controller.add_assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)

        selected_assignment = controller.find_assignment("Homework 2")
        assert selected_assignment.title == "Homework 2"
        assert selected_assignment.description == "Functions and variables"
        assert selected_assignment.due_date == datetime(2026, 1, 22)
        assert selected_assignment.completed is False
        assert math.isclose(selected_assignment.grade, 0.0, abs_tol=1e-9)

    @pytest.mark.assignment_controller_edge
    def test_assignment_list_getter_empty(self, controller):
        """Test that assignment_list getter returns empty dict when no assignments exist."""
        assignment_list = controller.get_assignment_list()
        assert len(assignment_list) == 0

    @pytest.mark.assignment_controller_edge
    def test_assignment_id_getter_not_found(self, controller):
        """Test that get_assignment_id raises KeyError when assignment not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        controller.add_assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)

        with pytest.raises(KeyError, match="not found"):
            controller.get_assignment_id("Homework 4")

    @pytest.mark.assignment_controller_edge
    def test_lookup_not_found_logs_error(self, controller, caplog):
        """Test that a missing assignment lookup logs an error."""
        caplog.set_level(logging.WARNING)
        with pytest.raises(KeyError, match="not found"):
            controller.get_assignment_id("Homework 4")
        assert any(record.levelname == "ERROR" for record in caplog.records)

    @pytest.mark.assignment_controller_edge
    def test_add_assignment_already_exists(self, controller):
        """Test that add_assignment raises ValueError when assignment already exists."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        with pytest.raises(ValueError, match="already exists"):
            controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), 
                True, 90.0)

    @pytest.mark.assignment_controller_edge
    def test_add_assignment_invalid_category(self, controller):
        """Test that add_assignment raises KeyError when category is not in grade weights."""
        with pytest.raises(KeyError, match="is not in the course grade weights"):
            controller.add_assignment("Homework 1", "", "Homwork", datetime(2026, 1, 12), 
                True, 90.0)

    @pytest.mark.assignment_controller_edge
    def test_edit_title_already_exists(self, controller):
        """Test that edit_title raises ValueError when new title already exists."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        id = controller.get_assignment_id("Homework 1")

        with pytest.raises(ValueError):
            controller.edit_title(id, "Homework 1")

    @pytest.mark.assignment_controller_edge
    def test_edit_title_already_exists_different_case(self, controller):
        """Test that edit_title raises ValueError when new title already 
        exists (case insensitive)."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        id = controller.get_assignment_id("Homework 1")

        with pytest.raises(ValueError):
            controller.edit_title(id, "HOMEWORK 1")

    @pytest.mark.assignment_controller_edge
    def test_edit_title_not_found(self, controller):
        """Test that edit_title raises KeyError when assignment ID not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        with pytest.raises(KeyError):
            controller.edit_title("non-existent-id", "Homework 3")

    @pytest.mark.assignment_controller_edge
    def test_edit_description_not_found(self, controller):
        """Test that edit_description raises KeyError when assignment ID not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        with pytest.raises(KeyError):
            controller.edit_description("non-existent-id", "New description")

    @pytest.mark.assignment_controller_edge
    def test_edit_category_empty(self, controller):
        """Test that edit_category raises ValueError when category is empty."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        id = controller.get_assignment_id("Homework 1")

        with pytest.raises(ValueError, match="non-empty string"):
            controller.edit_category(id, "")

    @pytest.mark.assignment_controller_edge
    def test_edit_category_whitespace(self, controller):
        """Test that edit_category raises ValueError when category is whitespace."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        id = controller.get_assignment_id("Homework 1")

        with pytest.raises(ValueError, match="non-empty string"):
            controller.edit_category(id, "   ")

    @pytest.mark.assignment_controller_edge
    def test_edit_category_not_found(self, controller):
        """Test that edit_category raises KeyError when assignment ID not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        with pytest.raises(KeyError):
            controller.edit_category("non-existent-id", "Midterm")

    @pytest.mark.assignment_controller_edge
    def test_edit_category_invalid(self, controller):
        """Test that edit_category raises ValueError when category is not in grade weights."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        id = controller.get_assignment_id("Homework 1")

        with pytest.raises(ValueError, match="is not in the course grade weights"):
            controller.edit_category(id, "Quiz")

    @pytest.mark.assignment_controller_edge
    def test_edit_due_date_not_found(self, controller):
        """Test that edit_due_date raises KeyError when assignment ID not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)

        with pytest.raises(KeyError):
            controller.edit_due_date("non-existent-id", datetime(2026, 1, 15))

    @pytest.mark.assignment_controller_edge
    def test_add_grade_assignment_not_found(self, controller):
        """Test that add_grade raises KeyError when assignment not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(KeyError):
            controller.add_grade("Homework 3", grade=89.92)

    @pytest.mark.assignment_controller_edge
    def test_add_grade_percentage_out_of_range_low(self, controller):
        """Test that add_grade raises ValueError when grade is below 0."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError):
            controller.add_grade("Homework 1", grade=-2.63)

    @pytest.mark.assignment_controller_edge
    def test_add_grade_percentage_out_of_range_high(self, controller):
        """Test that add_grade raises ValueError when grade is above 150."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError):
            controller.add_grade("Homework 1", grade=162.11)

    @pytest.mark.assignment_controller_edge
    def test_add_grade_percentage_boundary_low(self, controller):
        """Test that add_grade accepts grade at lower boundary (0)."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        controller.add_grade("Homework 1", grade=0.0)

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert math.isclose(selected_assignment.grade, 0.0, abs_tol=1e-9)
        assert selected_assignment.completed is True

    @pytest.mark.assignment_controller_edge
    def test_add_grade_percentage_boundary_high(self, controller):
        """Test that add_grade accepts grade at upper boundary (150)."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        controller.add_grade("Homework 1", grade=150.0)

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert math.isclose(selected_assignment.grade, 150.0, abs_tol=1e-9)
        assert selected_assignment.completed is True

    @pytest.mark.assignment_controller_edge
    def test_add_grade_points_out_of_range_low(self, controller):
        """Test that add_grade raises ValueError when points grade is below 0."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError):
            controller.add_grade("Homework 1", points_earned=-12, total_points=20)

    @pytest.mark.assignment_controller_edge
    def test_add_grade_points_out_of_range_high(self, controller):
        """Test that add_grade raises ValueError when points grade is above 150."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError):
            controller.add_grade("Homework 1", points_earned=40, total_points=20)

    @pytest.mark.assignment_controller_edge
    def test_add_grade_points_boundary_low(self, controller):
        """Test that add_grade accepts points grade at lower boundary (0)."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        controller.add_grade("Homework 1", points_earned=0, total_points=20)

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert math.isclose(selected_assignment.grade, 0.0, abs_tol=1e-9)
        assert selected_assignment.completed is True

    @pytest.mark.assignment_controller_edge
    def test_add_grade_points_boundary_high(self, controller):
        """Test that add_grade accepts points grade at upper boundary (150)."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        controller.add_grade("Homework 1", points_earned=30, total_points=20)

        selected_assignment = controller.find_assignment("Homework 1")
        assert selected_assignment.title == "Homework 1"
        assert math.isclose(selected_assignment.grade, 150.0, abs_tol=1e-9)
        assert selected_assignment.completed is True

    @pytest.mark.assignment_controller_edge
    def test_add_grade_points_negative_divisor(self, controller):
        """Test that add_grade raises ValueError when total_points is negative."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError):
            controller.add_grade("Homework 1", points_earned=5, total_points=-20)

    @pytest.mark.assignment_controller_edge
    def test_add_grade_points_division_by_zero(self, controller):
        """Test that add_grade raises ValueError when total_points is zero."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError):
            controller.add_grade("Homework 1", points_earned=20, total_points=0)

    @pytest.mark.assignment_controller_edge
    def test_add_grade_no_parameters(self, controller):
        """Test that add_grade raises ValueError when neither grade nor points are provided."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError, match="Either grade or"):
            controller.add_grade("Homework 1")

    @pytest.mark.assignment_controller_edge
    def test_add_grade_partial_points(self, controller):
        """Test that add_grade requires both points values together."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(ValueError, match="Both points_earned and total_points"):
            controller.add_grade("Homework 1", points_earned=5)

    @pytest.mark.assignment_controller_edge
    def test_remove_grade_assignment_not_found(self, controller):
        """Test that remove_grade raises KeyError when assignment not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), False, 0.0)

        with pytest.raises(KeyError):
            controller.remove_grade("Homework 3")

    @pytest.mark.assignment_controller_edge
    def test_remove_assignment_not_found(self, controller):
        """Test that remove_assignment raises KeyError when assignment not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        controller.add_assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)

        with pytest.raises(KeyError):
            controller.remove_assignment("Homework 4")

    @pytest.mark.assignment_controller_edge
    def test_find_assignment_not_found(self, controller):
        """Test that find_assignment raises KeyError when assignment not found."""
        controller.add_assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        controller.add_assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)

        with pytest.raises(KeyError):
            controller.find_assignment("Homework 4")

    @pytest.mark.assignment_controller_smoke
    def test_initialize_indexes_from_term(self, course):
        """Test that AssignmentController initializes indexes from existing assignments 
        in course."""
        # Add assignments directly to the course (simulating existing data)
        assignment1 = Assignment("Homework 1", "", "Homework", datetime(2026, 1, 12), True, 90.0)
        assignment2 = Assignment("Homework 2", "Functions and variables", "Homework", 
            datetime(2026, 1, 22), False, 0.0)
        
        course.add_assignment(assignment1)
        course.add_assignment(assignment2)
        
        # Create controller - should initialize indexes from existing assignments
        controller = AssignmentController(course)
        
        # Verify indexes are populated
        assert len(controller.get_assignment_list()) == 2
        assert controller.get_assignment_id("Homework 1") == assignment1.id
        assert controller.get_assignment_id("Homework 2") == assignment2.id


class TestCourseController:
    """Test suite for CourseController."""

    @pytest.fixture
    def term(self) -> Term:
        """Create a sample Term for testing.
        
        Returns:
            Term: A sample Term with default values.
        """
        return Term(
            "Fall 2025",
            datetime(2025, 8, 15),
            datetime(2025, 12, 17),
            False
        )

    @pytest.fixture
    def controller(self, term: Term) -> CourseController:
        """Create a CourseController instance for testing.
        
        Args:
            term: A sample Term instance.
            
        Returns:
            CourseController: A fresh CourseController instance.
        """
        return CourseController(term)

    @pytest.fixture
    def sample_course(self) -> Course:
        """Create a sample Course for testing.
        
        Returns:
            Course: A sample Course with default values.
        """
        return Course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

    @pytest.mark.course_controller_smoke
    def test_course_order_getter(self, controller):
        """Test that course_order getter returns correct order."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        course_order = controller.course_order
        assert len(course_order) == 2

        # Verify the order matches the order courses were added
        id1 = controller.get_course_id("Calculus I")
        id2 = controller.get_course_id("Physics I")
        assert course_order[0] == id1
        assert course_order[1] == id2

    @pytest.mark.course_controller_smoke
    def test_get_course_id(self, controller):
        """Test that get_course_id returns a valid UUID."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        id = controller.get_course_id("Calculus I")

        # Check if the ID is in the correct UUID format
        uuid_pattern = r"""
            ^[0-9a-fA-F]{8}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{12}$
        """
        assert re.match(uuid_pattern, id, re.VERBOSE)

    @pytest.mark.course_controller_smoke
    def test_add_course(self, controller):
        """Test adding a course to the controller."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        selected_course = controller.find_course("Calculus I")
        assert selected_course.title == "Calculus I"
        assert selected_course.description == "Introduction to calculus"
        assert selected_course.start_date == datetime(2025, 8, 20)
        assert selected_course.end_date == datetime(2025, 12, 15)
        assert selected_course.num_credits == 4
        assert selected_course.active is True

    @pytest.mark.course_controller_smoke
    def test_edit_title(self, controller):
        """Test editing a course's title."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        id = controller.get_course_id("Calculus I")
        controller.edit_title(id, "Calculus II")

        # Check that title has been edited and title -> id mapping is correct
        selected_course = controller.find_course("Calculus II")
        assert selected_course.title == "Calculus II"
        assert controller.get_course_id("Calculus II") == id

    @pytest.mark.course_controller_smoke
    def test_edit_description(self, controller):
        """Test editing a course's description."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        controller.edit_description(id, "Advanced calculus topics")

        selected_course = controller.find_course("Calculus I")
        assert selected_course.description == "Advanced calculus topics"

    @pytest.mark.course_controller_smoke
    def test_edit_start_date(self, controller):
        """Test editing a course's start date."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        controller.edit_start_date(id, datetime(2025, 8, 25))

        selected_course = controller.find_course("Calculus I")
        assert selected_course.start_date == datetime(2025, 8, 25)

    @pytest.mark.course_controller_smoke
    def test_edit_end_date(self, controller):
        """Test editing a course's end date."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        controller.edit_end_date(id, datetime(2025, 12, 20))

        selected_course = controller.find_course("Calculus I")
        assert selected_course.end_date == datetime(2025, 12, 20)

    @pytest.mark.course_controller_smoke
    def test_edit_num_credits(self, controller):
        """Test editing a course's number of credits."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        controller.edit_num_credits(id, 3)

        selected_course = controller.find_course("Calculus I")
        assert selected_course.num_credits == 3

    @pytest.mark.course_controller_smoke
    def test_edit_active(self, controller):
        """Test editing a course's active status."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        controller.edit_active(id, False)

        selected_course = controller.find_course("Calculus I")
        assert selected_course.active is False

    @pytest.mark.course_controller_smoke
    def test_remove_course(self, controller):
        """Test removing a course from the controller."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        controller.remove_course("Calculus I")

        course_order = controller.course_order
        assert len(course_order) == 1

        # Raise KeyError since the course is not in the list
        with pytest.raises(KeyError):
            controller.get_course_id("Calculus I")

        id2 = controller.get_course_id("Physics I")
        assert id2 in course_order

    @pytest.mark.course_controller_smoke
    def test_find_course(self, controller):
        """Test finding a course by title."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        selected_course = controller.find_course("Physics I")
        assert selected_course.title == "Physics I"
        assert selected_course.description == "Introduction to physics"
        assert selected_course.start_date == datetime(2025, 8, 20)
        assert selected_course.end_date == datetime(2025, 12, 15)
        assert selected_course.num_credits == 4
        assert selected_course.active is True

    @pytest.mark.course_controller_smoke
    def test_select_course(self, controller):
        """Test selecting a course by title."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        controller.select_course("Calculus I")

        assert controller.active_course.title == "Calculus I"
        assert controller.active_course.description == "Introduction to calculus"
        assert controller.active_course.start_date == datetime(2025, 8, 20)
        assert controller.active_course.end_date == datetime(2025, 12, 15)
        assert controller.active_course.num_credits == 4
        assert controller.active_course.active is True

    @pytest.mark.course_controller_smoke
    def test_active_course_property(self, controller):
        """Test that active_course property returns the selected course."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.select_course("Calculus I")

        active_course = controller.active_course
        assert active_course.title == "Calculus I"

    @pytest.mark.course_controller_smoke
    def test_assignment_controller_property(self, controller):
        """Test that assignment_controller property returns AssignmentController 
        when course is selected.
        """
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.select_course("Calculus I")

        assignment_controller = controller.assignment_controller
        assert assignment_controller is not None

    @pytest.mark.course_controller_edge
    def test_course_order_getter_empty(self, controller):
        """Test that course_order getter returns empty tuple when no courses exist."""
        course_order = controller.course_order
        assert len(course_order) == 0

    @pytest.mark.course_controller_edge
    def test_get_course_id_not_found(self, controller):
        """Test that get_course_id raises KeyError when course not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        with pytest.raises(KeyError, match="not found"):
            controller.get_course_id("Physics I")

    @pytest.mark.course_controller_edge
    def test_lookup_not_found_logs_error(self, controller, caplog):
        """Test that a missing course lookup logs an error."""
        caplog.set_level(logging.WARNING)
        with pytest.raises(KeyError, match="not found"):
            controller.get_course_id("Physics I")
        assert any(record.levelname == "ERROR" for record in caplog.records)

    @pytest.mark.course_controller_edge
    def test_add_course_already_exists(self, controller):
        """Test that add_course raises ValueError when course already exists."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(ValueError, match="already exists"):
            controller.add_course(
                "Calculus I",
                "Introduction to calculus",
                datetime(2025, 8, 20),
                datetime(2025, 12, 15),
                4,
                True
            )

    @pytest.mark.course_controller_edge
    def test_add_course_already_exists_different_case(self, controller):
        """Test that add_course raises ValueError when course already exists (case insensitive)."""
        controller.add_course(
            "CALCULUS I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(ValueError, match="already exists"):
            controller.add_course(
                "calculus i",
                "Introduction to calculus",
                datetime(2025, 8, 20),
                datetime(2025, 12, 15),
                4,
                True
            )

    @pytest.mark.course_controller_edge
    def test_edit_title_already_exists(self, controller):
        """Test that edit_title raises ValueError when new title already exists."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        
        with pytest.raises(ValueError, match="already exists"):
            controller.edit_title(id, "Physics I")

    @pytest.mark.course_controller_edge
    def test_edit_title_already_exists_different_case(self, controller):
        """Test that edit_title raises ValueError when new title already 
        exists (case insensitive).
        """
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        
        with pytest.raises(ValueError, match="already exists"):
            controller.edit_title(id, "PHYSICS I")

    @pytest.mark.course_controller_edge
    def test_edit_title_not_found(self, controller):
        """Test that edit_title raises KeyError when course ID not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(KeyError):
            controller.edit_title("non-existent-id", "Calculus II")

    @pytest.mark.course_controller_edge
    def test_edit_description_not_found(self, controller):
        """Test that edit_description raises KeyError when course ID not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(KeyError):
            controller.edit_description("non-existent-id", "New description")

    @pytest.mark.course_controller_edge
    def test_edit_start_date_not_found(self, controller):
        """Test that edit_start_date raises KeyError when course ID not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(KeyError):
            controller.edit_start_date("non-existent-id", datetime(2025, 8, 25))

    @pytest.mark.course_controller_edge
    def test_edit_end_date_not_found(self, controller):
        """Test that edit_end_date raises KeyError when course ID not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(KeyError):
            controller.edit_end_date("non-existent-id", datetime(2025, 12, 20))

    @pytest.mark.course_controller_edge
    def test_edit_num_credits_not_found(self, controller):
        """Test that edit_num_credits raises KeyError when course ID not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(KeyError):
            controller.edit_num_credits("non-existent-id", 3)

    @pytest.mark.course_controller_edge
    def test_edit_num_credits_negative(self, controller):
        """Test that edit_num_credits raises ValueError when credits are negative."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(ValueError, match="greater than or equal to 0"):
            controller.edit_num_credits(controller.course_order[0], -1)

    @pytest.mark.course_controller_edge
    def test_edit_num_credits_zero(self, controller):
        """Test that edit_num_credits runs successfully when credits are zero."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        controller.edit_num_credits(controller.course_order[0], 0)

    @pytest.mark.course_controller_edge
    def test_edit_active_not_found(self, controller):
        """Test that edit_active raises KeyError when course ID not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        with pytest.raises(KeyError):
            controller.edit_active("non-existent-id", False)

    @pytest.mark.course_controller_edge
    def test_edit_start_date_invalid_order(self, controller):
        """Test that edit_start_date raises ValueError when new start date is after end date."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        
        with pytest.raises(ValueError, match="Course start date cannot be after the end date"):
            controller.edit_start_date(id, datetime(2025, 12, 20))

    @pytest.mark.course_controller_edge
    def test_edit_end_date_invalid_order(self, controller):
        """Test that edit_end_date raises ValueError when new end date is before start date."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        
        with pytest.raises(ValueError, match="Course end date cannot be before the start date"):
            controller.edit_end_date(id, datetime(2025, 8, 15))

    @pytest.mark.course_controller_edge
    def test_edit_title_same_title(self, controller):
        """Test that edit_title allows editing a course to its own title (self-assignment)."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        id = controller.get_course_id("Calculus I")
        
        # Should not raise ValueError when editing to the same title
        controller.edit_title(id, "Calculus I")
        
        # Verify the course still exists and has the same title
        selected_course = controller.find_course("Calculus I")
        assert selected_course.title == "Calculus I"
        assert controller.get_course_id("Calculus I") == id

    @pytest.mark.course_controller_edge
    def test_remove_course_not_found(self, controller):
        """Test that remove_course raises KeyError when course not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        with pytest.raises(KeyError):
            controller.remove_course("Physics I")

    @pytest.mark.course_controller_edge
    def test_remove_course_case_insensitive(self, controller):
        """Test that remove_course works with case-insensitive title lookup."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        # Should remove the course regardless of case
        controller.remove_course("CALCULUS I")

        course_order = controller.course_order
        assert len(course_order) == 1

        # Verify the course was actually removed
        with pytest.raises(KeyError):
            controller.get_course_id("Calculus I")

        # Verify the other course still exists
        id2 = controller.get_course_id("Physics I")
        assert id2 in course_order

    @pytest.mark.course_controller_edge
    def test_find_course_not_found(self, controller):
        """Test that find_course raises KeyError when course not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        with pytest.raises(KeyError):
            controller.find_course("Physics I")

    @pytest.mark.course_controller_edge
    def test_select_course_not_found(self, controller):
        """Test that select_course raises KeyError when course not found."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        with pytest.raises(KeyError):
            controller.select_course("Physics I")

    @pytest.mark.course_controller_edge
    def test_active_course_property_not_selected(self, controller):
        """Test that active_course property raises ValueError when no course selected."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        with pytest.raises(ValueError, match="No Course selected"):
            _ = controller.active_course

    @pytest.mark.course_controller_edge
    def test_assignment_controller_property_not_selected(self, controller):
        """Test that assignment_controller property raises ValueError when no course selected."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        with pytest.raises(ValueError, match="No Course selected"):
            _ = controller.assignment_controller

    @pytest.mark.course_controller_edge
    def test_remove_active_course(self, controller):
        """Test that removing the active course clears active_course."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        controller.select_course("Calculus I")
        assert controller.active_course is not None
        
        controller.remove_course("Calculus I")
        
        with pytest.raises(ValueError, match="No Course selected"):
            _ = controller.active_course

    @pytest.mark.course_controller_edge
    def test_course_order_preserved_after_removal(self, controller):
        """Test that course_order is correctly updated after course removal."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        controller.add_course(
            "Chemistry I",
            "Introduction to chemistry",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        initial_order = controller.course_order
        assert len(initial_order) == 3
        
        controller.remove_course("Physics I")
        
        new_order = controller.course_order
        assert len(new_order) == 2
        
        # Verify the remaining courses are in the correct order
        id1 = controller.get_course_id("Calculus I")
        id3 = controller.get_course_id("Chemistry I")
        assert new_order[0] == id1
        assert new_order[1] == id3

    @pytest.mark.course_controller_edge
    def test_multiple_courses_case_insensitive_lookup(self, controller):
        """Test that course lookup is case-insensitive."""
        controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        # Should find the course regardless of case
        id_upper = controller.get_course_id("CALCULUS I")
        id_lower = controller.get_course_id("calculus i")
        id_mixed = controller.get_course_id("CaLcUlUs I")
        
        assert id_upper == id_lower == id_mixed

    @pytest.mark.course_controller_edge
    def test_initialize_indexes_from_term(self, term):
        """Test that CourseController initializes indexes from existing courses in term."""
        # Add courses directly to the term (simulating existing data)
        course1 = Course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        course2 = Course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        
        term.add_course(course1)
        term.add_course(course2)
        
        # Create controller - should initialize indexes from existing courses
        controller = CourseController(term)
        
        # Verify indexes are populated
        assert len(controller.course_order) == 2
        assert controller.get_course_id("Calculus I") == course1.id
        assert controller.get_course_id("Physics I") == course2.id


class TestTermController:
    """Test suite for TermController."""

    @pytest.fixture
    def controller(self) -> TermController:
        """Create a TermController instance for testing.
        
        Returns:
            TermController: A fresh TermController instance.
        """
        return TermController()

    @pytest.fixture
    def sample_term(self) -> Term:
        """Create a sample Term for testing.
        
        Returns:
            Term: A sample Term with default values.
        """
        return Term(
            "Fall 2025",
            datetime(2025, 8, 15),
            datetime(2025, 12, 17),
            False
        )

    @pytest.mark.term_controller_smoke
    def test_term_list_getter(self, controller):
        """Test that term_list getter returns correct terms."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        term_list = controller.term_list
        assert len(term_list) == 2

        # Check if both added terms are in the list
        id1 = controller.get_term_id("Fall 2025")
        assert id1 in term_list

        id2 = controller.get_term_id("Spring 2026")
        assert id2 in term_list

    @pytest.mark.term_controller_smoke
    def test_term_id_getter(self, controller):
        """Test that get_term_id returns a valid UUID."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        id = controller.get_term_id("Fall 2025")

        # Check if the ID is in the correct UUID format
        uuid_pattern = r"""
            ^[0-9a-fA-F]{8}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{4}
            -[0-9a-fA-F]{12}$
        """
        assert re.match(uuid_pattern, id, re.VERBOSE)

    @pytest.mark.term_controller_smoke
    def test_term_order_getter(self, controller):
        """Test that term_order getter returns correct order."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        term_order = controller.term_order
        assert len(term_order) == 2

        # Verify the order matches the order terms were added
        id1 = controller.get_term_id("Fall 2025")
        id2 = controller.get_term_id("Spring 2026")
        assert term_order[0] == id1
        assert term_order[1] == id2

    @pytest.mark.term_controller_smoke
    def test_add_term(self, controller):
        """Test adding a term to the controller."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

        selected_term = controller.find_term("Fall 2025")
        assert selected_term.title == "Fall 2025"
        assert selected_term.start_date == datetime(2025, 8, 15)
        assert selected_term.end_date == datetime(2025, 12, 17)
        assert selected_term.active is False

    @pytest.mark.term_controller_smoke
    def test_edit_title(self, controller):
        """Test editing a term's title."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

        id = controller.get_term_id("Fall 2025")
        controller.edit_title(id, "Winter 2026")

        # Check that title has been edited and title -> id mapping is correct
        selected_term = controller.find_term("Winter 2026")
        assert selected_term.title == "Winter 2026"
        assert controller.get_term_id("Winter 2026") == id

    @pytest.mark.term_controller_smoke
    def test_edit_start_date(self, controller):
        """Test editing a term's start date."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        id = controller.get_term_id("Fall 2025")
        controller.edit_start_date(id, datetime(2025, 8, 20))

        selected_term = controller.find_term("Fall 2025")
        assert selected_term.start_date == datetime(2025, 8, 20)

    @pytest.mark.term_controller_smoke
    def test_edit_end_date(self, controller):
        """Test editing a term's end date."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        id = controller.get_term_id("Fall 2025")
        controller.edit_end_date(id, datetime(2025, 12, 20))

        selected_term = controller.find_term("Fall 2025")
        assert selected_term.end_date == datetime(2025, 12, 20)

    @pytest.mark.term_controller_smoke
    def test_edit_active(self, controller):
        """Test editing a term's active status."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        id = controller.get_term_id("Fall 2025")
        controller.edit_active(id, True)

        selected_term = controller.find_term("Fall 2025")
        assert selected_term.active is True

    @pytest.mark.term_controller_smoke
    def test_remove_term(self, controller):
        """Test removing a term from the controller."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        controller.remove_term("Fall 2025")

        term_list = controller.term_list
        assert len(term_list) == 1

        # Raise KeyError since the term is not in the list
        with pytest.raises(KeyError):
            controller.get_term_id("Fall 2025")

        id2 = controller.get_term_id("Spring 2026")
        assert id2 in term_list

    @pytest.mark.term_controller_smoke
    def test_find_term(self, controller):
        """Test finding a term by title."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        selected_term = controller.find_term("Spring 2026")
        assert selected_term.title == "Spring 2026"
        assert selected_term.start_date == datetime(2026, 1, 2)
        assert selected_term.end_date == datetime(2026, 5, 24)
        assert selected_term.active is True

    @pytest.mark.term_controller_smoke
    def test_select_term(self, controller):
        """Test selecting a term by title."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

        controller.select_term("Fall 2025")

        assert controller.active_term.title == "Fall 2025"
        assert controller.active_term.start_date == datetime(2025, 8, 15)
        assert controller.active_term.end_date == datetime(2025, 12, 17)
        assert controller.active_term.active is False

    @pytest.mark.term_controller_smoke
    def test_active_term_property(self, controller):
        """Test that active_term property returns the selected term."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.select_term("Fall 2025")

        active_term = controller.active_term
        assert active_term.title == "Fall 2025"

    @pytest.mark.term_controller_smoke
    def test_course_controller_property(self, controller):
        """Test that course_controller property returns CourseController when term is selected."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.select_term("Fall 2025")

        course_controller = controller.course_controller
        assert course_controller is not None

    @pytest.mark.term_controller_edge
    def test_term_list_getter_empty(self, controller):
        """Test that term_list getter returns empty dict when no terms exist."""
        term_list = controller.term_list
        assert len(term_list) == 0

    @pytest.mark.term_controller_edge
    def test_term_order_getter_empty(self, controller):
        """Test that term_order getter returns empty tuple when no terms exist."""
        term_order = controller.term_order
        assert len(term_order) == 0

    @pytest.mark.term_controller_edge
    def test_term_id_getter_not_found(self, controller):
        """Test that get_term_id raises KeyError when term not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        with pytest.raises(KeyError, match="Term with title 'Fall 2026' not found"):
            controller.get_term_id("Fall 2026")

    @pytest.mark.term_controller_edge
    def test_lookup_not_found_logs_error(self, controller, caplog):
        """Test that a missing term lookup logs an error."""
        caplog.set_level(logging.WARNING)
        with pytest.raises(KeyError, match="not found"):
            controller.get_term_id("Fall 2026")
        assert any(record.levelname == "ERROR" for record in caplog.records)

    @pytest.mark.term_controller_edge
    def test_add_term_already_exists(self, controller):
        """Test that add_term raises ValueError when term already exists."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        with pytest.raises(ValueError, match="Term with title 'Fall 2025' already exists"):
            controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

    @pytest.mark.term_controller_edge
    def test_add_term_already_exists_different_case(self, controller):
        """Test that add_term raises ValueError when term already exists (case insensitive)."""
        controller.add_term("FALL 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        with pytest.raises(ValueError, match="Term with title 'fall 2025' already exists"):
            controller.add_term("fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

    @pytest.mark.term_controller_edge
    def test_edit_title_already_exists(self, controller):
        """Test that edit_title raises ValueError when new title already exists."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)
        
        id = controller.get_term_id("Fall 2025")
        
        with pytest.raises(ValueError, match="Term with title 'Spring 2026' already exists"):
            controller.edit_title(id, "Spring 2026")

    @pytest.mark.term_controller_edge
    def test_edit_title_already_exists_different_case(self, controller):
        """Test that edit_title raises ValueError when new title already 
        exists (case insensitive).
        """
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)
        
        id = controller.get_term_id("Fall 2025")
        
        with pytest.raises(ValueError, match="Term with title 'SPRING 2026' already exists"):
            controller.edit_title(id, "SPRING 2026")

    @pytest.mark.term_controller_edge
    def test_edit_title_not_found(self, controller):
        """Test that edit_title raises KeyError when term ID not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        with pytest.raises(KeyError, match="Term with ID 'non-existent-id' not found"):
            controller.edit_title("non-existent-id", "Winter 2026")

    @pytest.mark.term_controller_edge
    def test_edit_start_date_not_found(self, controller):
        """Test that edit_start_date raises KeyError when term ID not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        with pytest.raises(KeyError, match="Term with ID 'non-existent-id' not found"):
            controller.edit_start_date("non-existent-id", datetime(2025, 8, 20))

    @pytest.mark.term_controller_edge
    def test_edit_end_date_not_found(self, controller):
        """Test that edit_end_date raises KeyError when term ID not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        with pytest.raises(KeyError, match="Term with ID 'non-existent-id' not found"):
            controller.edit_end_date("non-existent-id", datetime(2025, 12, 20))

    @pytest.mark.term_controller_edge
    def test_edit_active_not_found(self, controller):
        """Test that edit_active raises KeyError when term ID not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        with pytest.raises(KeyError, match="Term with ID 'non-existent-id' not found"):
            controller.edit_active("non-existent-id", True)

    @pytest.mark.term_controller_edge
    def test_edit_start_date_invalid_order(self, controller):
        """Test that edit_start_date raises ValueError when new start date is after end date."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        id = controller.get_term_id("Fall 2025")
        
        with pytest.raises(ValueError, match="Term start date cannot be after the end date"):
            controller.edit_start_date(id, datetime(2025, 12, 20))

    @pytest.mark.term_controller_edge
    def test_edit_end_date_invalid_order(self, controller):
        """Test that edit_end_date raises ValueError when new end date is before start date."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        id = controller.get_term_id("Fall 2025")
        
        with pytest.raises(ValueError, match="Term end date cannot be before the start date"):
            controller.edit_end_date(id, datetime(2025, 8, 10))

    @pytest.mark.term_controller_edge
    def test_edit_start_date_invalid_order_logs_warning_and_error(self, controller, caplog):
        """Test invalid date order logs warning for caught error and error for raise."""
        caplog.set_level(logging.WARNING)
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        id = controller.get_term_id("Fall 2025")

        with pytest.raises(ValueError, match="Term start date cannot be after the end date"):
            controller.edit_start_date(id, datetime(2025, 12, 20))

        assert any(record.levelname == "WARNING" for record in caplog.records)
        assert any(record.levelname == "ERROR" for record in caplog.records)

    @pytest.mark.term_controller_edge
    def test_edit_title_same_title(self, controller):
        """Test that edit_title allows editing a term to its own title (self-assignment)."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        id = controller.get_term_id("Fall 2025")
        
        # Should not raise ValueError when editing to the same title
        controller.edit_title(id, "Fall 2025")
        
        # Verify the term still exists and has the same title
        selected_term = controller.find_term("Fall 2025")
        assert selected_term.title == "Fall 2025"
        assert controller.get_term_id("Fall 2025") == id

    @pytest.mark.term_controller_edge
    def test_remove_term_not_found(self, controller):
        """Test that remove_term raises KeyError when term not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        with pytest.raises(KeyError, match="Term with title 'Fall 2026' not found"):
            controller.remove_term("Fall 2026")

    @pytest.mark.term_controller_edge
    def test_remove_term_case_insensitive(self, controller):
        """Test that remove_term works with case-insensitive title lookup."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        # Should remove the term regardless of case
        controller.remove_term("FALL 2025")

        term_list = controller.term_list
        assert len(term_list) == 1

        # Verify the term was actually removed
        with pytest.raises(KeyError):
            controller.get_term_id("Fall 2025")

        # Verify the other term still exists
        id2 = controller.get_term_id("Spring 2026")
        assert id2 in term_list

    @pytest.mark.term_controller_edge
    def test_find_term_not_found(self, controller):
        """Test that find_term raises KeyError when term not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        with pytest.raises(KeyError, match="Term with title 'Fall 2026' not found"):
            controller.find_term("Fall 2026")

    @pytest.mark.term_controller_edge
    def test_select_term_not_found(self, controller):
        """Test that select_term raises ValueError when term not found."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

        with pytest.raises(KeyError, match="Term with title 'Fall 2026' not found"):
            controller.select_term("Fall 2026")

    @pytest.mark.term_controller_edge
    def test_active_term_property_not_selected(self, controller):
        """Test that active_term property raises ValueError when no term selected."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

        with pytest.raises(ValueError, match="No Term selected"):
            _ = controller.active_term

    @pytest.mark.term_controller_edge
    def test_course_controller_property_not_selected(self, controller):
        """Test that course_controller property raises ValueError when no term selected."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)

        with pytest.raises(ValueError, match="No Term selected"):
            _ = controller.course_controller

    @pytest.mark.term_controller_edge
    def test_remove_active_term(self, controller):
        """Test that removing the active term clears active_term and course_controller."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)
        
        controller.select_term("Fall 2025")
        assert controller.active_term is not None
        assert controller.course_controller is not None
        
        controller.remove_term("Fall 2025")
        
        with pytest.raises(ValueError, match="No Term selected"):
            _ = controller.active_term
        
        with pytest.raises(ValueError, match="No Term selected"):
            _ = controller.course_controller

    @pytest.mark.term_controller_edge
    def test_term_order_preserved_after_removal(self, controller):
        """Test that term_order is correctly updated after term removal."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)
        controller.add_term("Summer 2026", datetime(2026, 6, 1), datetime(2026, 8, 15), False)
        
        initial_order = controller.term_order
        assert len(initial_order) == 3
        
        controller.remove_term("Spring 2026")
        
        new_order = controller.term_order
        assert len(new_order) == 2
        
        # Verify the remaining terms are in the correct order
        id1 = controller.get_term_id("Fall 2025")
        id3 = controller.get_term_id("Summer 2026")
        assert new_order[0] == id1
        assert new_order[1] == id3

    @pytest.mark.term_controller_edge
    def test_multiple_terms_case_insensitive_lookup(self, controller):
        """Test that term lookup is case-insensitive."""
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        
        # Should find the term regardless of case
        id_upper = controller.get_term_id("FALL 2025")
        id_lower = controller.get_term_id("fall 2025")
        id_mixed = controller.get_term_id("FaLl 2025")
        
        assert id_upper == id_lower == id_mixed

    @pytest.mark.term_controller_edge
    def test_term_reselection_preserves_course_state(self, controller):
        """Test that reselecting a term preserves course controller state.
        
        This test addresses the bug where course indexes were lost when
        reselecting a term, causing course lookup, selection, removal,
        and ordering to fail despite courses remaining in Term.course_list.
        """
        controller.add_term("Fall 2025", datetime(2025, 8, 15), datetime(2025, 12, 17), False)
        controller.add_term("Spring 2026", datetime(2026, 1, 2), datetime(2026, 5, 24), True)

        # Select first term and add a course
        controller.select_term("Fall 2025")
        first_course_controller = controller.course_controller
        first_course_controller.add_course(
            "Calculus I",
            "Introduction to calculus",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )
        first_course_controller.add_course(
            "Physics I",
            "Introduction to physics",
            datetime(2025, 8, 20),
            datetime(2025, 12, 15),
            4,
            True
        )

        # Select second term
        controller.select_term("Spring 2026")
        second_course_controller = controller.course_controller
        second_course_controller.add_course(
            "Chemistry I",
            "Introduction to chemistry",
            datetime(2026, 1, 5),
            datetime(2026, 5, 20),
            4,
            True
        )

        # Reselect first term - this should restore course controller state
        controller.select_term("Fall 2025")
        restored_course_controller = controller.course_controller

        # Verify that the course controller is a new instance but has restored state
        assert restored_course_controller is not first_course_controller

        # Verify course lookup works
        calculus_id = restored_course_controller.get_course_id("Calculus I")
        physics_id = restored_course_controller.get_course_id("Physics I")

        # Verify course selection works
        restored_course_controller.select_course("Calculus I")
        assert restored_course_controller.active_course.title == "Calculus I"

        # Verify course order is preserved
        course_order = restored_course_controller.course_order
        assert len(course_order) == 2
        assert course_order[0] == calculus_id
        assert course_order[1] == physics_id

        # Verify course removal works
        restored_course_controller.remove_course("Physics I")
        with pytest.raises(KeyError):
            restored_course_controller.get_course_id("Physics I")

        # Verify the course was actually removed from the term
        assert len(restored_course_controller.course_order) == 1
