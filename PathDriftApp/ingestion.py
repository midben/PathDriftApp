import asyncio
import io
from collections.abc import Iterable
from dataclasses import dataclass
from typing import BinaryIO

from .csv_parser import parse_pos
from .errors import CSVvalidationError
from .models import Position, RowError
from .repository import PathRepository

@dataclass(frozen=True, slots=True)
class IngestionResult:
    loaded: int
    errors: list[RowError]

class IngestionService:
    def __init__(self, repository: PathRepository):
        self.repository = repository

    async def load(self, file: BinaryIO) -> IngestionResult:
        return await asyncio.to_thread(self._load, file)

    def _load(self, file: BinaryIO) -> IngestionResult:
        errors: list[RowError] = []
        loaded=0

        def valid_pos(lines: io.TextIOWrapper) -> Iterable[Position]:
            nonlocal loaded
            for result in parse_pos(lines):
                if isinstance(result, RowError):
                    errors.append(result)
                else:
                    loaded += 1
                    yield result

            if not loaded:
                raise CSVvalidationError("No valid rows found in CSV file")
                

        text = io.TextIOWrapper(file, encoding="utf-8-sig", newline="")
        try:
            self.repository.replace_repo_content(valid_pos(text))
        finally:
            text.detach()    
        return IngestionResult(loaded=loaded, errors=errors)