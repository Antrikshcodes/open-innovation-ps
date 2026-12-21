from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]
Kind = Literal[
    "Helmet not detected",
    "Vest not detected",
    "Restricted zone entry",
    "Potential proximity risk",
]
Status = Literal["Open", "Reviewed", "Dismissed", "Acknowledged", "Resolved"]
Severity = Literal["High", "Medium"]
Coord = Annotated[int, Field(ge=0, le=16384)]
Box = tuple[Coord, Coord, Coord, Coord]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


ResourceId = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9_-]{1,64}$")]


class Incident(Input):
    camera_id: ResourceId | None = None
    session_id: ResourceId | None = None
    worker_id: int | None = Field(None, ge=1, le=2147483647)
    machine_id: int | None = Field(None, ge=1, le=2147483647)
    machine: Name | None = None
    zone_id: ResourceId | None = None
    zone_name: Name | None = None
    type: Kind
    source: Name
    confidence: float = Field(ge=0, le=1)
    severity: Severity
    description: str = Field(max_length=500)
    bbox: Box | None = None
    offset: float | None = Field(default=None, ge=0)

    @field_validator("bbox")
    @classmethod
    def valid_box(cls, box):
        if box and (box[0] >= box[2] or box[1] >= box[3]):
            raise ValueError("Expected x1 < x2 and y1 < y2")
        return box


class Review(Input):
    status: Status
    notes: str = Field(default="", max_length=2000)
    resolution: str = Field(default="", max_length=1000)


class Camera(Input):
    name: Name
    location: Name
    device_id: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=512)
    ]


Unit = Annotated[float, Field(ge=0, le=1)]


class Zone(Input):
    camera_id: ResourceId
    name: Name
    severity: Severity = "High"
    enabled: bool = True
    reference: Literal["feet", "center"] = "feet"
    points: list[tuple[Unit, Unit]] = Field(min_length=3, max_length=32)

    @field_validator("points")
    @classmethod
    def simple_polygon(cls, value):
        from app.detection.geometry import validate

        return validate(value)
