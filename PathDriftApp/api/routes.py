from fastapi import APIRouter, UploadFile

from ..ingestion import IngestionService
from ..repository import PathRepository
from .schemas import PathResponse, UploadResponse


def create_router(repository: PathRepository, ingestion: IngestionService) -> APIRouter:
    router = APIRouter(prefix="/api")

    @router.post("/upload")
    async def upload_csv(file: UploadFile) -> UploadResponse:
        result = await ingestion.load(file.file)
        return UploadResponse.model_validate(result)

    @router.get("/paths")
    def list_paths() -> list[str]:
        return repository.path_ids()

    @router.get("/paths/{path_id:path}")
    def get_path(path_id: str) -> PathResponse:
        return PathResponse(id=path_id, positions=repository.get_path(path_id))

    return router
