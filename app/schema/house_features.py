from pydantic import BaseModel, Field

class HouseFeatures(BaseModel):
    MedInc: float = Field(
        gt=0,
        description="Median income of households"
    )
    HouseAge: float = Field(
        ge=0,
        description="Average age of houses"
    )
    AveRooms: float = Field(
        gt=0,
        description="Average number of rooms"
    )
    AveBedrms: float = Field(
        gt=0,
        description="Average number of bedrooms"
    )
    Population: float = Field(
        gt=0,
        description="Total population"
    )
    AveOccup: float = Field(
        gt=0,
        description="Average number of occupants"
    )
    Latitude: float = Field(
        ge=32,
        le=42,
        description="Latitude"
    )
    Longitude: float = Field(
        ge=-125,
        le=-114,
        description="Longitude"
    )