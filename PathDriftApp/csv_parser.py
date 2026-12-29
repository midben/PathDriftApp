import csv
import math
from collections.abc import Iterable, Iterator
from .errors import CSVvalidationError
from .models import Position, RowError

pos_columns = ("x", "y", "z", "rx", "ry", "rz")
req_columns = ("id", "index", "x", "y", "z", "rx", "ry", "rz")

def parse_pos(lines: Iterable[str]) -> Iterator[Position | RowError]:
    reader = csv.DictReader(lines)
    try:
        reader.fieldnames = [name.strip().lower() for name in reader.fieldnames or []]
        missing_columns = [col for col in req_columns if col not in reader.fieldnames]
        if missing_columns:
            raise CSVvalidationError(f"Missing required columns: {', '.join(missing_columns)}")

        for row in reader:
            try:
                yield parse_row(row)
            except ValueError as e:
                yield RowError(line=reader.line_num, message=str(e))
    except (csv.Error, UnicodeDecodeError) as e:
        raise CSVvalidationError(f"Error reading CSV file: {str(e)}")

def parse_row(row: dict[str, str | None]) -> Position:
    path_id = (row["id"] or "").strip()
    if not path_id:
        raise ValueError("Missing 'id' value")
    try:
        index = int(row["index"] or "")
    except ValueError:
        raise ValueError(f"Invalid integer in column 'index': {row['index']}")
    return Position(path_id, index, *(number(row, col) for col in pos_columns))

def number(row:dict[str, str | None], column:str) -> float:
    try:
        value = float(row[column] or "")
    except ValueError:
        raise ValueError(f"Invalid number in column '{column}': {row[column]}")
    if not math.isfinite(value):
        raise ValueError(f"Non-finite number in column '{column}': {row[column]}")
    return value