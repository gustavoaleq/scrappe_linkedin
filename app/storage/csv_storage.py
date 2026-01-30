import csv
import os
from typing import Iterable

from .base import LeadStorage


class CsvLeadStorage(LeadStorage):
    """Persistência simples em CSV para leads coletados."""

    def __init__(self, filepath: str) -> None:
        self.filepath = filepath
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

    def save(self, leads: Iterable[dict]) -> None:
        leads = list(leads)
        if not leads:
            return

        fieldnames = sorted({key for lead in leads for key in lead.keys()})
        file_exists = os.path.exists(self.filepath)

        with open(self.filepath, "a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            for lead in leads:
                writer.writerow(lead)
