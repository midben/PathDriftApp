import asyncio
import io
from pathlib import Path

import pytest

from PathDriftApp.errors import CSVvalidationError
from PathDriftApp.ingestion import IngestionResult, IngestionService
from PathDriftApp.models import Position
from PathDriftApp.repository import PathRepository

HEADER = "ID,Index,X,Y,Z,Rx,Ry,Rz"
SAMPLE_FILE = Path(__file__).parent.parent / "data" / "run1.csv"


def csv_file(*rows: str, encoding: str = "utf-8") -> io.BytesIO:
    return io.BytesIO("\r\n".join([HEADER, *rows]).encode(encoding))


@pytest.fixture
def repository() -> PathRepository:
    return PathRepository()


@pytest.fixture
def service(repository) -> IngestionService:
    return IngestionService(repository)


def test_valid_file_is_stored_by_path_in_index_order(service, repository):
    file = csv_file("A,1,1,2,3,4,5,6", "B,0,0,0,0,0,0,0", "A,0,6,5,4,3,2,1")

    result = asyncio.run(service.load(file))

    assert result == IngestionResult(loaded=3, errors=[])
    assert repository.path_ids() == ["A", "B"]
    assert repository.get_path("A") == [
        Position("A", 0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0),
        Position("A", 1, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0),
    ]


def test_bad_rows_are_reported_and_good_rows_are_stored(service, repository):
    file = csv_file("A,0,1,2,3,4,5,6", "A,1,abc,2,3,4,5,6", "A,2,1,2,3,4,5,6")

    result = asyncio.run(service.load(file))

    assert result.loaded == 2
    assert [error.line for error in result.errors] == [3]
    assert [position.index for position in repository.get_path("A")] == [0, 2]


def test_utf8_byte_order_mark_is_accepted(service, repository):
    file = csv_file("A,0,1,2,3,4,5,6", encoding="utf-8-sig")

    assert asyncio.run(service.load(file)).loaded == 1
    assert repository.path_ids() == ["A"]


def test_second_load_replaces_the_first(service, repository):
    asyncio.run(service.load(csv_file("A,0,1,2,3,4,5,6")))
    result = asyncio.run(service.load(csv_file("B,0,1,2,3,4,5,6")))

    assert result.loaded == 1
    assert repository.path_ids() == ["B"]


@pytest.mark.parametrize(
    "content",
    [b"", b"ID,Index,X\r\nB,0,1", HEADER.encode() + b"\r\nB\xff,0,1,2,3,4,5,6"],
    ids=["empty file", "missing columns", "not utf-8"],
)
def test_rejected_file_keeps_previous_content(service, repository, content):
    asyncio.run(service.load(csv_file("A,0,1,2,3,4,5,6")))

    with pytest.raises(CSVvalidationError):
        asyncio.run(service.load(io.BytesIO(content)))

    assert repository.path_ids() == ["A"]


@pytest.mark.parametrize("content", [HEADER.encode(), b""], ids=["success", "failure"])
def test_file_is_left_open_for_the_caller(service, content):
    file = io.BytesIO(content)
    try:
        asyncio.run(service.load(file))
    except CSVvalidationError:
        pass

    assert not file.closed


def test_sample_file_loads_without_errors(service, repository):
    with SAMPLE_FILE.open("rb") as file:
        result = asyncio.run(service.load(file))

    assert result.errors == []
    assert result.loaded > 0
    assert result.loaded == sum(
        len(repository.get_path(path_id)) for path_id in repository.path_ids()
    )
