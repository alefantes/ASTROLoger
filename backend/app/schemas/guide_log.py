from datetime import datetime
from pydantic import BaseModel


class GuideLogFileResponse(BaseModel):
    name: str
    filename: str
    size_bytes: int
    created_at: datetime
    modified_at: datetime
    url: str

