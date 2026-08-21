from typing import Any

from pydantic import BaseModel


class ResponseModel(BaseModel):
    statusCode: int
    error: Any = None
    message: str
    data: Any = None