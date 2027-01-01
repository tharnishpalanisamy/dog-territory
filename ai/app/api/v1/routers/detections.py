from typing import Annotated

from app.dependencies import DogDetectionServiceDep, verify_internal_service
from app.schemas import DogDetectionResponse
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

router = APIRouter(
    prefix="/detection",
    tags=["Detection"],
    dependencies=[Depends(verify_internal_service)],
)


@router.post("/dogs", response_model=DogDetectionResponse)
async def detect_dogs(
    file: Annotated[UploadFile, File()],
    service: DogDetectionServiceDep,
):

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty",
        )

    detections = await run_in_threadpool(
        service.detect,
        image_bytes,
    )

    return DogDetectionResponse(
        total_dogs=len(detections),
        detections=detections,
    )
