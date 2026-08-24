from typing import Any, Dict, Optional, List
from pydantic import BaseModel

class ErrorDetails(BaseModel):
    seat_ids: Optional[List[str]] = None
    # Add other common error detail fields as needed
    
class ErrorBody(BaseModel):
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None

class ErrorEnvelope(BaseModel):
    error: ErrorBody

class APIException(Exception):
    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: Optional[Dict[str, Any]] = None
    ):
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details
