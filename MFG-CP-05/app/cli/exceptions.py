"""Small custom exception used for clear CLI validation feedback."""


class InputValidationError(ValueError):
    """Raised when a user-supplied CLI value does not meet the project contract."""
