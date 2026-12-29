from pathlib import Path

import pytest

from PathDriftApp.csv_parser import parse_pos
from PathDriftApp.errors import CSVvalidationError
from PathDriftApp.models import Position, RowError

HEADER = "ID,Index,X,Y,Z,Rx,Ry,Rz"
GOOD_ROW = "Path_1,0,1.5,2,3,4,5,-6"
SAMPLE_FILE = Path(__file__).parent.parent / "data" / "run1.csv"


def test_valid_row_becomes_position():
    assert list(parse_pos([HEADER, GOOD_ROW])) == [
        Position("Path_1", 0, 1.5, 2.0, 3.0, 4.0, 5.0, -6.0)
    ]


def test_extra_columns_are_ignored():
    result = list(parse_pos([HEADER + ",Ux", GOOD_ROW + ",0"]))
    assert result == [Position("Path_1", 0, 1.5, 2.0, 3.0, 4.0, 5.0, -6.0)]


def test_empty_file_is_rejected():
    with pytest.raises(CSVvalidationError):
        list(parse_pos([]))


def test_missing_columns_are_named_in_order():
    with pytest.raises(CSVvalidationError, match="columns: ry, rz$"):
        list(parse_pos(["ID,Index,X,Y,Z,Rx", "Path_1,0,1,2,3,4"]))


@pytest.mark.parametrize(
    ("bad_row", "message"),
    [
        (",0,1,2,3,4,5,6", "'id'"),
        ("Path_1,1.5,1,2,3,4,5,6", "'index'"),
        ("Path_1,0,abc,2,3,4,5,6", "'x'"),
        ("Path_1,0,1,nan,3,4,5,6", "Non-finite"),
        ("Path_1,0,1,2,3,4,5", "'rz'"),
    ],
    ids=["missing id", "bad index", "bad number", "nan", "short row"],
)
def test_bad_row_is_reported_and_parsing_continues(bad_row, message):
    error, position = parse_pos([HEADER, bad_row, GOOD_ROW])
    assert isinstance(error, RowError)
    assert error.line == 2
    assert message in error.message
    assert isinstance(position, Position)


def test_sample_file_parses_without_errors():
    with SAMPLE_FILE.open(encoding="utf-8-sig", newline="") as file:
        results = list(parse_pos(file))
    assert results
    assert all(isinstance(result, Position) for result in results)
