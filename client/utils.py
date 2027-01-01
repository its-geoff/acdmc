# Standard library imports
import uuid
from datetime import datetime
from typing import NoReturn

from dateutil.relativedelta import relativedelta

from logging_config import get_logger

logger = get_logger()


def default_start_date() -> datetime:
    """Return today's date at midnight.

    Returns:
        Today at 00:00 as a datetime.
    """
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)


def default_end_date(start_date: datetime) -> datetime:
    """Return the default end date, four months after the start date.

    Args:
        start_date: The start date.

    Returns:
        The start date plus four months.
    """
    return start_date + relativedelta(months=4)


def generate_uuid() -> str:
    """Generates a unique ID across all objects and classes.

    Returns:
        str: A UUID v4 string.
    """
    return str(uuid.uuid4())


def raise_validation_error(message: str) -> NoReturn:
    """Log an uncaught validation error and raise it as a ValueError.

    Args:
        message: The validation error message.
    """
    logger.error("%s", message)
    raise ValueError(message)


def raise_key_error(message: str) -> NoReturn:
    """Log an uncaught lookup error and raise it as a KeyError.

    Args:
        message: The lookup error message.
    """
    logger.error("%s", message)
    raise KeyError(message)


def validate_req_string(value: str, label: str, *, log_error: bool = False) -> str:
    """Checks if a required string is valid. A string is considered valid if it is
    not empty and not entirely whitespace. Returns the validated string.

    Args:
        value: The string to validate.
        label: The label of the string.
        log_error: Whether to log the validation failure as an uncaught error.

    Returns:
        str: The valid string.

    Raises:
        ValueError: If the string is empty or is only whitespace.
    """
    if not isinstance(value, str) or not value or value.isspace():
        message = f"{label} must be a non-empty string and cannot contain only whitespace."
        if log_error:
            raise_validation_error(message)
        raise ValueError(message)

    return value


def validate_grade_percentage(grade_percentage: float) -> float:
    """Checks if a grade percentage is valid. A grade percentage is valid if it is
    numeric and between 0 and 150. Returns the validated grade percentage.

    Args:
        grade_percentage: The grade percentage to validate.

    Returns:
        float: The validated grade percentage.

    Raises:
        ValueError: If the grade percentage is not numeric or not between 0 and 150.
    """
    try:
        in_range = 0.0 <= grade_percentage <= 150.0
    except TypeError:
        logger.warning("Grade percentage must be numeric; got %s", type(grade_percentage).__name__)
        raise_validation_error("Grade percentage must be a number between 0 and 150.")

    if not in_range:
        raise_validation_error(
            f"Grade percentage must be between 0 and 150; got {grade_percentage}."
        )

    return grade_percentage


def validate_grade(grade: float) -> float:
    """Checks if a grade is valid. A grade is valid if it is between 0 and 150. Returns the
    validated grade.

    Args:
        grade: The grade to validate.

    Returns:
        float: The validated grade.

    Raises:
        ValueError: If the grade is not between 0 and 150.
    """
    return validate_grade_percentage(grade)


def validate_date_order(start_date: datetime, end_date: datetime) -> None:
    """Checks if the start date is before the end date. Raises an error if the date order
    is invalid.

    Args:
        start_date: The start date of an object.
        end_date: The end date of an object.

    Raises:
        ValueError: If the end date is before the start date.
    """
    dates = [start_date, end_date]

    if dates != sorted(dates):
        raise ValueError("End date cannot be before start date.")


def validate_date_order_message(
    start_date: datetime, end_date: datetime, *, entity: str, message: str
) -> None:
    """Validate date order and raise an entity-specific error on failure.

    Args:
        start_date: The start date to validate.
        end_date: The end date to validate.
        entity: The entity name used in the warning log.
        message: The validation error message to raise.

    Raises:
        TypeError: If the dates cannot be compared, such as mixed naive and
            timezone-aware datetimes.
        ValueError: If the date order is invalid.
    """
    try:
        validate_date_order(start_date, end_date)
    except TypeError as e:
        logger.error("Invalid %s date types: %s", entity, e)
        raise
    except ValueError as e:
        logger.warning("Invalid %s date order: %s", entity, e)
        raise_validation_error(message)


def bool_to_string(value: bool) -> str:
    """Converts bool value into a string for output.

    Args:
        value: The boolean to convert.

    Returns:
        str: The converted form of the boolean.
    """
    if value:
        return "Yes"
    else:
        return "No"
