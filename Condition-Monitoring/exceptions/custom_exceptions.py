"""Domain-specific exceptions used to explain business-rule failures."""

class MaintenanceError(Exception):
    """Base exception for this application."""

class ValidationError(MaintenanceError):
    """Raised when incoming data is invalid."""

class DuplicateRecordError(MaintenanceError):
    """Raised when a record identifier already exists."""

class BusinessRuleError(MaintenanceError):
    """Raised when an operation violates a business rule."""

class StorageError(MaintenanceError):
    """Raised when project data cannot be read or written."""
