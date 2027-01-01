from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class DogDetection(BaseModel):
    confidence: float = Field(ge=0, le=1)
    bounding_box: BoundingBox


class DogDetectionResponse(BaseModel):
    total_dogs: int
    detections: list[DogDetection]
