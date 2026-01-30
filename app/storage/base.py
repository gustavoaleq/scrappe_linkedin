from abc import ABC, abstractmethod
from typing import Iterable


class LeadStorage(ABC):
    """Interface para persistência de leads."""

    @abstractmethod
    def save(self, leads: Iterable[dict]) -> None:
        raise NotImplementedError
