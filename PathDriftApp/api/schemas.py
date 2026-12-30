from pydantic import BaseModel, ConfigDict

class ResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class PositionResponse(ResponseModel):
    index: int
    x: float
    y: float
    z: float
    rx: float
    ry: float
    rz: float

class PathResponse(ResponseModel):
    id: str
    positions: list[PositionResponse]

class ROwErrorResponse(ResponseModel):
    line: int
    message: str

class UploadResponse(ResponseModel):
    loaded: int
    errors: list[ROwErrorResponse]

