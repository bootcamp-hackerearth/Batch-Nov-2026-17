"""Small OOP hierarchy used by the domain models."""
from abc import ABC, abstractmethod

class Identified(ABC):
    """Abstract base class for records with a stable identifier."""
    def __init__(self, record_id: str) -> None:
        self.record_id = record_id

    @property
    def id(self) -> str:
        return self.record_id

    @abstractmethod
    def summary(self) -> str:
        """Return a short human-readable description."""

    def __str__(self) -> str:
        return self.summary()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Identified):
            return NotImplemented
        return type(self) is type(other) and self.record_id == other.record_id
