import os
from typing import Annotated, Dict
from fastapi.params import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from keycloak.keycloak_openid import KeycloakOpenID

from app.exceptions.exceptions import CredentialsException
from app.infrastructure.logger import get_logger

logger = get_logger()

class TokenManager:
    HTTP_BEARER = HTTPBearer(scheme_name="JWT")
    def __init__(self, 
                 server_url: str = os.getenv('KC_SERVER_URL'),
                 client_id: str = os.getenv('KC_CLIENT'),
                 client_secret: str = os.getenv('KC_SECRET'), 
                 realm: str = os.getenv('KC_REALM')):
        self.server_url = server_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.realm = realm

        self.keycloak = KeycloakOpenID(
            server_url=self.server_url,
            client_id=self.client_id, 
            realm_name=self.realm,
            client_secret_key=self.client_secret)
        

    async def get_credentials(self, token: Annotated[HTTPAuthorizationCredentials, Depends(HTTP_BEARER)]) -> Dict:
        """
        Validates and decodes the JWT token.
        Returns the decoded token payload containing user information and roles.
        """
        try:
            # decode_token will automatically fetch and validate the token
            payload = self.keycloak.decode_token(token.credentials)
            return payload
        except Exception as e:
            logger.error(f"Token validation error: {e}", exc_info=True)
            raise CredentialsException(message=f"Token validation error")


_token_manager = TokenManager()


async def get_is_admin(credentials: Annotated[Dict, Depends(_token_manager.get_credentials)]) -> bool:
    realm_roles = credentials.get("realm_access", {}).get("roles", [])
    if "admin" in realm_roles:
        return True  
    return False
