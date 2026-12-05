"""Custom exceptions for the condition monitoring project (Day 12 / Day 14)."""


class ConditionMonitoringError(Exception):
    """Base class for every error raised by this project."""


class InvalidReadingError(ConditionMonitoringError, ValueError):
    """A raw reading cannot be parsed (bad timestamp or non-numeric value)."""


class UnknownSensorError(ConditionMonitoringError, KeyError):
    """A reading refers to a sensor that is not registered (API: 422)."""


class AlertStateError(ConditionMonitoringError, ValueError):
    """An alert is not in the right status for the action (API: 409)."""


class InvalidCriticalityError(ConditionMonitoringError, ValueError):
    """Criticality is not A, B or C."""
