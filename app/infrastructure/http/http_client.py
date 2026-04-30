# app/infrastructure/http/http_client.py


import re
import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry
from typing import Dict, Optional, List, Any
from app.infrastructure.logger import get_logger

logger = get_logger()

class HttpClient:
    """
    A generic HTTP client wrapper.
    """
    def __init__(
        self, 
        base_url: str = "",
        headers: Optional[Dict[str, str]] = None,
        retries: int = 3,
        backoff_factor: float = 1.0,
        timeout: int = 60
    ):
        self.base_url = base_url 
        self.timeout = timeout
        self._session = requests.Session()
        
        if headers:
            self._session.headers.update(headers)

        # Configure Retry Strategy
        retry_strategy = Retry(
            total=retries,
            backoff_factor=backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE", "POST", "PATCH"],
            raise_on_status=False
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self._session.mount("https://", adapter)
        self._session.mount("http://", adapter)

    def request(
        self, 
        method: str, 
        endpoint: str, 
        raise_for_status: bool = True, 
        ignore_errors: Optional[List[int]] = None,
        **kwargs
    ) -> requests.Response:
        """
        Executes an HTTP request.
        """
        if endpoint.startswith("http"):
            url = endpoint
        else:
            url = f"{self.base_url}/api/{endpoint.lstrip('/')}" if self.base_url else endpoint
        kwargs.setdefault("timeout", self.timeout)

        log_headers = dict(self._session.headers)
        if kwargs.get("headers"):
            log_headers.update(kwargs["headers"])
        
        for key in list(log_headers.keys()):
            if key.lower() == "authorization":
                log_headers[key] = "Bearer [MASKED]"

        log_payload = kwargs.get("json") or kwargs.get("data")
        if isinstance(log_payload, bytes):
            log_payload = f"<Binary Data: {len(log_payload)} bytes>"
        elif isinstance(log_payload, str) and len(log_payload) > 1000:
            log_payload = log_payload[:1000] + "... <truncated>"

        logger.debug(
            f"Sending HTTP Request -> Method: {method} | URL: {url} | "
            f"Headers: {log_headers} | Params: {kwargs.get('params')} | Body: {log_payload}"
        )

        try:
            response = self._session.request(method, url, **kwargs)
        except requests.RequestException as e:
            raise

        if raise_for_status:
            if 400 <= response.status_code < 600:
                if ignore_errors and response.status_code in ignore_errors:
                    return response
                
                self._raise_detailed_error(response)
            
        return response

    def _raise_detailed_error(self, response: requests.Response):
        """
        Constructs a detailed error message and raises HTTPError.
        Includes the server's response in the error message.
        """
        debug_info = {
            "url": response.url,
            "method": response.request.method,
            "status_code": response.status_code,
            "headers": dict(response.request.headers),
        }

        # Sanitize Auth for logs
        if "Authorization" in debug_info["headers"]:
            debug_info["headers"]["Authorization"] = "Bearer [MASKED]"

        # Analyze Request Body
        sent_body = response.request.body
        if sent_body is None:
            debug_info["request_payload"] = "None"
        else:
            try:
                if isinstance(sent_body, bytes):
                    match = re.search(b'filename="([^"]+)"', sent_body[:2048])
                    desc = f"<Binary: {len(sent_body)/1024/1024:.2f} MB>"
                    if match:
                        desc += f" (File: {match.group(1).decode('utf-8', 'ignore')})"
                    debug_info["request_payload"] = desc
                elif isinstance(sent_body, str):
                    debug_info["request_payload"] = sent_body[:1000] + ("..." if len(sent_body)>1000 else "")
                else:
                    debug_info["request_payload"] = str(sent_body)
            except Exception:
                debug_info["request_payload"] = "<Unparseable Body>"

        # Analyze Response and extract error message
        server_error_message = ""
        try:
            json_response = response.json()
            debug_info["server_response"] = json_response
            # Try to find common error keys in the JSON response
            if isinstance(json_response, dict):
                server_error_message = json_response.get("message", json_response.get("error", json_response.get("detail", json_response.get("description", ""))))
            elif isinstance(json_response, str):
                server_error_message = json_response
        except ValueError:
            debug_info["server_response"] = response.text[:1000]
            server_error_message = response.text # Use the raw text if not JSON

        error_msg = (
            f"HTTP {response.status_code} Error on {response.request.method} {response.url}"
        )
        if server_error_message:
            error_msg += f" - API Message: {server_error_message}"
        else:
            error_msg += f" - Server Response: {debug_info['server_response']}"

        raise requests.exceptions.HTTPError(error_msg, response=response)
    # --- Convenience Methods ---

    def get(self, endpoint: str, **kwargs):
        return self.request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs):
        return self.request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs):
        return self.request("PUT", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs):
        return self.request("DELETE", endpoint, **kwargs)
    
    def patch(self, endpoint: str, **kwargs):
        return self.request("PATCH", endpoint, **kwargs)