"""Main entry point for the acdmc client."""

import logging
import sys

from controllers.term_controller import TermController
from logging_config import configure_logging
from views.cli_view import CliView


def _run(debug: bool) -> None:
    """Run the application with the requested logging level.

    Args:
        debug: Whether to enable debug logging.
    """
    logger = configure_logging(logging.DEBUG if debug else logging.INFO)

    if debug:
        logger.debug("Starting ACDMC in debug mode")
        logger.info("Debug entry point active")

    controller = TermController()
    view = CliView(controller)
    view.run()


def main() -> None:
    """Start the ACDMC application."""
    _run(debug=False)


def debug_main() -> None:
    """Start the ACDMC application with debug logging enabled."""
    _run(debug=True)


if __name__ == "__main__":
    if "--debug" in sys.argv[1:]:
        debug_main()
    else:
        main()
