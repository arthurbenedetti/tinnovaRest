# app/utils/error_helper.py
from fastapi import Request
import requests
from fastapi.responses import JSONResponse
from typing import Optional

from app.exceptions.exceptions import BaseAPIException

def format_http_error(exc: requests.exceptions.HTTPError, override_status_code: Optional[int] = None) -> JSONResponse:
    """
    Formats a requests.exceptions.HTTPError into a standardized JSONResponse.
    
    Args:
        exc: The exception object.
        override_status_code: If provided, forces this status code (e.g., 422).
                              If None, uses the upstream status code or 500.
    """
    
    # Check if we passed a dictionary in the args (custom logic)
    if exc.args and isinstance(exc.args[0], dict):
        error_details = exc.args[0]
    else:
        error_details = {"detail": str(exc)}

    # Determine status code
    if override_status_code:
        status_code = override_status_code
    elif exc.response is not None:
        status_code = exc.response.status_code
    else:
        status_code = 500

    return JSONResponse(
        status_code=status_code,
        content={
            "error": "External API Call Failed",
            "debug_trace": error_details,
        },
    )

def base_api_exception_handler(request: Request, exc: BaseAPIException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )