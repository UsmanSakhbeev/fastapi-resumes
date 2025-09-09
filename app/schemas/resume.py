from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from pydantic.config import ConfigDict

class ResumeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)

class ResumeUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    content: Optional[str] = Field(default=None, min_length=1)

class ResumeRead(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ResumeImproveRequest(BaseModel):
    text: str | None = None

class ResumeImproveResponse(BaseModel):
    resume_id: int
    improved_text: str
    history_id: int | None = None

class ResumeImprovementRead(BaseModel):
    id: int
    original_text: str
    improved_text: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)