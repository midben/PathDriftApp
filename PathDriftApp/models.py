from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Position:
    id: str
    index: int
    x: float
    y: float
    z: float
    rx: float
    ry: float
    rz: float

@dataclass(frozen=True, slots=True)
class RowError:
    line: int
    message: str

    