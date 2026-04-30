import pytest
import responses
import logging
from requests.exceptions import HTTPError
from app.infrastructure.http.http_client import HttpClient

@pytest.fixture
def http_client():
    return HttpClient(base_url="https://api.test.com")

class TestHttpClient:

    @responses.activate
    def test_request_url_construction(self, http_client):
        """Valida se o client concatena corretamente o /api/ conforme a lógica da classe"""
        responses.add(responses.GET, "https://api.test.com/api/veiculos", status=200)
        
        response = http_client.get("veiculos")
        
        assert response.status_code == 200
        assert response.url == "https://api.test.com/api/veiculos"

    @responses.activate
    def test_request_absolute_url_ignores_base_url(self, http_client):
        """Valida que URLs que já começam com http não sofrem alteração"""
        absolute_url = "https://other-domain.com/health"
        responses.add(responses.GET, absolute_url, status=200)
        
        response = http_client.get(absolute_url)
        
        assert response.url == absolute_url

    @responses.activate
    def test_raise_detailed_error_with_json_detail(self, http_client):
        """Valida a extração de mensagens de erro de JSON (padrão FastAPI 'detail')"""
        responses.add(
            responses.POST, 
            "https://api.test.com/api/veiculos", 
            json={"detail": "Validation Failed"}, 
            status=400
        )
        
        with pytest.raises(HTTPError) as excinfo:
            http_client.post("veiculos", json={"brand": "X"})
        
        assert "API Message: Validation Failed" in str(excinfo.value)
        assert "HTTP 400" in str(excinfo.value)

    @responses.activate
    def test_raise_detailed_error_with_raw_text(self, http_client):
        """Valida o fallback para texto puro quando a resposta não é JSON"""
        responses.add(
            responses.GET, 
            "https://api.test.com/api/error", 
            body="Internal Server Explosion", 
            status=500
        )
        
        with pytest.raises(HTTPError) as excinfo:
            http_client.get("error")
        
        assert "Internal Server Explosion" in str(excinfo.value)

    def test_logging_masks_authorization_header(self, http_client, caplog):
        """Garante que dados sensíveis não apareçam nos logs (Segurança)"""
        import responses as res_mock
        import logging
        from app.infrastructure.http.http_client import logger as client_logger
        
        # Forçamos a propagação para garantir que o pytest capture
        original_propagate = client_logger.propagate
        client_logger.propagate = True
        
        try:
            with res_mock.RequestsMock() as rsps:
                # Escutamos especificamente o logger do client
                with caplog.at_level(logging.DEBUG, logger=client_logger.name):
                    rsps.add(res_mock.GET, "https://api.test.com/api/test", status=200)
                    
                    http_client.get("test", headers={"Authorization": "Bearer SECRET_TOKEN_123"})
                    
                    # Se o log aparecer no stdout mas não aqui, usamos o record_tuples
                    log_messages = [rec.message for rec in caplog.records]
                    full_log_text = " ".join(log_messages)

                    assert "Bearer [MASKED]" in full_log_text
                    assert "SECRET_TOKEN_123" not in full_log_text
        finally:
            # Restauramos o estado original do logger
            client_logger.propagate = original_propagate

    @responses.activate
    def test_ignore_errors_parameter(self, http_client):
        """Testa se o parâmetro ignore_errors impede o levantamento de exceção"""
        responses.add(responses.GET, "https://api.test.com/api/notfound", status=404)
        
        # Não deve levantar HTTPError mesmo sendo 404
        response = http_client.get("notfound", ignore_errors=[404])
        assert response.status_code == 404