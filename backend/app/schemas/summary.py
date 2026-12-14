from pydantic import BaseModel, Field


class SummaryPayload(BaseModel):
    short_summary: str = Field(min_length=1, max_length=500)
    detailed_summary: str = Field(min_length=1)
    key_points: list[str] = Field(min_length=3, max_length=6)
    why_it_matters: str = Field(min_length=1)
    entities: list[str] = Field(default_factory=list, max_length=20)
