import pytest
from unittest.mock import MagicMock, patch
from app.api.repositories.conversion_repository import ConversionRepository
from app.exceptions.exceptions import ExternalAPIError

class TestConversionRepository:
    """Integration and Logic tests for ConversionRepository"""

    @pytest.fixture(autouse=True)
    def clean_redis(self, redis_connector):
        """Garante que o Redis de teste esteja limpo antes de cada teste."""
        redis_connector.get_redis().delete("usd_to_brl_rate_test")

    def test_get_usd_to_brl_from_cache_first(self, conversion_repo, redis_connector, http_client):
        """1. Testar se o Redis é consultado antes de qualquer API externa"""
        # Arrange: Injetar valor direto no Redis
        redis_connector.get_redis().set("usd_to_brl_rate_test", "5.50")
        
        # Act: Mockar o request para garantir que ele NÃO seja chamado
        with patch.object(http_client, 'request') as mock_request:
            rate = conversion_repo.get_usd_to_brl()

            # Assert
            assert rate == 5.50
            mock_request.assert_not_called()

    def test_get_usd_to_brl_awesome_api_success_and_caching(self, conversion_repo, redis_connector, http_client):
        """2. Testar sucesso na primeira API (AwesomeAPI) e se o valor é cacheado"""
        # Arrange
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"USDBRL": {"bid": "5.10"}}
        
        with patch.object(http_client, 'request', return_value=mock_response) as mock_request:
            # Act
            rate = conversion_repo.get_usd_to_brl()

            # Assert
            assert rate == 5.10
            # Verifica se foi salvo no Redis
            cached_val = redis_connector.get_redis().get("usd_to_brl_rate_test")
            assert float(cached_val) == 5.10
            # Garante que chamou a URL da AwesomeAPI
            assert "awesomeapi" in mock_request.call_args[0][1]

    def test_get_usd_to_brl_fallback_to_frankfurter(self, conversion_repo, http_client):
        """3. Testar se a segunda API é chamada quando a primeira falha"""
        # Arrange
        # 1ª chamada (Awesome): Erro 500
        res_awesome = MagicMock(status_code=500)
        # 2ª chamada (Frankfurter): Sucesso 200
        res_frankfurter = MagicMock(status_code=200)
        res_frankfurter.json.return_value = {"rates": {"BRL": "5.25"}}
        
        with patch.object(http_client, 'request', side_effect=[res_awesome, res_frankfurter]):
            # Act
            rate = conversion_repo.get_usd_to_brl()

            # Assert
            assert rate == 5.25
            assert http_client.request.call_count == 2

    def test_get_usd_to_brl_all_apis_fail_raises_error(self, conversion_repo, http_client):
        """4. Testar se estoura ExternalAPIError quando tudo falha"""
        # Arrange
        res_fail = MagicMock(status_code=500)
        
        with patch.object(http_client, 'request', return_value=res_fail):
            # Act & Assert
            with pytest.raises(ExternalAPIError) as exc:
                conversion_repo.get_usd_to_brl()
            
            assert "Unable to fetch USD to BRL" in str(exc.value)

    def test_redis_failure_does_not_break_flow(self, conversion_repo, redis_connector, http_client):
        """5. Testar Resiliência: Se o Redis cair, a API ainda deve funcionar"""
        # Arrange: Simular erro no Redis
        with patch.object(redis_connector, 'get_redis', side_effect=Exception("Redis is Down")):
            mock_response = MagicMock(status_code=200)
            mock_response.json.return_value = {"USDBRL": {"bid": "5.40"}}
            
            with patch.object(http_client, 'request', return_value=mock_response):
                # Act
                rate = conversion_repo.get_usd_to_brl()

                # Assert: O fluxo deve continuar e retornar o valor da API
                assert rate == 5.40

    def test_get_usd_to_brl_invalid_json_fallback(self, conversion_repo, http_client):
        """6. Testar se o código lida com JSON malformado da primeira API e tenta a segunda"""
        # Arrange
        res_bad_json = MagicMock(status_code=200)
        res_bad_json.json.side_effect = ValueError("Invalid JSON")
        
        res_ok = MagicMock(status_code=200)
        res_ok.json.return_value = {"rates": {"BRL": "5.30"}}
        
        with patch.object(http_client, 'request', side_effect=[res_bad_json, res_ok]):
            # Act
            rate = conversion_repo.get_usd_to_brl()

            # Assert
            assert rate == 5.30