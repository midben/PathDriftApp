class CSVvalidationError(Exception):
    """Raised when a CSV file fails validation."""
    pass

class PathNotFoundError(Exception):
    """Raised when a path with a specified ID is not found in the repository."""
    pass