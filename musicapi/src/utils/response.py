from pydantic import BaseModel
from typing import Any, Optional
from fastapi.responses import JSONResponse


class APIResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data: Optional[Any] = None


def get_response(data: Any, success: bool = True, message: str = "Operation successful") -> JSONResponse:
    response = APIResponse(success=success, message=message, data=data)
    return JSONResponse(content=response.dict())