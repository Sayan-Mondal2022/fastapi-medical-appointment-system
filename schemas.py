from pydantic import BaseModel, Field


class Doctor(BaseModel):
    id: int = Field(ge=1)
    name: str = Field(min_length=2, max_length=50)
    specialization: str = Field(min_length=2, max_length=50)
    fee: int = Field(default=500, gt=0)
    experience_years: int = Field(ge=0)
    is_available: bool = Field(default=True)
