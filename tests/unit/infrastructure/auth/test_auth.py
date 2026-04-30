import pytest
from unittest.mock import MagicMock, patch
from app.infrastructure.auth.token_manager import TokenManager, get_is_admin
from app.exceptions.exceptions import CredentialsException

class TestTokenManager:

    @patch("app.infrastructure.auth.token_manager.KeycloakOpenID")
    def test_get_credentials_success(self, mock_keycloak_class, admin_payload):
        """Testa decodificação bem-sucedida do token"""
        mock_instance = mock_keycloak_class.return_value
        mock_instance.decode_token.return_value = admin_payload
        
        manager = TokenManager("url", "client", "secret", "realm")
        
        # Mock do objeto que o FastAPI/HTTPBearer injeta
        mock_http_creds = MagicMock()
        mock_http_creds.credentials = "valid-token"
        
        import asyncio
        payload = asyncio.run(manager.get_credentials(mock_http_creds))
        
        assert payload == admin_payload
        mock_instance.decode_token.assert_called_once_with("valid-token")

    @patch("app.infrastructure.auth.token_manager.KeycloakOpenID")
    def test_get_credentials_failure_raises_custom_exception(self, mock_keycloak_class):
        """Garante que qualquer erro no Keycloak vira CredentialsException"""
        mock_instance = mock_keycloak_class.return_value
        mock_instance.decode_token.side_effect = Exception("Invalid signature")
        
        manager = TokenManager("url", "client", "secret", "realm")
        mock_http_creds = MagicMock(credentials="bad-token")
        
        import asyncio
        with pytest.raises(CredentialsException) as excinfo:
            asyncio.run(manager.get_credentials(mock_http_creds))
        
        assert "Token validation error" in str(excinfo.value)

    @pytest.mark.asyncio
    async def test_get_is_admin_true(self, admin_payload):
        """Valida que a role 'admin' é identificada corretamente"""
        is_admin = await get_is_admin(admin_payload)
        assert is_admin is True

    @pytest.mark.asyncio
    async def test_get_is_admin_false(self, regular_user_payload):
        """Valida que usuários comuns não ganham acesso admin"""
        is_admin = await get_is_admin(regular_user_payload)
        assert is_admin is False

    @pytest.mark.asyncio
    async def test_get_is_admin_missing_roles(self):
        """Valida comportamento resiliente se o payload vier malformado"""
        is_admin = await get_is_admin({})
        assert is_admin is False