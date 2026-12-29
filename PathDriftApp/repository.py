from collections import defaultdict
from collections.abc import Iterable

from .errors import PathNotFoundError
from .models import Position

class PathRepository:
    def __init__(self):
        self.paths: dict[str, list[Position]] = {}

    def replace_repo_content(self, positions: Iterable[Position]):
        paths: defaultdict[str, list[Position]] = defaultdict(list)
        for position in positions:
            paths[position.path_id].append(position)
        for path in paths.values():
            path.sort(key=lambda position: position.index)
        self.paths = dict(paths)

    def path_ids(self) -> list[str]:
        return list(self.paths.keys())

    def get_path(self, path_id: str) -> list[Position]:
        try:
            return self.paths[path_id]
        except KeyError:    
            raise PathNotFoundError(f"Path with id '{path_id}' not found")
        