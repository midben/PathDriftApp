import pytest

from PathDriftApp.repository import PathRepository
from PathDriftApp.errors import PathNotFoundError
from PathDriftApp.models import Position

def make_position(path_id: str, index: int = 0, x: float = 0.0) -> Position:
    return Position(path_id, index, x, 0.0, 0.0, 0.0, 0.0, 0.0)

@pytest.fixture
def repository() -> PathRepository:
    return PathRepository()

def test_new_repository_is_empty(repository: PathRepository):
    assert repository.path_ids() == []

def test_pos_grouped_by_path_id_and_index(repository):
    a0, a1, a2 = (make_position("A", index) for index in range(3))
    b0, b1 = (make_position("B", index) for index in range(2))
    repository.replace_repo_content([a1, b0, a0, b1, a2])

    assert repository.path_ids() == ["A", "B"]
    assert repository.get_path("A") == [a0, a1, a2]
    assert repository.get_path("B") == [b0, b1]

def test_dup_indexes_are_ordered(repository):
    a0, a1, a2 = (make_position("A", index) for index in range(3))
    repository.replace_repo_content([a2, a0, a1])

    assert repository.get_path("A") == [a0, a1, a2]

def test_failure_part_way_through_keeps_previous_content(repository):
    def broken_source():
        yield make_position("B", 0)
        raise RuntimeError("read failed")

    repository.replace_repo_content([make_position("A", 0)])

    with pytest.raises(RuntimeError):
        repository.replace_repo_content(broken_source())

    assert repository.path_ids() == ["A"]


def test_unknown_path_raises(repository):
    with pytest.raises(PathNotFoundError, match="missing"):
        repository.get_path("missing")