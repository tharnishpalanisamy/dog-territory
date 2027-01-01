from typing import Annotated

from app.services.implementation.dog_detection_service import (
    DogDetectionService,
)
from fastapi import Depends, Request


def get_dog_detection_service(
    request: Request,
) -> DogDetectionService:
    return request.app.state.dog_detection_service


DogDetectionServiceDep = Annotated[
    DogDetectionService,
    Depends(get_dog_detection_service),
]
